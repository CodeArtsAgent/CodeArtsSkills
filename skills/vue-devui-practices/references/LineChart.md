# LineChart Line Chart

## Basic Usage



```vue
<template>
  <d-line-chart :data="lineChartDataBasic" @chartReady="onReady"></d-line-chart>
</template>
<script setup>
import { ref, onMounted } from 'vue';

const lineChartDataBasic = ref({
  axisData: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
  'Group A': [820, 932, 901, 934, 1290, 1330, 1320],
  'Group B': [223, 432, 801, 434, 1490, 1130, 1020],
});

const onReady = (instance) => {
  console.log(instance)
}
</script>
```



### LineChart Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|:---|
|data|[ICommonDataSet](#icommondataset)|--|Required, data source|[Basic Usage](#basic-usage)|
|type|[ILineChartType](#ilinecharttype)|'basic'|Optional, chart type|--|
|config|[ILineChartConfig](#ilinechartconfig)|--|Optional, chart configuration|--|
|customOption|`echart option`|--|Native echart option configuration. Custom configurations can override the component configuration via object merging; data-related content cannot be overridden||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Pass in a callback function that returns a reactive configuration to make the chart container responsive|--|
|tooltipHeaderFormatter|`(param) => string`|--|Custom function for the data header of the default label in the tooltip; defaults to the corresponding axis data point name|--|
|tooltipFooterFormatter|`(param) => string`|--|Custom function for the bottom HTML of the default label in the tooltip|--|
|isDarkTheme|`boolean`|--|Defines the theme type and is no longer affected by external theme changes|--|
|style.width|`string`|'100%'|The component width can be passed directly via the style attribute; defaults to 100%.|--|
|style.height|`string`|'400px'|The component height can be passed directly via the style attribute; defaults to 400px.|--|

### LineChart Events

|Event Name|Type|Description|
|:---|:---|:---|
|chart-ready|`Function(echart:Echart)`|Emitted when echart initialization is complete, exposing the echart instance|
|chart-selected-change|`Function(param)`|The event emitted when the selected state changes after selection mode is enabled. Selection mode is used to restore the rendering of selected items; it hijacks and stops data render changes, so use with caution. If you only need click events, use the .on provided by echarts.|

### LineChart Type Definitions

#### ILineChartType

```ts
type ILineChartType = 'basic' | 'threshold' | 'compare' | 'bolder-line' | 'simple';
```

#### ILineChartConfig

```ts
interface ILineChartConfig {
  // x-axis name
  xName?: string;

  // y-axis name
  yName?: string;

  // Right y-axis name
  yName2?: string;

  // Whether it is a curve; defaults to false
  isCurve?: boolean;

  // Whether to stack; defaults to false
  isStack?: boolean;

  // Whether to always show the total in stacked mode; shown by default
  showTotal?: boolean;

  // Whether to show the x-axis
  showXAxis?: boolean;

  // Whether to show the y-axis
  showYAxis?: boolean;

  // Whether to hide the legend
  hideLegend?: boolean;

  // Whether to show the inflection points
  showSymbol?: boolean;

  // Legend position
  legendPosition?: 'top' | 'right';

  // Threshold line array
  thresholdList?: number[];

  // Threshold line split state array. States include 'hints', 'danger', 'warning', 'attention', 'safty', corresponding to different colors
  thresholdStatusList?: string[];

  // Whether to enable selectable mode; divided into single data and series selection
  selectedMode?: false | 'single' | 'series' | 'auto';

  // Whether to show the area
  showArea?: boolean;

  // Mapping values of the right y-axis; only valid for the basic type
  rightYAxis?: string[];

  // Unit corresponding to the left y-axis data
  unit?: string;

  // Unit corresponding to the right y-axis data
  unit2?: string;

  // Whether to support x-axis zoom
  showXDataZoom?: boolean;
  // Whether to show the zoom control bar; if not shown, only wheel zoom is available
  showZoomControlBar?: boolean;
  // Initial zoom range in percentage; defaults to 0-25%, [0,25].
  dataZoomRange?: number[];

  // Top, bottom, left, and right distances between the coordinate system and the canvas boundary
  gridTopPadding?: number | string;
  gridBottomPadding?: number | string;
  gridRightPadding?: number | string;
  gridLeftPadding?: number | string;

  // Whether to allow hovering over the tooltip; use this when the tooltip content needs to be scrolled
  canHoverTooltip?: boolean;
}
```

#### ICommonDataSet

```ts
interface ICommonDataSet {
  /**
   * Required. The axis data, for example the x-axis data for a 2D coordinate system, category data for a pie chart, or radar dimensions for a radar chart.
   */
  axisData: Array<string | number>;
  /**
   * properName is the data series name, and the value array is the corresponding data.
   */
  [properName: string]: Array<string | number>;
}
```
