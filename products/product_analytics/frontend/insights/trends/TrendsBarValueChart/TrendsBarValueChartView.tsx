import type { ErrorInfo } from 'react'

import { BarChart, type BarChartConfig, type ChartTheme, type Series } from '@posthog/quill-charts'

export interface TrendsBarValueItem {
    label: string
    value: number
}

interface TrendsBarValueChartViewProps {
    items: TrendsBarValueItem[]
    theme: ChartTheme
    getColor: (index: number) => string
    onError?: (error: Error, info: ErrorInfo) => void
}

const BAR_CONFIG: BarChartConfig = {
    axisOrientation: 'horizontal',
    showGrid: true,
    bars: { cornerRadius: 4, fitToHeight: true },
}

export function TrendsBarValueChartView({
    items,
    theme,
    getColor,
    onError,
}: TrendsBarValueChartViewProps): JSX.Element {
    const labels = items.map((item) => item.label)
    const series: Series[] = [
        {
            key: 'total',
            label: 'Total',
            data: items.map((item) => item.value),
            bars: items.map((item, i) => ({ color: getColor(i), label: item.label })),
        },
    ]

    return <BarChart series={series} labels={labels} config={BAR_CONFIG} theme={theme} onError={onError} />
}
