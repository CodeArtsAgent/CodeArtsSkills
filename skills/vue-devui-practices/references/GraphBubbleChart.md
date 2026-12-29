<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Graph Bubble Chart Group Bubble Chart

## Basic Usage



```vue
<template>
  <d-graph-bubble-chart :data="graphBubbleChartDataBasic" :config="chartConfig"></d-graph-bubble-chart>
</template>
<script setup>
import { ref } from 'vue';

let graphBubbleChartDataBasic = ref({
  'axisData': ['Combat Power'],
  'Han Fei': [100],
  'Wang Fei': [200],
  'Li Fei': [240],
  'Li Shishi': [300],
  'Luo Cheng': [400],
  'Zhao Jie': [500],
  'Wang Xiaoqian': [600],
  'Li Ming': [700],
  'Li Jie': [800],
  'Han Fei 2': [1000]
});

const chartConfig = {
  min: 100,
  max: 1000,
  maxSize: 200,
  minSize: 50,
  fixMaxPosition: [600, 200],
  detailInfo: {
    'Han Fei 2': {
      imgSrc: "/vue-charts/assets/logo.svg",
      userName: 'Example User',
      'Problem Case Count': '28',
      'Created Case Count': '42',
      'Main Problem Case Type': 'Expected Result Writing'
    }
  }
};
</script>
```



### GraphBubbleChart Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|:---|
|data|[ICommonDataSet](#icommondataset)|--|Required, data source|[Basic Usage](#basic-usage)|
|type|[IGraphBubbleChartType](#igraphbubblecharttype)|'basic'|Optional, chart type|--|
|config|[IGraphBubbleChartConfig](#igraphbubblechartconfig)|--|Optional, chart configuration|--|
|customOption|`echart option`|--|Native echart option configuration. Custom configurations can override the component configuration via object merging; data-related content cannot be overridden||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Pass in a callback function that returns a reactive configuration to make the chart container responsive|--|
|tooltipHeaderFormatter|`(param) => string`|--|Custom function for the data header of the default label in the tooltip; defaults to the corresponding axis data point name|--|
|tooltipFooterFormatter|`(param) => string`|--|Custom function for the bottom HTML of the default label in the tooltip|--|
|isDarkTheme|`boolean`|--|Defines the theme type and is no longer affected by external theme changes|--|
|style.width|`string`|'100%'|The component height can be passed directly via the style attribute; defaults to 100%.|--|
|style.height|`string`|'400px'|The component height can be passed directly via the style attribute; defaults to 400px.|--|

### GraphBubbleChart Events

|Event Name|Type|Description|
|:---|:---|:---|
|chart-ready|`Function(echart:Echart)`|Emitted when echart initialization is complete, exposing the echart instance|

### GraphBubbleChart Type Definitions

#### IGraphBubbleChartType

```ts
type IGraphBubbleChartType = 'basic' | 'bubble';
```

#### IGraphBubbleChartConfig

```ts
interface IGraphBubbleChartConfig {
  min?: number;
  max?: number;
  minSize?: number;
  maxSize?: number;
  fixMaxPosition?: number[];
  gravity?: number;
  detailInfo?: {
    imgSrc?: string;
    userName?: string;
    [prop: string]: string | undefined;
  };
}
```

#### ICommonDataSet

```ts
/**
   * @example:
   * data = {
   *   'axisData': [4, 6, 12, 15, 17, 23, 24, 29],
   *   'Group A': [null, 1000, 932, 901, 934, 290, 730, 620],
   *   'Group B': [223, null, null, 801, 434, 1400, 1130, 1020]
   *  }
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
