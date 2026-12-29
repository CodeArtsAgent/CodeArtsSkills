# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import it in the module:

```ts
import { GaugeChartModule } from "@avenueui/devui-charts/gauge-chart";
```

```html
<d-gauge-chart
  [data]="data"
  [chartConfig]="chartConfig"
  [width]="'100%'"
  [height]="'350px'"
  (chartReady)="onReady($event)"
></d-gauge-chart>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic-gauge",
  templateUrl: "./basic-gauge-chart.component.html",
})
export class EchartsTempDemoGaugeChartComponent {
  data = {
    axisData: ["Traffic"],
    TargetCompleted: [155],
  };
  chartConfig = {
    min: 0,
    max: 240,
    unit: "GB",
    showTooltip: true,
    showName: true,
    angleRange: [210, -30],
  };

  onReady(echart) {
    console.log(echart);
  }
}
```

## d-gauge-chart

### d-gauge-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|data|[`CommonDataSet`](#CommonDataSet)|--|Required. Gauge chart data|[Basic Gauge Chart](demo#basic-chart)|
|type|`'basic' \|'status'`|'basic'|Optional. The gauge chart template style type|[Basic Gauge Chart](demo#basic-chart)|
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional. Gauge chart configuration parameters|[Basic Gauge Chart](demo#basic-chart)|
|customOption|`echart option`|--|Optional. The native echart option configuration; custom configuration can override the component configuration||
|renderType|`'canvas' \|'svg'`|canvas|Optional. The chart rendering mode, defaulting to canvas. Use svg rendering to avoid blurriness caused by scaling||
|width|`string`|'100%'|Optional. Chart width|[Basic Gauge Chart](demo#basic-chart)|
|height|`string`|'400px'|Optional. Chart height|[Basic Gauge Chart](demo#basic-chart)|
|autoResize|`boolean`|true|Optional. Whether to adapt the size automatically when the window changes||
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
    // The minimum value of the gauge
    min?: number;
    // The maximum value of the gauge
    max?: number;
    // Whether to display the pointer
    showPointer?: boolean;
    // Whether to include the unit
    unit?: string;
    // Whether tooltip is supported
    showTooltip?: boolean;
    // Whether to display the data name title
    showName?: boolean;
    // Whether to allow hover tooltip; use when tooltip content needs to be scrolled
    canHoverTooltip?: boolean;
    // Font size settings for the gauge number and unit
    numberFontSize?: number;
    unitFontSize?: number;

    // Whether the progress bar uses a gradient color, default true
    showGradientColor?: boolean;
    // The start and end colors of the progress bar gradient
    gradientMaxColor?: string;
    gradientMinColor?: string;
    // The angle range of the gauge
    angleRange?: [number, number];
    // Whether to display the values of the axis start and end points
    showAxisLabel?: boolean;

    /**
     * The color status array under the status type
     * @example:
     * data = [
     *    [0.8, '#F3C836'],
     *    [1, '#F65E59']
     *  ]
     */
    statusColorList?:  Array<[number, string]>;
  }
```

### CommonDataSet

```ts
  /**
   * Single data is recommended for gauge chart data
   * @example:
   * data = {
   *    'axisData': ['Traffic'],
   *    'Visits': [55],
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
