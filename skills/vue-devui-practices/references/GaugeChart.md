# GaugeChart Gauge Chart

## Basic Usage

```vue
<template>
  <d-gauge-chart :type="'status'" :data="gaugeChartDataBasic" :config="chartConfig"></d-gauge-chart>
</template>
<script setup>
import { ref } from 'vue';

const gaugeChartDataBasic = ref({
  'axisData': ['Traffic'],
  'CPU ALLOC': [78]
});

const chartConfig = {
  min: 0,
  max: 100,
  unit: '%',
  statusColorList: [
    [0.6, '#4FBF67'],
    [0.8, '#F3C836'],
    [1, '#F65E59']
  ]
};
</script>
```



### LineChart Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|:---|
|data|[ICommonDataSet](#icommondataset)|--|Required, data source|[Basic Usage](#basic-usage)|
|type|[IGaugeChartType](#IGaugeChartType)|'basic'|Optional, chart type|--|
|config|[IGaugeChartConfig](#IGaugeChartConfig)|--|Optional, chart configuration|--|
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

### LineChart Type Definitions

#### IGaugeChartType

```ts
type IGaugeChartType = 'basic' | 'status';
```

#### IGaugeChartConfig

```ts
interface IGaugeChartConfig {
  // Minimum value of the gauge
  min?: number;
  // Maximum value of the gauge
  max?: number;
  // Whether to show the pointer
  showPointer?: boolean;
  // Whether to include the unit
  unit?: string;
  // Whether to support tooltip
  showTooltip?: boolean;
  // Whether to show the data name title
  showName?: boolean;
  // Whether to allow hovering over the tooltip; use this when the tooltip content needs to be scrolled
  canHoverTooltip?: boolean;
  // Font size setting for the gauge number and unit
  numberFontSize?: number;
  unitFontSize?: number;

  // Whether the progress bar uses a gradient color; defaults to true
  showGradientColor?: boolean;
  // Start and end colors of the progress bar gradient
  gradientMaxColor?: string;
  gradientMinColor?: string;
  // Angle range of the gauge
  angleRange?: [number, number];
  // Whether to show the values of the axis start and end points
  showAxisLabel?: boolean;

  /**
   * Color status array for the status type
   * @example:
   * data = [
   *    [0.8, '#F3C836'],
   *    [1, '#F65E59']
   *  ]
   */
  statusColorList?:  Array<[number, string]>;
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
