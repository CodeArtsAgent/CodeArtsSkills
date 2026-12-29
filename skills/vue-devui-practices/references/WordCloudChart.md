# WordCloudChart

## Basic Usage

```vue
<template>
  <d-word-cloud-chart :data="wordCloudChartDataBasic"></d-word-cloud-chart>
</template>
<script setup>
import { ref } from 'vue';

const wordCloudChartDataBasic = ref({
  axisData: ['Hot Word Cloud Chart'],
  dream: [40],
  self: [24],
  us: [14],
  exam: [13],
  student: [12],
  life: [11],
});
</script>
```

### WordCloudChart Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|:---|
|data|[ICommonDataSet](#icommondataset)|--|Required, the data source|[Basic Usage](#basic-usage)|
|type|'basic'|'basic'|Optional, the chart type|--|
|config|[IWordCloudChartConfig](#iWordCloudChartconfig)|--|Optional, the chart configuration|--|

### Chart Events

|Event Name|Type|Description|
|:---|:---|:---|
|chart-ready|`Function(echart:Echart)`|echart initialization complete event; exposes the echart instance|

### WordCloudChart Type Definitions

#### IWordCloudChartConfig

```ts
interface IWordCloudChartConfig {
  // Rotation range
  rotationRange?: number[];
  sizeRange?: number[];
  gridSize?: number;
  rotationStep?: number;
  canHoverTooltip?: boolean;
  // Word cloud shape
  shape?: 'circle' | 'cardioid' | 'diamond' | 'triangle-forward' | 'triangle' | 'pentagon' | 'star';
}
```

#### ICommonDataSet

```ts
interface ICommonDataSet {
  /**
   * Required, axis data, e.g. x-axis data for a 2D coordinate system, category data for a pie chart, or radar dimensions for a radar chart
   */
  axisData: Array<string | number>;
  /**
   * properName is the data series name, and the value array is the corresponding data
   */
  [properName: string]: Array<string | number>;
}
```
