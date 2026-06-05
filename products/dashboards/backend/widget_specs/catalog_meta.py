from __future__ import annotations

from dataclasses import dataclass

from products.dashboards.backend.widget_specs.configs import (
    ERROR_TRACKING_LIST_WIDGET_TYPE,
    SESSION_REPLAY_LIST_WIDGET_TYPE,
)


@dataclass(frozen=True)
class WidgetCatalogMeta:
    widget_type: str
    group_id: str
    group_label: str
    label: str
    description: str
    required_product_access: str | None
    product_access_denied_message: str | None
    availability_requirements: tuple[str, ...]


WIDGET_CATALOG_META: dict[str, WidgetCatalogMeta] = {
    ERROR_TRACKING_LIST_WIDGET_TYPE: WidgetCatalogMeta(
        widget_type=ERROR_TRACKING_LIST_WIDGET_TYPE,
        group_id="error_tracking",
        group_label="Error tracking",
        label="Top issues",
        description="Ranked list of the most impactful error tracking issues.",
        required_product_access="error_tracking",
        product_access_denied_message="You do not have access to error tracking.",
        availability_requirements=("exception_autocapture",),
    ),
    SESSION_REPLAY_LIST_WIDGET_TYPE: WidgetCatalogMeta(
        widget_type=SESSION_REPLAY_LIST_WIDGET_TYPE,
        group_id="session_replay",
        group_label="Session replay",
        label="Recent recordings",
        description="Recent session recordings you can open in the replay player.",
        required_product_access="session_recording",
        product_access_denied_message="You do not have access to session replay.",
        availability_requirements=("session_replay_enabled",),
    ),
}
