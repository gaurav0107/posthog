import { formatWidgetListCountFooter, WIDGET_LIST_COUNT_ISSUES, type WidgetListCountNoun } from './constants'

export type WidgetListCountProps = {
    shown: number
    totalCount?: number
    /** True when `totalCount` is a lower bound (count query hit the widget max). Renders "N+" in the footer. */
    totalCountCapped?: boolean
    noun?: WidgetListCountNoun
    hasMore?: boolean
    dataAttr: string
}

export function WidgetListCount({
    shown,
    totalCount,
    totalCountCapped,
    noun = WIDGET_LIST_COUNT_ISSUES,
    hasMore,
    dataAttr,
}: WidgetListCountProps): JSX.Element {
    return (
        <p className="text-xs text-muted m-0 text-center" data-attr={dataAttr}>
            {formatWidgetListCountFooter(shown, totalCount, totalCountCapped, noun, hasMore)}
        </p>
    )
}
