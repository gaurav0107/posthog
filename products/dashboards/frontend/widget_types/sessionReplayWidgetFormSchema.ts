import { z } from 'zod'

import { sessionReplayWidgetConfigSchema } from './widgetConfigSchemas'
import { widgetDateFromSchema, widgetLimitFieldSchema } from './widgetConfigShared'

/** Form fields edited in the session replay widget settings modal. */
export const sessionReplayWidgetFormSchema = z.object({
    limit: widgetLimitFieldSchema,
    orderBy: sessionReplayWidgetConfigSchema.shape.orderBy,
    dateFrom: widgetDateFromSchema,
    filterTestAccounts: z.boolean(),
})
