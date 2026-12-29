# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import it in your module:

```ts
import { SankeyChartModule } from "@avenueui/devui-charts/sankey-chart";
```



```html
<d-sankey-chart
  [data]="data"
  (chartReady)="onReady($event)"
  [chartConfig]="chartConfig"
  height="700px"
></d-sankey-chart>
```

```typescript
import { Component } from "@angular/core";
import { MOCK_SANKEY_DATA } from "./mock-data";

@Component({
  selector: "d-demo-echarts-temp-sankey-chart",
  templateUrl: "./echarts-temp-sankey-chart.component.html",
})
export class EchartsTempSankeyChartComponent {
  data = MOCK_SANKEY_DATA;
  chartConfig = {
    allowDrag: true,
    showStepTitle: true,
    levelDepth: 15,
  };

  onReady(echart) {
    console.log(echart);
  }

  onchange(data) {
    console.log(data);
  }
}
```

mock-data

```ts
export const MOCK_SANKEY_DATA = {
  nodes: [
    {
      name: "View MR details_0",
      value: 1359501,
      exit: 800283,
      depth: 0,
    },
    {
      name: "View file changes_1",
      value: 392787,
      exit: 325159,
      depth: 1,
    },
    {
      name: "View commit history_1",
      value: 66471,
      exit: 27352,
      depth: 1,
    },
    {
      name: "Merge MR_1",
      value: 66316,
      exit: 66307,
      depth: 1,
    },
  ],
  links: [
    {
      source: "View MR details_0",
      target: "View file changes_1",
      value: 392787,
    },
    {
      source: "View MR details_0",
      target: "View commit history_1",
      value: 66471,
    },
    {
      source: "View MR details_0",
      target: "Merge MR_1",
      value: 66316,
    },
    {
      source: "View MR details_0",
      target: "View pipeline_1",
      value: 31774,
    },
  ],
  levelInfo: [
    {
      title: "Initial event",
      subtitle: "Sessions: 1359501  |  Exits: 800283",
    },
    {
      title: "Step 1",
      subtitle: "Sessions: 559218  |  Exits: 441249",
    },
    {
      title: "Step 2",
      subtitle: "Sessions: 117969  |  Exits: 80097",
    },
    {
      title: "Step 3",
      subtitle: "Sessions: 37872  |  Exits: 22284",
    },
  ],
};
```

## d-sankey-chart

### d-sankey-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|data|[`SankeyData`](#SankeyData)|--|Required, Sankey chart data||
|type|`'basic' \|'simple'`|'basic'|Optional, Sankey chart template style type. The simple type has no outflow data and renders only once, while basic performs a second outflow rendering||
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional, Sankey chart configuration parameters||
|customOption|`echart option`|--|Optional, native echart option configuration; custom configuration can override the component configuration||
|renderType|`'canvas' \|'svg'`|canvas|Optional, chart rendering mode. Defaults to canvas. If blurriness is caused by scaling, svg rendering can be used to avoid it||
|width|`string`|'100%'|Optional, chart width||
|height|`string`|'400px'|Optional, chart height||
|autoResize|`boolean`|true|Optional, whether to adapt the size automatically when the window changes||
|sharedUrl|`string`|''|Optional, custom share URL when sharing the image. Defaults to the current URL||
|autoShowNodata|`boolean`|true|Optional, whether to automatically show the no-data image. Defaults to true. For small charts it should be actively turned off to prevent the no-data image from being cut off||
|colorList|`string[]`|--|Optional, pass in a color palette to replace the default palette; Hex strings are required, such as ['#f50']|[How to Use](../charts/zh-cn/chart-color-list)|
|isDarkTheme|`boolean`|false|Optional, specifies the current chart theme as a dark theme, independent of the global theme||

### d-sankey-chart Events

|Parameter|Type|Default|Description|
|---|---|---|---|
|chartReady|`EventEmitter<any>`|--|Returns the echart instance after the chart has loaded|

## Interfaces & Type Definitions

### chartConfig

```ts
  chartConfig: {
    // Whether dragging is allowed to move the coordinate system
    allowDrag?: boolean;
    // Level depth; if not passed in, it is looked up in data.info
    levelDepth?: number;
    // Left margin of the overall coordinate system; applicable when the coordinate system position needs to be adjusted manually
    leftPosition?: number;
    // Base color of the flow links, to which 0.1 transparency is added
    lineColor?: string;
    // Column width, which is the node width plus the width of a link
    colWidth?: number;
    // Node width
    nodeWidth?: number;
    // Whether to show the header step bar
    showStepTitle?: boolean;
    // Whether to enable echarts' built-in iterative algorithm to automatically determine node positions; can be enabled when depth is not passed in for nodes, and the number passed in is the number of iterations
    // Note: too many iterations will cause rendering lag
    layoutIterations?: number;
  }
```

### CommonDataSet

```ts
/**
 * Sankey chart data structure
 */
export interface SankeyData {
  nodes?: Array<{
    name: string;
    value?: number; // Data volume
    exit?: number; // Data outflow volume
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
    title?: string; // Header step information title
    subtitle?: string; // Subtitle
  }>;
}
```
