/** Auto-generated from products/dashboards/backend/widget_specs/configs.py — do not edit.
 * Regenerate: hogli build:widget-types
 */
import { z } from 'zod'

import {
    CodegenErrorTrackingListWidgetConfigResponse,
    CodegenSessionReplayListWidgetConfigResponse,
} from './widget-configs.zod'

export const errorTrackingWidgetConfigSchema = CodegenErrorTrackingListWidgetConfigResponse
export type ErrorTrackingWidgetConfig = z.infer<typeof CodegenErrorTrackingListWidgetConfigResponse>

export const sessionReplayWidgetConfigSchema = CodegenSessionReplayListWidgetConfigResponse
export type SessionReplayWidgetConfig = z.infer<typeof CodegenSessionReplayListWidgetConfigResponse>
type WidgetFiltersRecord = NonNullable<ErrorTrackingWidgetConfig['widgetFilters']>
export type WidgetFilterConfigEntry = WidgetFiltersRecord[string]
export type WidgetFilterConfigRecord = WidgetFiltersRecord
export type StoredWidgetFilter = WidgetFilterConfigEntry
