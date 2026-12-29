# FunnelChart Funnel Chart

## Basic Usage



```vue
<template>
  <d-funnel-chart :data="funnelChartDataBasic" :config="chartConfig" @chartReady="onReady"></d-funnel-chart>
</template>
<script setup>
import { ref } from 'vue';

const funnelChartDataBasic =  ref({
  'axisData': ['Statistic Count'],
  'Visits': [55],
  'Inquiries': [35],
  'Orders': [20],
  'Clicks': [80]
});

const chartConfig = {
  min: 20,
  max: 100
};

const onReady = (echart) => {
  console.log(echart)
}
</script>
```



### FunnelChart Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|:---|
|data|[ICommonDataSet](#icommondataset)|--|Required, data source|[Basic Usage](#basic-usage)|
|type|[IFunnelChartType](#ifunnelcharttype)|'basic'|Optional, chart type|--|
|config|[IFunnelChartConfig](#ifunnelchartconfig)|--|Optional, chart configuration|--|
|customOption|`echart option`|--|Native echart option configuration. Custom configurations can override the component configuration via object merging; data-related content cannot be overridden||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Pass in a callback function that returns a reactive configuration to make the chart container responsive|--|
|tooltipHeaderFormatter|`(param) => string`|--|Custom function for the data header of the default label in the tooltip; defaults to the corresponding axis data point name|--|
|tooltipFooterFormatter|`(param) => string`|--|Custom function for the bottom HTML of the default label in the tooltip|--|
|isDarkTheme|`boolean`|--|Defines the theme type and is no longer affected by external theme changes|--|
|style.width|`string`|'100%'|The component width can be passed directly via the style attribute; defaults to 100%.|--|
|style.height|`string`|'400px'|The component height can be passed directly via the style attribute; defaults to 400px.|--|

### FunnelChart Events

|Event Name|Type|Description|
|:---|:---|:---|
|chart-ready|`Function(echart:Echart)`|Emitted when echart initialization is complete, exposing the echart instance|

### FunnelChart Type Definitions

#### IFunnelChartType

```ts
type IFunnelChartType = 'basic';
```

#### IFunnelChartConfig

```ts
interface IFunnelChartConfig {
  min?: number;
  max?: number;
  hideLegend?: boolean;
  unit?: string;
  legendPosition?: 'top' | 'right';
  canHoverTooltip?: boolean;
  top?: number | string;
  left?: number | string;
  width?: string;
}
```

#### ICommonDataSet

```ts
/**
   * @example:
   * data = {
   *  'axisData': ['Statistic Count'],
   *  'Visits': [55],
   *  'Inquiries': [35],
   *  'Orders': [20],
   *  'Clicks': [80]
   * }
   */
  interface CommonDataSet {
    /**
     * Required. The axis data, for example the x-axis data for a 2D coordinate system, category data for a pie chart, or radar dimensions for a radar chart.
     */
    axisData: Array<string>;
    /**
     * properName is the data series name, and the value array is the corresponding data.
     */
    [properName: string]: Array<number[]>;
  }
```
