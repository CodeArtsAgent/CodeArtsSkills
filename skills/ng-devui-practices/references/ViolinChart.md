# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import in your module:

```ts
import { ViolinChartModule } from "@avenueui/devui-charts/violin-chart";
```

## demo

```html
<d-violin-chart [data]="data"></d-violin-chart>
```

```ts
import { Component } from "@angular/core";

@Component({
  selector: "d-basic-violin-demo",
  templateUrl: "./basic-violin-demo.component.html",
})
export class BasicViolinDemoComponent {
  data = {
    axisData: ["Data A"],
    "Series 1": [
      0, 5, 6, 8, 7, 9, 7, 6, 11, 8, 10, 10, 9, 11, 11, 12, 13, 9, 12, 7, 9, 12,
      9, 11, 6, 6, 12, 5, 12, 12, 8, 11, 8, 9, 10, 9, 8, 10, 10, 8, 11, 11, 10,
      6, 13, 10, 11, 10, 12, 8, 8, 11, 14, 9, 12, 10, 8, 9, 13, 10, 14, 13, 11,
      11, 10, 10, 12, 8, 7, 9, 10, 9, 12, 6, 8, 15, 12, 8, 14, 12, 7, 9, 13, 11,
      12, 10, 7, 11, 7, 8, 10, 9, 15, 11, 11, 12, 10, 10, 6, 11, 13, 10, 7, 10,
      8, 12, 9, 11, 12, 13, 8, 13, 9, 13, 11, 10, 6, 9, 10, 10, 9, 0,
    ],
    "Series 2": [
      4, 10, 10, 9, 10, 10, 10, 11, 6, 12, 5, 11, 12, 8, 11, 7, 12, 13, 8, 11,
      10, 7, 4, 7, 10, 10, 13, 9, 10, 9, 8, 9, 14, 10, 7, 12, 9, 11, 11, 11, 12,
      10, 11, 12, 12, 9, 7, 7, 11, 7, 7, 10, 14, 10, 9, 10, 6, 13, 9, 11, 12,
      11, 9, 11, 11, 13, 7, 14, 13, 8, 10, 5, 11, 10, 5, 8, 13, 9, 9, 8, 10, 10,
      8, 12, 16, 14, 7, 9, 9, 14, 8, 13, 9, 11, 11, 8, 6, 9, 10, 7, 11, 14, 11,
      13, 10, 11, 11, 9, 13, 10, 11, 10, 8, 11, 11, 12, 12, 12, 9, 15, 11, 4,
    ],
  };
  chartConfig = {};

  onReady(echart) {
    console.log(echart);
  }
}
```

## d-violin-chart

### d-violin-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|data|[`CommonDataSet`](#CommonDataSet)|--|Required. Violin chart data||
|type|`'basic' \|'compare'`|'basic'|Optional. Violin chart template style type||
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional. Violin chart configuration parameters||
|customOption|`echart option`|--|Optional. Native echart option configuration. Custom configurations can override the component configuration||
|width|`string`|'100%'|Optional. Chart width||
|height|`string`|'400px'|Optional. Chart height||
|autoResize|`boolean`|true|Optional. Whether to adaptively change the size when the window changes||
|autoShowNodata|`boolean`|true|Optional. Whether to automatically display the no-data image. Defaults to true. It should be actively disabled for small charts to avoid the no-data image not fitting||
|colorList|`string[]`|--|Optional. Pass a color palette to replace the default palette. Hex strings must be passed, e.g. ['#f50']|[Usage](../charts/zh-cn/chart-color-list)|
|renderType|`'canvas' \|'svg'`|canvas|Optional. Chart rendering mode. Defaults to canvas. When scaling causes blurring, svg rendering can be used to avoid it||
|tooltipMaxWidth|`string`|'400px'|Optional. Maximum width of the tooltip. Content exceeding it wraps to a new line||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Optional. Pass a callback function that returns the responsive configuration. The returned items are object-merged with the original configuration|[Usage](../charts/zh-cn/chart-responsive)|
|isDarkTheme|`boolean`|false|Optional. Specifies that the current chart theme is a dark theme, unaffected by the global theme||

## d-violin-chart Events

|Parameter|Type|Default|Description|
|---|---|---|---|
|chartReady|`EventEmitter<any>`|--|Returns the echart instance after the chart is loaded|

## Interfaces & Type Definitions

### chartConfig

```ts
  chartConfig: {
    // Optional. Defaults to 1. Configuration for the statistical aggregation precision
    statisticPrecision?: number;
  };
```

### CommonDataSet

```ts
  /**
   * @example:
   *  data = {
   *    'axisData': ['Data A'],
   *    'Group A': [256, 1000, 932, 901, 934, 290, 730, 620],
   *    'Group B': [223, 256, 256, 801, 434, 1400, 1130, 1020]
   *  };
   */
  CommonDataSet {
    /**
     * Required. Axis data. For example, x-axis data for a 2D coordinate system, category data for a pie chart, and radar dimensions for a radar chart
     */
    axisData: Array<string | number>;
    /**
     * properName is the data series name, and the value array is the corresponding data
     */
    [properName: string]: Array<number>;
  }
```
