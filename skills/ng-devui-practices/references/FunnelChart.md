# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import it in the module:

```ts
import { FunnelChartModule } from "@avenueui/devui-charts/funnel-chart";
```

```html
<d-funnel-chart
  [data]="data"
  [chartConfig]="chartConfig"
  [width]="'700px'"
  (chartReady)="onReady($event)"
></d-funnel-chart>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic-funnel",
  templateUrl: "./echarts-temp-funnel-chart.component.html",
})
export class EchartsTempDemoFunnelChartComponent {
  data = {
    axisData: ["Statistics Count"],
    Visits: [55],
    Consultations: [35],
    Orders: [20],
    Clicks: [80],
  };
  chartConfig = {
    min: 20,
    max: 100,
  };

  onReady(echart) {
    console.log(echart);
  }
}
```

## d-funnel-chart

### d-funnel-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|data|[`CommonDataSet`](#CommonDataSet)|--|Required. Funnel chart data|[Basic Funnel Chart](demo#basic-chart)|
|type|`'basic'`|'basic'|Optional. The funnel chart template style type|[Basic Funnel Chart](demo#basic-chart)|
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional. Funnel chart configuration parameters|[Basic Funnel Chart](demo#basic-chart)|
|customOption|`echart option`|--|Optional. The native echart option configuration; custom configuration can override the component configuration||
|width|`string`|'100%'|Optional. Chart width|[Basic Funnel Chart](demo#basic-chart)|
|height|`string`|'400px'|Optional. Chart height|[Basic Funnel Chart](demo#basic-chart)|
|autoResize|`boolean`|true|Optional. Whether to adapt the size automatically when the window changes||
|renderType|`'canvas' \|'svg'`|canvas|Optional. The chart rendering mode, defaulting to canvas. Use svg rendering to avoid blurriness caused by scaling||
|sharedUrl|`string`|''|Optional. The share URL used when sharing the image; defaults to the current URL||
|autoShowNodata|`boolean`|true|Optional. Whether to automatically display the no-data image, defaulting to true. It needs to be turned off proactively for small charts so that the no-data image can be displayed||
|colorList|`string[]`|--|Optional. Pass in a color palette to replace the default palette. Hex strings are required, e.g. ['#f50']|[How to Use](../charts/zh-cn/chart-color-list)|
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Optional. Pass in a callback that returns a responsive configuration; the returned items are object-merged with the original configuration|[How to Use](../charts/zh-cn/chart-responsive)|
|isDarkTheme|`boolean`|false|Optional. Specifies that the current chart theme is a dark theme and is not affected by the global theme||

### d-radar-chart Events

|Parameter|Type|Default|Description|
|---|---|---|---|
|chartReady|`EventEmitter<any>`|--|Returns the echart instance after the chart is loaded|

## Interface & Type Definitions

### chartConfig

```ts
  chartConfig: {
    // The minimum data value; if not passed, the minimum data value is obtained automatically
    min?: number;
    // The maximum data value; if not passed, the maximum data value is obtained automatically
    max?: number;
    // Legend position
    legendPosition?: 'top' | 'right';
    // Whether to hide the legend
    hideLegend?: boolean;
    // Data unit
    unit?: string;
    // Whether to allow hover tooltip; use when tooltip content needs to be scrolled
    canHoverTooltip?: boolean;

    top?: number | string;
    left?: number | string;
    width?: string;
  }
```

### CommonDataSet

```ts
/**
 * @example:
 * data = {
 *    'axisData': ['Statistics Count'],
 *    'Visits': [55],
 *    'Consultations': [35],
 *    'Orders': [20],
 *    'Clicks': [80]
 *  }
 */
CommonDataSet {
  axisData: Array<string>;
  /**
   * properName is the data series name, and the value array is the corresponding data
   */
  [properName: string]: [number];
}
```
