"""
Detection of whether a team has begun ingesting real production traffic.

This is the activation milestone behind `Team.ingested_production_event`. The
file is split into three layers so the heuristic can be retuned without
touching the rest of the system:

  1. CRITERION  — `_teams_meeting_criterion(team_ids)` is the single source
                  of truth for what counts as "production traffic." Edit the
                  constants below or the SQL inside that function to retune.
                  The contract is intentionally narrow: `Iterable[team_id]
                  -> set[team_id]`. The implementation is free to change.

  2. TRANSITION — `_mark_teams_ingested_production_event(team_ids, now)` is
                  the only code that flips the column and emits the
                  `first team production event ingested` analytics event.
                  Idempotent under concurrent sweeps via `SELECT FOR UPDATE
                  SKIP LOCKED`.

  3. SCHEDULING — `sweep_teams_ingested_production_event` is a Celery task
                  that runs the criterion across un-flagged teams in
                  batches and bulk-flips qualifying teams. Cadence is set
                  in `posthog/tasks/scheduled.py`.

To recalibrate, edit the constants below (and/or the SQL in
`_teams_meeting_criterion`). Run the new criterion against a recent
ClickHouse sample first to estimate how many teams flip; the metric needs
to remain interpretable.
"""

from collections.abc import Iterable
from datetime import UTC, datetime
from typing import Final

from django.db import transaction

from celery import shared_task

from posthog.clickhouse.client import sync_execute
from posthog.event_usage import groups
from posthog.models.team.team import Team
from posthog.ph_client import ph_scoped_capture

# --- Heuristic parameters ---------------------------------------------------
# Tune these to recalibrate the metric.

DISTINCT_USERS_THRESHOLD: Final[int] = 15
WINDOW_DAYS: Final[int] = 30
SWEEP_BATCH_SIZE: Final[int] = 5_000


# --- Criterion --------------------------------------------------------------


def _teams_meeting_criterion(team_ids: Iterable[int]) -> set[int]:
    """Return the subset of `team_ids` whose recent traffic meets the criterion.

    Single source of truth for "what counts as production traffic." The
    contract is intentionally narrow so callers don't need to know what the
    bar is — they just ask which of these teams qualify.
    """
    team_id_list = list(team_ids)
    if not team_id_list:
        return set()

    rows = sync_execute(
        """
        SELECT team_id
        FROM events
        WHERE team_id IN %(team_ids)s
          AND timestamp >= now() - toIntervalDay(%(window_days)s)
        GROUP BY team_id
        HAVING uniq(distinct_id) >= %(threshold)s
        """,
        {
            "team_ids": team_id_list,
            "window_days": WINDOW_DAYS,
            "threshold": DISTINCT_USERS_THRESHOLD,
        },
    )
    return {row[0] for row in rows}


# --- Transition -------------------------------------------------------------


def _mark_teams_ingested_production_event(team_ids: Iterable[int], now: datetime) -> int:
    """Flip `ingested_production_event` for the given teams and emit one
    activation event per team that actually flipped.

    Concurrent-safe via `SELECT FOR UPDATE SKIP LOCKED`: a second sweep
    running in parallel sees only the rows the first sweep hasn't locked, so
    each team's event fires at most once. Returns the number of teams that
    actually flipped this call.
    """
    target_ids = list(team_ids)
    if not target_ids:
        return 0

    with transaction.atomic():
        teams_to_flip = list(
            Team.objects.select_for_update(skip_locked=True)
            .filter(id__in=target_ids, ingested_production_event=False)
            .only("id", "uuid")
        )
        if not teams_to_flip:
            return 0
        Team.objects.filter(id__in=[t.id for t in teams_to_flip]).update(
            ingested_production_event=True,
            ingested_production_event_last_checked_at=now,
        )

    # Emit outside the transaction so the PostHog client round-trip doesn't
    # hold row locks. Lost events on worker exit are guarded by
    # `ph_scoped_capture`'s explicit flush.
    with ph_scoped_capture() as capture:
        for team in teams_to_flip:
            capture(
                distinct_id=str(team.uuid),
                event="first team production event ingested",
                properties={
                    "distinct_users_threshold": DISTINCT_USERS_THRESHOLD,
                    "window_days": WINDOW_DAYS,
                },
                groups=groups(team=team),
            )
    return len(teams_to_flip)


# --- Scheduling -------------------------------------------------------------


@shared_task(ignore_result=True)
def sweep_teams_ingested_production_event() -> None:
    """Find all un-flagged teams that meet the criterion and flip them.

    One aggregate ClickHouse query per batch — no per-team round trip. Run
    from Celery beat; see `posthog/tasks/scheduled.py`.
    """
    now = datetime.now(tz=UTC)

    candidate_ids: list[int] = list(Team.objects.filter(ingested_production_event=False).values_list("id", flat=True))
    if not candidate_ids:
        return

    for start in range(0, len(candidate_ids), SWEEP_BATCH_SIZE):
        batch_ids = candidate_ids[start : start + SWEEP_BATCH_SIZE]
        qualifying_ids = _teams_meeting_criterion(batch_ids)

        if qualifying_ids:
            _mark_teams_ingested_production_event(qualifying_ids, now=now)

        # Bump _last_checked_at for the rest so we know we evaluated them.
        # Qualifying teams already had _last_checked_at set inside the
        # transition helper, so don't double-write them here.
        non_qualifying = [tid for tid in batch_ids if tid not in qualifying_ids]
        if non_qualifying:
            Team.objects.filter(id__in=non_qualifying).update(
                ingested_production_event_last_checked_at=now,
            )
