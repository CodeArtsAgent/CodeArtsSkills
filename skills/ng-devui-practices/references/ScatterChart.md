# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import it in your module:

```ts
import { ScatterChartModule } from "@avenueui/devui-charts/scatter-chart";
```

```html
<!-- Basic Scatter Chart -->
<d-scatter-chart
  [type]="'basic'"
  [data]="data1"
  [chartConfig]="chartConfig"
  (chartReady)="onReady($event)"
></d-scatter-chart>
<!-- Bubble Chart -->
<d-scatter-chart
  [type]="'bubble'"
  [data]="data2"
  [chartConfig]="chartConfig"
  (chartReady)="onReady($event)"
></d-scatter-chart>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic-scatter-demo",
  templateUrl: "./basic-scatter-demo.component.html",
})
export class BasicScatterDemoComponent {
  data1 = {
    axisData: [4, 6, 12, 15, 17, 23, 24, 29],
    GroupA: [null, 1000, 932, 901, 934, 290, 730, 620],
    GroupB: [223, null, null, 801, 434, 1400, 1130, 1020],
  };
  data2 = {
    axisData: [4, 6, 12, 15, 17, 23, 24, 29],
    GroupA: [null, 1000, 932, 901, 934, 290, 730, 620],
    GroupB: [223, null, null, 801, 434, 1400, 1130, 1020],
  };
  chartConfig = {};

  onReady(echart) {
    console.log(echart);
  }
}
```

## d-scatter-chart

### d-scatter-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|data|[`CommonDataSet`](#CommonDataSet)|--|Required, scatter chart data|[Scatter Chart](demo#basic-scatter-chartDemo)|
|type|`'basic' \|'bubble'`|'basic'|Optional, scatter chart template style type|[Scatter Chart](demo#basic-scatter-chartDemo)|
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional, line chart configuration parameters|[Scatter Chart](demo#basic-scatter-chartDemo)|
|customOption|`echart option`|--|Optional, native echart option configuration; custom configuration can override the component configuration||
|width|`string`|'100%'|Optional, chart width|[Scatter Chart](demo#basic-scatter-chartDemo)|
|height|`string`|'400px'|Optional, chart height|[Scatter Chart](demo#basic-scatter-chartDemo)|
|autoResize|`boolean`|true|Optional, whether to adapt the size automatically when the window changes||
|sharedUrl|`string`|''|Optional, custom share URL when sharing the image. Defaults to the current URL||
|autoShowNodata|`boolean`|true|Optional, whether to automatically show the no-data image. Defaults to true. For small charts it should be actively turned off to prevent the no-data image from being cut off||
|colorList|`string[]`|--|Optional, pass in a color palette to replace the default palette; Hex strings are required, such as ['#f50']|[How to Use](../charts/zh-cn/chart-color-list)|
|renderType|`'canvas' \|'svg'`|canvas|Optional, chart rendering mode. Defaults to canvas. If blurriness is caused by scaling, svg rendering can be used to avoid it||
|tooltipHeaderFormatter|`(param) => string`|--|Optional, custom function for the tooltip's default label header; defaults to the corresponding axis data point name||
|tooltipFooterFormatter|`(param) => string`|--|Optional, custom function for the tooltip's default label footer HTML||
|tooltipMaxWidth|`string`|'400px'|Optional, maximum width of the tooltip; content beyond it wraps to a new line||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Optional, pass in a callback function that returns a responsive configuration; the returned items are object-merged with the original configuration|[How to Use](../charts/zh-cn/chart-responsive)|
|isDarkTheme|`boolean`|false|Optional, specifies the current chart theme as a dark theme, independent of the global theme||

### d-scatter-chart Events

|Parameter|Type|Default|Description|
|---|---|---|---|
|chartReady|`EventEmitter<any>`|--|Returns the echart instance after the chart has loaded|
|chartSelectedChange|`EventEmitter<{type: 'single' \|'series' \|'blur', param: echartsEvent}>`|--|Selection and deselection events emitted after the selection mode is set|

## Interfaces & Type Definitions

### chartConfig

```ts
  chartConfig: {
    // x-axis name
    xName?: string;

    // y-axis name
    yName?: string;

    // Right y-axis name
    yName2?: string;

    // Whether to hide the legend
    hideLegend?: boolean;

    // Legend position
    legendPosition?: 'top' | 'right';

    // Whether to show the x-axis
    showXAxis?: boolean;

    // Mapped value of the right y-axis, only valid for the basic type
    rightYAxis?: string[];

    // Unit of the left y-axis name
    unit?: string;

    // Unit of the right y-axis name
    unit2?: string;
    // Whether to show the y-axis
    showYAxis?: boolean;

    // Whether to show the graphic border
    hideBorder?: boolean;

    // Whether to enable selection mode, which can select a single data point or a series
    selectedMode?: false | 'single' | 'series';

    // Basic scatter chart symbol size
    symbolSize?: number;

    // Bubble chart minimum symbol size
    symbolSizeMin?: number;

    // Bubble chart symbol size expansion factor
    symbolSizeTime?: number;

    // Whether to allow hover tooltip; use when the tooltip content needs to be scrolled
    canHoverTooltip?: boolean;

    // Whether x-axis zooming is supported
    showXDataZoom?: boolean;
    // Whether to show the zoom control bar; if not shown, only mouse wheel zooming is available
    showZoomControlBar?: boolean;
    // Initial zoom range in percent; defaults to 0-25%, [0,25].
    dataZoomRange?: number[];

    // Distance from the coordinate system to the top, bottom, left, and right canvas boundaries
    gridTopPadding?: number | string;
    gridBottomPadding?: number | string;
    gridRightPadding?: number | string;
    gridLeftPadding?: number | string;
  };
```

### CommonDataSet

```ts
  /**
   * @example:
   *  data = {
   *    'axisData': [4, 6, 12, 15, 17, 23, 24, 29],
   *    'GroupA': [null, 1000, 932, 901, 934, 290, 730, 620],
   *    'GroupB': [223, null, null, 801, 434, 1400, 1130, 1020]
   *  };
   */
  CommonDataSet {
    /**
     * Required, axis data. For example, for a 2D coordinate system it is the x-axis data, for a pie chart it is the category data, and for a radar chart it is the radar dimension
     */
    axisData: Array<string | number>;
    /**
     * properName is the data series name, and the value array is the corresponding data
     */
    [properName: string]: Array<number>;
  }
```
