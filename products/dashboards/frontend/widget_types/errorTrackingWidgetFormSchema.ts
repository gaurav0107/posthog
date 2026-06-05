import { z } from 'zod'

import type { ErrorTrackingQuery } from '~/queries/schema/schema-general'

import { errorTrackingWidgetConfigSchema } from './widgetConfigSchemas'
import { widgetDateFromSchema, widgetLimitFieldSchema, widgetOrderDirectionSchema } from './widgetConfigShared'

export type ErrorTrackingWidgetFormStatus = NonNullable<ErrorTrackingQuery['status']> | 'all'

/** Form fields edited in the error tracking widget settings modal. */
export const errorTrackingWidgetFormSchema = z.object({
    limit: widgetLimitFieldSchema,
    orderBy: errorTrackingWidgetConfigSchema.shape.orderBy,
    orderDirection: widgetOrderDirectionSchema,
    dateFrom: widgetDateFromSchema,
    filterTestAccounts: z.boolean(),
    status: z.enum(['active', 'resolved', 'suppressed', 'all']),
})
