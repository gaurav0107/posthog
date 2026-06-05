import '../styles.css'

import React from 'react'

import { useChartLayout } from '../core/chart-context'

/**
 * Fallback tooltip colors for hosts that don't supply them on `ChartTheme`.
 * An inverse panel (dark surface, light text), matching quill's tooltip — when
 * the quill theme reader is used these come from `--foreground` / `--background`.
 */
export const TOOLTIP_FALLBACK_BG = '#1d2330'
export const TOOLTIP_FALLBACK_COLOR = '#ffffff'

function joinClasses(...parts: Array<string | undefined>): string {
    return parts.filter(Boolean).join(' ')
}

interface TooltipSurfaceProps {
    children: React.ReactNode
    className?: string
    /** Forwarded onto the panel — used for test/automation selectors. */
    'data-attr'?: string
}

/**
 * Shared surface for the built-in chart tooltips. Styled by `styles.css`
 * (`.quill-chart-tooltip`) — shipped as real CSS so the floating panel renders
 * correctly regardless of the consumer's Tailwind setup — mirroring quill's
 * tooltip dimensions. Colors stay theme-driven so non-quill hosts can restyle.
 */
export function TooltipSurface({
    children,
    className,
    'data-attr': dataAttr,
}: TooltipSurfaceProps): React.ReactElement {
    const { theme } = useChartLayout()
    return (
        <div
            className={joinClasses('quill-chart-tooltip', className)}
            data-attr={dataAttr}
            // eslint-disable-next-line react/forbid-dom-props
            style={{
                backgroundColor: theme.tooltipBackground ?? TOOLTIP_FALLBACK_BG,
                color: theme.tooltipColor ?? TOOLTIP_FALLBACK_COLOR,
            }}
        >
            {children}
        </div>
    )
}

/** Round series-color swatch used in tooltip rows. */
export function TooltipSwatch({ color }: { color: string }): React.ReactElement {
    return (
        <span
            className="quill-chart-tooltip__swatch"
            // eslint-disable-next-line react/forbid-dom-props
            style={{ backgroundColor: color }}
        />
    )
}
