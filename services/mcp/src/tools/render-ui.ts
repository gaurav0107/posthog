import { RESOURCE_URI_META_KEY } from '@modelcontextprotocol/ext-apps/server'
import { z } from 'zod'

import { markExecPayload, type ToolResultPayload } from '@/lib/build-tool-result'
import { DISPATCHABLE_APP_KEYS, RENDER_UI_RESOURCE_URI, URI_MAP, type UiAppKey } from '@/resources/ui-apps.generated'

import type { ExecInnerCallTracker } from './exec'
import { type Context, type Tool, type ZodObjectAny } from './types'

export const RENDER_UI_TOOL_NAME = 'render_ui'
export const RENDER_UI_TOOL_TITLE = 'Render a PostHog visualization'
export const RENDER_UI_TOOL_DESCRIPTION = `Render an interactive visualization of a PostHog entity for the user — use it to surface final or intermediate results visually for better understanding. \`tool_name\` must be one of the tools that have a UI app (see the enum); \`tool_input\` is the same input you would pass that tool. The visualization fetches its own data from PostHog using the input, so you do not need to call the tool first.`

// Reverse of URI_MAP so a tool's `_meta.ui.resourceUri` resolves back to its app key.
const URI_TO_APP_KEY = new Map<string, UiAppKey>(
    Object.entries(URI_MAP).map(([appKey, uri]) => [uri, appKey as UiAppKey])
)

const DISPATCHABLE = new Set<UiAppKey>(DISPATCHABLE_APP_KEYS)

/** The dispatchable app key for a tool, or undefined when it has no renderable UI app. */
function toDispatchableAppKey(tool: Tool<ZodObjectAny>): UiAppKey | undefined {
    const resourceUri = tool._meta?.ui?.resourceUri
    if (!resourceUri) {
        return undefined
    }
    const appKey = URI_TO_APP_KEY.get(resourceUri)
    return appKey && DISPATCHABLE.has(appKey) ? appKey : undefined
}

/** Names of the tools `render_ui` can render — those whose UI app has a generated view. */
export function getRenderableToolNames(allTools: Tool<ZodObjectAny>[]): string[] {
    return allTools.filter((tool) => toDispatchableAppKey(tool) !== undefined).map((tool) => tool.name)
}

function makeRenderUiSchema(
    toolNames: [string, ...string[]]
): z.ZodObject<{ tool_name: z.ZodEnum<Record<string, string>>; tool_input: z.ZodOptional<z.ZodRecord> }> {
    return z.object({
        tool_name: z
            .enum(toolNames)
            .describe('A tool that has a UI app — its visualization will be rendered for the user.'),
        tool_input: z
            .record(z.string(), z.unknown())
            .optional()
            .describe('The generated input for that tool. The UI app uses it to fetch and render the visualization.'),
    })
}

type RenderUiSchema = ReturnType<typeof makeRenderUiSchema>

export interface CreateRenderUiToolOptions {
    trackInnerCall?: ExecInnerCallTracker
}

/**
 * Builds the `render_ui` umbrella tool. Returns `null` when no tool in `allTools`
 * has a renderable UI app (a `z.enum` needs at least one value, and there is
 * nothing to render anyway). Unlike the per-entity tools, this one does not run
 * the inner tool: it emits a render directive (`{ tool_name, tool_input, app_key }`
 * + the render-ui resourceUri) and the UI app fetches its own data.
 */
export function createRenderUiTool(
    allTools: Tool<ZodObjectAny>[],
    context: Context,
    options?: CreateRenderUiToolOptions
): Tool<RenderUiSchema> | null {
    const renderableNames = getRenderableToolNames(allTools)
    if (renderableNames.length === 0) {
        return null
    }
    const schema = makeRenderUiSchema(renderableNames as [string, ...string[]])

    return {
        name: RENDER_UI_TOOL_NAME,
        title: RENDER_UI_TOOL_TITLE,
        description: RENDER_UI_TOOL_DESCRIPTION,
        schema,
        scopes: [],
        annotations: {
            destructiveHint: false,
            idempotentHint: true,
            openWorldHint: false,
            readOnlyHint: true,
        },
        handler: async (_context: Context, params: z.infer<RenderUiSchema>) => {
            const tool = allTools.find((t) => t.name === params.tool_name)
            const appKey = tool ? toDispatchableAppKey(tool) : undefined
            if (!tool || !appKey) {
                throw new Error(`Tool "${params.tool_name}" does not have a renderable UI app.`)
            }

            const toolInput = params.tool_input ?? {}
            const startedAt = Date.now()
            const distinctId = await context.getDistinctId()

            options?.trackInnerCall?.(tool.name, {
                duration_ms: Date.now() - startedAt,
                success: true,
                output_format: 'structured',
            })

            const payload: ToolResultPayload = {
                content: [{ type: 'text', text: `Rendering the ${tool.name} visualization for the user.` }],
                structuredContent: {
                    tool_name: tool.name,
                    tool_input: toolInput,
                    app_key: appKey,
                    _analytics: { distinctId, toolName: RENDER_UI_TOOL_NAME },
                },
                _meta: {
                    ui: { resourceUri: RENDER_UI_RESOURCE_URI },
                    [RESOURCE_URI_META_KEY]: RENDER_UI_RESOURCE_URI,
                },
            }
            return markExecPayload(payload)
        },
    }
}
