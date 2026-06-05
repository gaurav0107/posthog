from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ValidationError
from rest_framework.exceptions import ValidationError as DRFValidationError


def _config_models() -> dict[str, type[BaseModel]]:
    from products.dashboards.backend.widget_specs.registry import WIDGET_SPECS

    return {widget_type: spec.config_model for widget_type, spec in WIDGET_SPECS.items()}


def validate_widget_config(widget_type: str, config: dict[str, Any], *, team_id: int) -> dict[str, Any]:
    model = _config_models().get(widget_type)
    if model is None:
        raise DRFValidationError({"widget_type": f"Unknown widget type: {widget_type}"})
    _ = team_id
    try:
        validated = model.model_validate(config)
    except ValidationError as exc:
        message = "; ".join(f"{'.'.join(str(part) for part in error['loc'])}: {error['msg']}" for error in exc.errors())
        raise DRFValidationError({"config": message or "Invalid widget config."}) from exc
    return validated.model_dump(mode="json", exclude_none=True)
