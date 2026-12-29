# RadarChart Radar Chart

## Basic Usage



```vue
<template>
  <d-radar-chart :data="radarChartDataBasic" :config="chartConfig"></d-radar-chart>
</template>
<script setup>
import { ref } from 'vue';

const radarChartDataBasic = ref({
  'axisData': ['Cluster water level', 'Network', 'Disk IO', 'Memory usage', 'CPU usage'],
  '192-168-20-16': [4300, 10000, 28000, 15000, 50000],
  '192-168-20-15': [5000, 14000, 28000, 21000, 42000],
  '192-168-20-18': [2000, 11000, 30000, 12000, 22000],
  '192-168-20-20': [1900, 1000, 18000, 3800, 19000]
});

const chartConfig = {
  shape: 'circle',
  splitNumber: 5,
  showSplitLine: true,
  showSplitArea: false,
  showAxisLine: true,
  indicator: [
    {
      name: 'Cluster water level',
      max: 6500
    },
    {
      name: 'Network',
      max: 16000
    },
    {
      name: 'Disk IO',
      max: 50000
    },
    {
      name: 'Memory usage',
      max: 38000
    },
    {
      name: 'CPU usage',
      max: 52000
    }
  ],
};
</script>
```



### RadarChart Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|:---|
|data|[ICommonDataSet](#icommondataset)|--|Required. Data source|[Basic Usage](#basic-usage)|
|type|[IRadarChartType](#iradarcharttype)|'basic'|Optional. Chart type|--|
|config|[IRadarChartConfig](#iradarchartconfig)|--|Optional. Chart configuration|--|
|customOption|`echart option`|--|Native echart option configuration. Custom configuration can override component configuration. The mechanism is object merging and cannot override data-related content||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Pass in a callback function that returns responsive configuration to make the charts container responsive|--|
|tooltipHeaderFormatter|`(param) => string`|--|Custom function for the data header of the default tooltip label. Defaults to the corresponding axis data point name|--|
|tooltipFooterFormatter|`(param) => string`|--|Custom function for the bottom html of the default tooltip label|--|
|isDarkTheme|`boolean`|--|Defines the theme type, no longer affected by external theme changes|--|
|style.width|`string`|'100%'|The component height can be passed directly via the style attribute. Defaults to 100%.|--|
|style.height|`string`|'400px'|The component height can be passed directly via the style attribute. Defaults to 400px.|--|

### RadarChart Events

|Event Name|Type|Description|
|:---|:---|:---|
|chart-ready|`Function(echart:Echart)`|The echart initialization complete event, exposing the echart instance|

### RadarChart Type Definitions

#### IRadarChartType

```ts
type IPieChartType = 'basic' | 'nested';
```

#### IRadarChartConfig

```ts
interface IPieChartConfig {
  shape?: 'polygon' | 'circle';
  splitNumber?: number;
  showSplitLine?: boolean;
  showSplitArea?: boolean;
  showAxisLine?: boolean;
  // Whether to allow hover tooltip. Use when tooltip content needs to scroll
  canHoverTooltip?: boolean;
  showLegend?: boolean;
  radius?: string[];
  center?: string;
  indicator: Array<{
    name: string;
    min?: number;
    max?: number;
  }>
}
```

#### ICommonDataSet

```ts
/**
   * @example:
   * data = {
   *    'axisData': ['Cluster water level', 'Network', 'Disk IO', 'Memory usage', 'CPU usage'],
   *    '192-168-20-16': [4300, 10000, 28000, 15000, 50000],
   *    '192-168-20-15': [5000, 14000, 28000, 21000, 42000],
   *    '192-168-20-18': [2000, 11000, 30000, 12000, 22000],
   *    '192-168-20-20': [1900, 1000, 18000, 3800, 19000]
   *  }
   */
  interface CommonDataSet {
    /**
     * Required. Axis data, e.g. x-axis data for 2d coordinate systems, category data for pie charts, and dimensions for radar charts
     */
    axisData: Array<string>;
    /**
     * properName is the data series name, and the value array is the corresponding data
     */
    [properName: string]: Array<number[]>;
  }
```
