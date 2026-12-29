# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import it in your module:

```ts
import { RadarChartModule } from "@avenueui/devui-charts/radar-chart";
```

```html
<d-radar-chart
  [data]="data"
  [chartConfig]="chartConfig"
  (chartReady)="onReady($event)"
></d-radar-chart>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic-radar",
  templateUrl: "./echarts-temp-radar-chart.component.html",
})
export class EchartsTempDemoRadarChartComponent {
  data = {
    axisData: ["Cluster load", "Network", "Disk IO", "Memory usage", "CPU usage"],
    "192-168-20-16": [4300, 10000, 28000, 15000, 50000],
  };
  chartConfig = {
    shape: "circle",
    splitNumber: 5,
    showSplitLine: true,
    showSplitArea: false,
    showAxisLine: true,
    indicator: [
      {
        name: "Cluster load",
        max: 6500,
      },
      {
        name: "Network",
        max: 16000,
      },
      {
        name: "Disk IO",
        max: 30000,
      },
      {
        name: "Memory usage",
        max: 38000,
      },
      {
        name: "CPU usage",
        max: 52000,
      },
    ],
  };

  onReady(echart) {
    console.log(echart);
  }
}
```

## d-radar-chart

## d-radar-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|data|[`CommonDataSet`](#CommonDataSet)|--|Required, radar chart data|[Basic Radar Chart](demo#radar-chartDemo)|
|type|`'basic' \|'multiple'`|'basic'|Optional, radar chart template style type|[Basic Radar Chart](demo#radar-chartDemo) / [Multi-Series Radar Chart](demo#radar-chartMultipleDemo)|
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional, radar chart configuration parameters|[Basic Radar Chart](demo#radar-chartDemo)|
|customOption|`echart option`|--|Optional, native echart option configuration; custom configuration can override the component configuration||
|width|`string`|'100%'|Optional, chart width|[Basic Radar Chart](demo#radar-chartDemo)|
|height|`string`|'400px'|Optional, chart height|[Basic Radar Chart](demo#radar-chartDemo)|
|autoResize|`boolean`|true|Optional, whether to adapt the size automatically when the window changes||
|sharedUrl|`string`|''|Optional, custom share URL when sharing the image. Defaults to the current URL||
|autoShowNodata|`boolean`|true|Optional, whether to automatically show the no-data image. Defaults to true. For small charts it should be actively turned off to prevent the no-data image from being cut off||
|colorList|`string[]`|--|Optional, pass in a color palette to replace the default palette; Hex strings are required, such as ['#f50']|[How to Use](../charts/zh-cn/chart-color-list)|
|renderType|`'canvas' \|'svg'`|canvas|Optional, chart rendering mode. Defaults to canvas. If blurriness is caused by scaling, svg rendering can be used to avoid it||
|tooltipHeaderFormatter|`(param) => string`|--|Optional, custom function for the tooltip's default label header; defaults to the corresponding axis data point name||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Optional, pass in a callback function that returns a responsive configuration; the returned items are object-merged with the original configuration|[How to Use](../charts/zh-cn/chart-responsive)|
|isDarkTheme|`boolean`|false|Optional, specifies the current chart theme as a dark theme, independent of the global theme||

## d-radar-chart Events

|Parameter|Type|Default|Description|
|---|---|---|---|
|chartReady|`EventEmitter<any>`|--|Returns the echart instance after the chart has loaded|

## Interfaces & Type Definitions

### chartConfig

```ts
  chartConfig: {
    shape?: 'polygon' | 'circle';
    splitNumber?: number;
    showSplitLine?: boolean;
    showSplitArea?: boolean;
    showAxisLine?: boolean;
    // Whether to allow hover tooltip; use when the tooltip content needs to be scrolled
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

### CommonDataSet

```ts
  /**
   * @example:
   * data = {
   *    'axisData': ['Cluster load', 'Network', 'Disk IO', 'Memory usage', 'CPU usage'],
   *    '192-168-20-16': [4300, 10000, 28000, 15000, 50000],
   *    '192-168-20-15': [5000, 14000, 28000, 21000, 42000],
   *    '192-168-20-18': [2000, 11000, 30000, 12000, 22000],
   *    '192-168-20-20': [1900, 1000, 18000, 3800, 19000]
   *  }
   */
  CommonDataSet {
    /**
     * Required, axis data. For example, for a 2D coordinate system it is the x-axis data, for a pie chart it is the category data, and for a radar chart it is the radar dimension
     */
    axisData: Array<string>;
    /**
     * properName is the data series name, and the value array is the corresponding data
     */
    [properName: string]: Array<number[]>;
  }
```
