# PieChart Pie Chart

## Basic Usage



```vue
<template>
  <d-pie-chart :data="pieChartDataBasic"></d-pie-chart>
</template>
<script setup>
import { ref } from 'vue';

const pieChartDataBasic = ref({
  axisData: ['Number of data centers'],
  Wuhan: [273],
  Beijing: [250],
  Shanghai: [200],
  Chongqing: [160],
  Chengdu: [150],
  Qingdao: [110],
});
</script>
```

### PieChart Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|:---|
|data|[ICommonDataSet](#icommondataset)|--|Required. Data source|[Basic Usage](#basic-usage)|
|type|[IPieChartType](#ipiecharttype)|'basic'|Optional. Chart type|--|
|config|[IPieChartConfig](#ipiechartconfig)|--|Optional. Chart configuration|--|
|customOption|`echart option`|--|Native echart option configuration. Custom configuration can override component configuration. The mechanism is object merging and cannot override data-related content||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Pass in a callback function that returns responsive configuration to make the charts container responsive|--|
|tooltipHeaderFormatter|`(param) => string`|--|Custom function for the data header of the default tooltip label. Defaults to the corresponding axis data point name|--|
|tooltipFooterFormatter|`(param) => string`|--|Custom function for the bottom html of the default tooltip label|--|
|isDarkTheme|`boolean`|--|Defines the theme type, no longer affected by external theme changes|--|
|style.width|`string`|'100%'|The component height can be passed directly via the style attribute. Defaults to 100%.|--|
|style.height|`string`|'400px'|The component height can be passed directly via the style attribute. Defaults to 400px.|--|

### PieChart Events

|Event Name|Type|Description|
|:---|:---|:---|
|chart-ready|`Function(echart:Echart)`|The echart initialization complete event, exposing the echart instance|
|chart-selected-change|`Function(param)`|Event triggered when the selected state changes after selection mode is enabled. Selection mode is used for selected re-render, which hijacks and stops the render changes of the data. Use with caution. If you only need a click event, use the .on provided by echarts.|

### PieChart Type Definitions

#### IPieChartType

```ts
type IPieChartType = 'basic' | 'nested';
```

#### IPieChartConfig

```ts
interface IPieChartConfig {
  // Optional, radius
  radius?: string | string[];

  // Whether to hide the legend
  hideLegend?: boolean;

  // Legend position
  legendPosition?: 'top' | 'right';

  // Border radius
  borderRadius?: number | number[] | string | string[];

  // Border color
  borderColor?: string;

  // Border width
  borderWidth?: number;

  // Type of rose pie chart
  roseType?: string | boolean;

  // Data unit
  unit?: string;

  // Whether to show the total in the center. Use in donut charts
  showTotalInCenter?: boolean;

  // Font size of the total shown in the center
  centerLabelFontSize?: number;

  // Whether the legend shows data by default
  legendShowData?: boolean;

  // Whether to allow hover tooltip. Use when tooltip content needs to scroll
  canHoverTooltip?: boolean;
  // Whether to show the label
  showLabel?: boolean;

  // Whether to show the connecting line between the label and the shape. Shown by default
  showLabelLine?: boolean;

  // Data of the inner pie chart under the children type
  innerDataList?: string[];

  // Radius of the inner pie chart under the children type. Defaults to '40%'
  innerDataRadius?: string | string[];

  // Whether to enable selectable mode, divided into single data and series selection
  selectedMode?: false | 'single' | 'series';

  // Positioning parameters: the distance from the pie center to the top and left sides
  top?: number | string;
  left?: number | string;
}
```

#### ICommonDataSet

```ts
interface ICommonDataSet {
  /**
   * Required. Axis data, e.g. x-axis data for 2d coordinate systems, category data for pie charts, and dimensions for radar charts
   */
  axisData: Array<string | number>;
  /**
   * properName is the data series name, and the value array is the corresponding data
   */
  [properName: string]: Array<string | number>;
}
```
