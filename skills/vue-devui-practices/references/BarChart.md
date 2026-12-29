# BarChart

## Basic Usage

```vue
<template>
  <d-bar-chart :data="barChartDataBasic"></d-bar-chart>
</template>
<script setup>
import { ref } from 'vue';

let barChartDataBasic = ref({
  axisData: ['Matcha Latte', 'Milk Tea', 'Cheese Cocoa', 'Walnut Brownie', 'aa Latte'],
  '2015': [23.3, 33.1, 46.4, 52.4, 63.3],
  '2016': [45.8, 53.4, 65.2, 73.9, 85.8],
  '2017': [33.7, 45.1, 72.5, 69.1, 53.7],
});
</script>
```

### BarChart Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|data|[ICommonDataSet](#icommondataset)|--|Required. Data source.|[Basic Usage](#basic-usage)|
|type|`'basic' \| 'lineBar' \| 'two' \| 'horizontal' \| 'simple'`|'basic'|Optional. Chart type.|--|
|config|[IBarChartConfig](#ibarchartconfig)|--|Optional. Chart configuration.|--|
|customOption|`echart option`|--|The native echart option configuration. A custom configuration can override the component configuration. The implementation principle is object merging, and data-related content cannot be overridden.||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Pass in a callback function that returns a responsive configuration to make the chart's container responsive.|--|
|tooltipHeaderFormatter|`(param) => string`|--|Custom function for the data header of the default tooltip label; defaults to the corresponding axis data point name.|--|
|tooltipFooterFormatter|`(param) => string`|--|Custom function for the bottom html of the default tooltip label.|--|
|isDarkTheme|`boolean`|--|Defines the theme type; it is no longer affected by external theme changes.|--|
|style.width|`string`|'100%'|The component height can be passed in directly via the style. The default is 100%.|--|
|style.height|`string`|'400px'|The component height can be passed in directly via the style. The default is 400px.|--|

### BarChart Events

|Event|Type|Description|
|:---|:---|:---|
|chart-ready|`Function(echart:Echart)`|Event fired when echart initialization is complete; exposes the echart instance.|
|chart-selected-change|`Function(param)`|After selection mode is enabled, the event fired when the selection state changes. Selection mode is used to re-render selected items; it hijacks and stops data-driven render changes, so use with caution. If you only need a click event, use the .on provided by echarts.|

### BarChart Type Definitions

#### IBarChartConfig

```ts
interface IBarChartConfig {
  // x-axis name
  xName?: string;

  // y-axis name
  yName?: string;

  // Right y-axis name
  yName2?: string;

  // Left y-axis name unit
  unit?: string;

  // Right y-axis name unit
  unit2?: string;

  // Whether to show the bar background, default false
  showBackground?: boolean;

  // Whether to show the x-axis
  showXAxis?: boolean;

  // Whether to show the y-axis
  showYAxis?: boolean;

  // Whether to hide the legend
  hideLegend?: boolean;

  // Legend position
  legendPosition?: 'top' | 'right';

  // Threshold line array
  thresholdList?: [number[], number[]];

  // Bars exceeding this threshold gradually turn red
  redNumber?: number;

  // Bar width
  barWidth?: number | string;

  // Whether to simplify the tooltip; when simplified, only the value is shown
  simpleTooltip?: boolean;

  // Distance between bars in the same series
  barCategoryGap?: number | string;

  // Rounded corners of the bars
  barBorderRadius?: number | string;

  // In horizontal mode, whether the axis label is placed inside or outside
  yLabelInside?: boolean;

  // Distance between bars in different series
  barGap?: number | string;

  // Data stacking; series configured with the same stack value on the same category axis can be stacked together.
  stack?: string;

  // Whether to enable selectable mode, split into single data and series selection
  selectedMode?: false | 'single' | 'series' | 'auto';

  // Whether to always show the total in stacking mode; shown by default
  showTotal?: boolean;

  // Whether to show bar data labels; only valid for basic and horizontal bar charts
  showLabel?: boolean;

  // Mapping values of the right y-axis; only valid for basic type
  rightYAxis?: string[];

  // Line data list in the line-bar chart
  lineAxis?: string[];

  // Line coverage area
  lineShowArea?: boolean;

  // Whether to support x-axis zooming
  showXDataZoom?: boolean;
  // Whether to show the zoom control bar; if not shown, only wheel zooming is available
  showZoomControlBar?: boolean;
  // Initial zoom range, in percentage, default 0-25%, [0,25].
  dataZoomRange?: number[];

  // Whether to allow hover tooltip; use when tooltip content needs to be scrolled
  canHoverTooltip?: boolean;

  // Distance from the coordinate system to the top, bottom, left, and right edges of the canvas
  gridTopPadding?: number | string;
  gridBottomPadding?: number | string;
  gridRightPadding?: number | string;
  gridLeftPadding?: number | string;

  // Custom color for a specific bar; only effective in basic and simple modes
  customBarColor?: {
    [prop: string]: string[];
  };
}
```

#### ICommonDataSet

```ts
interface ICommonDataSet {
  /**
   * Required. Axis data. For example, for a 2D coordinate system it is x-axis data, for a pie chart it is category data, and for a radar chart it is the radar dimensions.
   */
  axisData: Array<string | number>;
  /**
   * properName is the data series name, and the value array is the corresponding data
   */
  [properName: string]: Array<string | number>;
}
```
