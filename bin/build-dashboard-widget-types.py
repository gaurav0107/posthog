#!/usr/bin/env python3
"""Generate dashboard widget type constants for the frontend from the backend registry.

Also emits OpenAPI component names for per-widget config Zod codegen and a thin
re-export layer for widget config Zod schemas (no hand-rolled filter fields).

Run via hogli: `hogli build:widget-types` (also runs as part of `build:openapi`).
"""
# ruff: noqa: T201

from __future__ import annotations

import re
import sys
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
GENERATED_DIR = REPO_ROOT / "products" / "dashboards" / "frontend" / "generated"
OUTPUT_TS = GENERATED_DIR / "widget-types.ts"
SCHEMA_ROOTS_JSON = GENERATED_DIR / "widget-config-schema-roots.json"
CONFIG_SCHEMAS_TS = GENERATED_DIR / "widget-config-schemas.ts"

HEADER = """\
/** Auto-generated from products/dashboards/backend/widget_specs/configs.py — do not edit.
 * Regenerate: hogli build:widget-types
 */
"""

# Persisted export names used across the dashboards frontend.
CONFIG_SCHEMA_EXPORTS: dict[str, dict[str, str]] = {
    "ErrorTrackingListWidgetConfig": {
        "schema": "errorTrackingWidgetConfigSchema",
        "type": "ErrorTrackingWidgetConfig",
    },
    "SessionReplayListWidgetConfig": {
        "schema": "sessionReplayWidgetConfigSchema",
        "type": "SessionReplayWidgetConfig",
    },
}


def _codegen_schema_name(config_class: str) -> str:
    return f"Codegen{config_class}Response"


def _render_config_schemas_ts(schema_roots: list[str]) -> str:
    imports = ",\n    ".join(_codegen_schema_name(name) for name in schema_roots)
    exports: list[str] = []
    first_type_name: str | None = None

    for config_class in schema_roots:
        export = CONFIG_SCHEMA_EXPORTS.get(config_class)
        if export is None:
            print(f"No CONFIG_SCHEMA_EXPORTS entry for {config_class}", file=sys.stderr)
            continue
        codegen_name = _codegen_schema_name(config_class)
        schema_name = export["schema"]
        type_name = export["type"]
        if first_type_name is None:
            first_type_name = type_name
        exports.extend(
            [
                f"export const {schema_name} = {codegen_name}",
                f"export type {type_name} = z.infer<typeof {codegen_name}>",
                "",
            ]
        )

    if first_type_name is None:
        return ""

    shared_types = f"""type WidgetFiltersRecord = NonNullable<{first_type_name}['widgetFilters']>
export type WidgetFilterConfigEntry = WidgetFiltersRecord[string]
export type WidgetFilterConfigRecord = WidgetFiltersRecord
export type StoredWidgetFilter = WidgetFilterConfigEntry
"""

    return (
        HEADER
        + "import { z } from 'zod'\n\n"
        + f"import {{\n    {imports},\n}} from './widget-configs.zod'\n\n"
        + "\n".join(exports)
        + shared_types
    )


def main() -> int:
    configs_path = REPO_ROOT / "products" / "dashboards" / "backend" / "widget_specs" / "configs.py"
    configs_source = configs_path.read_text(encoding="utf-8")

    widget_types = sorted(re.findall(r'^[A-Z_]+_WIDGET_TYPE = "([^"]+)"', configs_source, flags=re.MULTILINE))
    schema_roots = sorted(re.findall(r"^class (\w+WidgetConfig)\(", configs_source, flags=re.MULTILINE))

    if not widget_types:
        print(f"No widget types found in {configs_path}", file=sys.stderr)
        return 1
    if not schema_roots:
        print(f"No *WidgetConfig models found in {configs_path}", file=sys.stderr)
        return 1

    missing_exports = [name for name in schema_roots if name not in CONFIG_SCHEMA_EXPORTS]
    if missing_exports:
        print(
            "Add CONFIG_SCHEMA_EXPORTS entries for: " + ", ".join(missing_exports),
            file=sys.stderr,
        )
        return 1

    types_literal = ", ".join(repr(widget_type) for widget_type in widget_types)

    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_TS.write_text(
        HEADER
        + f"export const DASHBOARD_WIDGET_TYPES = [{types_literal}] as const\n"
        + "export type DashboardWidgetType = (typeof DASHBOARD_WIDGET_TYPES)[number]\n",
        encoding="utf-8",
    )
    SCHEMA_ROOTS_JSON.write_text(
        json.dumps({"schemaRoots": schema_roots}, indent=2) + "\n",
        encoding="utf-8",
    )
    CONFIG_SCHEMAS_TS.write_text(_render_config_schemas_ts(schema_roots), encoding="utf-8")

    print(
        f"Wrote {OUTPUT_TS.relative_to(REPO_ROOT)} ({len(widget_types)} widget types), "
        f"{SCHEMA_ROOTS_JSON.relative_to(REPO_ROOT)} ({len(schema_roots)} config schemas), "
        f"and {CONFIG_SCHEMAS_TS.relative_to(REPO_ROOT)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
