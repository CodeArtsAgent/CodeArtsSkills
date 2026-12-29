# SankeyChart Sankey Diagram

## Basic Usage

```vue
<template>
  <d-sankey-chart :data="sankeyChartDataBasic" :config="chartConfig"></d-sankey-chart>
</template>
<script setup>
import { onMounted, ref } from 'vue';

let sankeyChartDataBasic = ref();

onMounted(async () => {
  const data = await import('../../assets/mock-data');
  sankeyChartDataBasic.value = data.MOCK_SANKEY_DATA;
})

const chartConfig = {
  allowDrag: true,
  showStepTitle: true,
  levelDepth: 15
};
</script>
```



### SankeyChart Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|:---|
|data|[ICommonDataSet](#icommondataset)|--|Required, data source|[Basic Usage](#basic-usage)|
|type|[ISankeyChartType](#isankeycharttype)|'basic'|Optional, chart type|--|
|config|[ISankeyChartConfig](#isankeychartconfig)|--|Optional, chart configuration|--|
|customOption|`echart option`|--|Native echart option configuration, custom configuration can override the component configuration; the implementation works by object merging, and data-related content cannot be overridden||
|tooltipHeaderFormatter|`(param) => string`|--|Custom function for the data header of the default tooltip label, defaults to the corresponding axis data point name|--|
|tooltipFooterFormatter|`(param) => string`|--|Custom function for the bottom html of the default tooltip label|--|
|isDarkTheme|`boolean`|--|Defines the theme type, no longer affected by external theme changes|--|
|style.width|`string`|'100%'|The width of the component can be passed directly via the style attribute, 100% by default.|--|
|style.height|`string`|'400px'|The height of the component can be passed directly via the style attribute, 400px by default.|--|

### SankeyChart Events

|Event Name|Type|Description|
|:---|:---|:---|
|chart-ready|`Function(echart:Echart)`|Event fired when echart initialization is complete, exposes the echart instance|

### SankeyChart Type Definitions

#### ISankeyChartType

```ts
type IPieChartType = 'basic' | 'nested';
```

#### ISankeyChartConfig

```ts
interface IPieChartConfig {
  // Whether dragging to move the coordinate system is allowed
  allowDrag?: boolean;
  // Level depth; if not passed, it will be looked up in data.info
  levelDepth?: number;
  // Left spacing of the overall coordinate system, applicable when you need to adjust the coordinate system position yourself
  leftPosition?: number;
  // Base color of the flow links, with 0.1 transparency added
  lineColor?: string;
  // Column width, which is the node width plus the width of one link segment
  colWidth?: number;
  // Node width
  nodeWidth?: number;
  // Whether to display the header step bar
  showStepTitle?: boolean;
  // Whether to enable echarts' built-in iterative algorithm to automatically determine node positions; can be enabled when depth is not passed for nodes, and the passed number is the number of iterations
  // Note: too many iterations will cause rendering lag
  layoutIterations?: number;
}
```

#### ICommonDataSet

```ts
/**
 * Sankey diagram data structure
 */
export interface SankeyData {
  nodes?: Array<{
    name: string;
    value?: number; // Data volume
    exit?: number; // Data loss volume
    depth?: number; // Level
    color?: string;
  }>;
  links?: Array<{
    source: string;
    target: string;
    value: number;
    color?: string;
  }>;
  levelInfo?: Array<{
    title?: string; // Header step info title
    subtitle?: string; // Subtitle
  }>;
}
```
