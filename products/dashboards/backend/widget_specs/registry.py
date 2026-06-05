from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal, NotRequired, TypedDict

from pydantic import BaseModel

from products.dashboards.backend.widget_specs.catalog_meta import WIDGET_CATALOG_META, WidgetCatalogMeta
from products.dashboards.backend.widget_specs.configs import (
    ERROR_TRACKING_LIST_WIDGET_TYPE,
    SESSION_REPLAY_LIST_WIDGET_TYPE,
    ErrorTrackingListWidgetConfig,
    SessionReplayListWidgetConfig,
)
from products.dashboards.backend.widget_specs.validation import validate_widget_config

DashboardWidgetType = Literal[
    ERROR_TRACKING_LIST_WIDGET_TYPE,
    SESSION_REPLAY_LIST_WIDGET_TYPE,
]

__all__ = [
    "DashboardWidgetType",
    "EXPECTED_WIDGET_TYPES",
    "WidgetRegistryEntry",
    "WidgetSpec",
    "WIDGET_SPECS",
    "get_widget_registry_entry",
    "get_widget_spec",
    "validate_widget_config",
]


@dataclass(frozen=True)
class WidgetSpec:
    widget_type: str
    config_model: type[BaseModel]
    catalog: WidgetCatalogMeta
    query_fn: Callable[..., dict[str, Any]]
    required_scopes: tuple[str, ...]
    required_product_access: str | None


def _load_widget_specs() -> dict[str, WidgetSpec]:
    from products.dashboards.backend.widgets.error_tracking_list import run_error_tracking_list_widget
    from products.dashboards.backend.widgets.session_replay_list import run_session_replay_list_widget

    return {
        ERROR_TRACKING_LIST_WIDGET_TYPE: WidgetSpec(
            widget_type=ERROR_TRACKING_LIST_WIDGET_TYPE,
            config_model=ErrorTrackingListWidgetConfig,
            catalog=WIDGET_CATALOG_META[ERROR_TRACKING_LIST_WIDGET_TYPE],
            query_fn=run_error_tracking_list_widget,
            required_scopes=("error_tracking:read",),
            required_product_access="error_tracking",
        ),
        SESSION_REPLAY_LIST_WIDGET_TYPE: WidgetSpec(
            widget_type=SESSION_REPLAY_LIST_WIDGET_TYPE,
            config_model=SessionReplayListWidgetConfig,
            catalog=WIDGET_CATALOG_META[SESSION_REPLAY_LIST_WIDGET_TYPE],
            query_fn=run_session_replay_list_widget,
            required_scopes=("session_recording:read",),
            required_product_access="session_recording",
        ),
    }


WIDGET_SPECS: dict[str, WidgetSpec] = _load_widget_specs()

EXPECTED_WIDGET_TYPES = frozenset(WIDGET_SPECS.keys())


class WidgetRegistryEntry(TypedDict):
    query_fn: Callable[..., dict[str, Any]]
    required_scopes: list[str]
    required_product_access: NotRequired[str | None]


def get_widget_registry_entry(widget_type: str) -> WidgetRegistryEntry | None:
    spec = WIDGET_SPECS.get(widget_type)
    if spec is None:
        return None
    return {
        "query_fn": spec.query_fn,
        "required_scopes": list(spec.required_scopes),
        "required_product_access": spec.required_product_access,
    }


def get_widget_spec(widget_type: str) -> WidgetSpec | None:
    return WIDGET_SPECS.get(widget_type)
