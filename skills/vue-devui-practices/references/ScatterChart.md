# Scatter Chart Scatter Plot

## Basic Usage



```vue
<template>
  <d-scatter-chart :data="scatterChartDataBasic" :config="chartConfig"></d-scatter-chart>
</template>
<script setup>
import { ref } from 'vue';

const scatterChartDataBasic = ref({
  'axisData': [4, 6, 12, 15, 17, 23, 24, 29],
  'Group A': [null, 1000, 932, 901, 934, 290, 730, 620],
  'Group B': [223, null, null, 801, 434, 1400, 1130, 1020]
});

const chartConfig = {};
</script>
```



### Bubble Chart



```vue
<template>
  <d-scatter-chart :type="'bubble'" :data="scatterChartDataBubble" :config="chartConfig" @chartReady="onReady"></d-scatter-chart>
</template>
<script setup>
import { ref } from 'vue';

const scatterChartDataBubble = ref({
  'axisData': [4, 6, 12, 15, 17, 23, 24, 29],
  'Group A': [null, 1000, 932, 901, 934, 290, 730, 620],
  'Group B': [223, null, null, 801, 434, 1400, 1130, 1020]
});

const chartConfig = {
};

const onReady = (echart) => {
    console.log(echart);
}
</script>
```



### ScatterChart Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|:---|
|data|[ICommonDataSet](#icommondataset)|--|Required, data source|[Basic Usage](#basic-usage)|
|type|[IScatterChartType](#iscattercharttype)|'basic'|Optional, chart type|[Bubble Chart](#bubble-chart)|
|config|[IScatterChartConfig](#iscatterchartconfig)|--|Optional, chart configuration|--|
|customOption|`echart option`|--|Native echart option configuration, custom configuration can override the component configuration; the implementation works by object merging, and data-related content cannot be overridden||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Pass in a callback function that returns a reactive configuration to make the charts container responsive|--|
|tooltipHeaderFormatter|`(param) => string`|--|Custom function for the data header of the default tooltip label, defaults to the corresponding axis data point name|--|
|tooltipFooterFormatter|`(param) => string`|--|Custom function for the bottom html of the default tooltip label|--|
|isDarkTheme|`boolean`|--|Defines the theme type, no longer affected by external theme changes|--|
|style.width|`string`|'100%'|The width of the component can be passed directly via the style attribute, 100% by default.|--|
|style.height|`string`|'400px'|The height of the component can be passed directly via the style attribute, 400px by default.|--|

### ScatterChart Events

|Event Name|Type|Description|
|:---|:---|:---|
|chart-ready|`Function(echart:Echart)`|Event fired when echart initialization is complete, exposes the echart instance|

### ScatterChart Type Definitions

#### IScatterChartType

```ts
type IScatterChartType = 'basic' | 'bubble';
```

#### IScatterChartConfig

```ts
interface IScatterChartConfig {
  hideLegend?: boolean;
  legendPosition?: 'top' | 'right';
  xName?: string;
  yName?: string;
  yName2?: string;
  showXAxis?: boolean;
  showYAxis?: boolean;
  rightYAxis?: string[];
  unit?: string;
  unit2?: string;
  hideBorder?: boolean;
  symbolSize?: number;
  symbolSizeMin?: number;
  symbolSizeTime?: number;
  gridTopPadding?: number | string;
  gridBottomPadding?: number | string;
  gridRightPadding?: number | string;
  gridLeftPadding?: number | string;
  showXDataZoom?: boolean;
  showZoomControlBar?: boolean;
  dataZoomRange?: number[];
  canHoverTooltip?: boolean;
}
```

#### ICommonDataSet

```ts
/**
   * @example：
   * data = {
   *   'axisData': [4, 6, 12, 15, 17, 23, 24, 29],
   *   'Group A': [null, 1000, 932, 901, 934, 290, 730, 620],
   *   'Group B': [223, null, null, 801, 434, 1400, 1130, 1020]
   *  }
   */
  interface CommonDataSet {
    /**
     * Required, the axis data, e.g. the x-axis data for a 2D coordinate system, category data for pie charts, and radar dimensions for radar charts
     */
    axisData: Array<string>;
    /**
     * properName is the data series name, and the value array is the corresponding data
     */
    [properName: string]: Array<number[]>;
  }
```
