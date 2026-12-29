# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import it in your module:

```ts
import { LineChartModule } from "@avenueui/devui-charts/line-chart";
```

```html
<d-line-chart
  [data]="data"
  (chartReady)="onReady($event)"
  [chartConfig]="chartConfig"
></d-line-chart>
<h3>show stack area</h3>
<d-line-chart
  [data]="data"
  type="basic"
  [chartConfig]="chartConfig2"
  (chartReady)="onReady($event)"
></d-line-chart>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-demo-echarts-temp-line-chart",
  templateUrl: "./echarts-temp-line-chart.component.html",
})
export class EchartsTempLineChartComponent {
  data = {
    axisData: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    GroupA: [820, 932, 901, 934, 1290, 1330, 1320],
    GroupB: [223, 432, 801, 434, 1490, 1130, 1020],
  };
  chartConfig = {};
  chartConfig2 = {
    showArea: false,
    isStack: true,
    onlyOneFocus: true,
  };

  onReady(echart) {
    console.log(echart);
  }

  onchange(data) {
    console.log(data);
  }
}
```

## d-line-chart

### d-line-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|data|[`CommonDataSet`](#CommonDataSet)|--|Required, line chart data|[Basic Line Chart](demo#echarts-temp-line-chart)|
|type|`'basic' \|'threshold' \|'compare' \|'bolder-line' \|'simple' \|'forecasts' \|'future-trend'`|'basic'|Optional, line chart template style type|[Basic Line Chart](demo#echarts-temp-line-chart)|
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional, line chart configuration parameters|[Basic Line Chart](demo#echarts-temp-line-chart)|
|customOption|`echart option`|--|Optional, native echart option configuration; custom configuration can override the component configuration||
|renderType|`'canvas' \|'svg'`|canvas|Optional, chart rendering mode. Defaults to canvas. If blurriness is caused by scaling, svg rendering can be used to avoid it||
|width|`string`|'100%'|Optional, chart width|[Basic Line Chart](demo#echarts-temp-line-chart)|
|height|`string`|'400px'|Optional, chart height|[Basic Line Chart](demo#echarts-temp-line-chart)|
|autoResize|`boolean`|true|Optional, whether to adapt the size automatically when the window changes||
|sharedUrl|`string`|''|Optional, custom share URL when sharing the image. Defaults to the current URL||
|autoShowNodata|`boolean`|true|Optional, whether to automatically show the no-data image. Defaults to true. For small charts it should be actively turned off to prevent the no-data image from being cut off||
|colorList|`string[]`|--|Optional, pass in a color palette to replace the default palette; Hex strings are required, such as ['#f50']|[How to Use](../charts/zh-cn/chart-color-list)|
|tooltipHeaderFormatter|`(param) => string`|--|Optional, custom function for the tooltip's default label header; defaults to the corresponding axis data point name||
|tooltipFooterFormatter|`(param) => string`|--|Optional, custom function for the tooltip's default label footer HTML||
|tooltipMaxWidth|`string`|'400px'|Optional, maximum width of the tooltip; content beyond it wraps to a new line||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Optional, pass in a callback function that returns a responsive configuration; the returned items are object-merged with the original configuration|[How to Use](../charts/zh-cn/chart-responsive)|
|isDarkTheme|`boolean`|false|Optional, specifies the current chart theme as a dark theme, independent of the global theme||

## d-line-chart Events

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

    // Whether it is a curve; defaults to false
    isCurve?: boolean;

    // Whether to stack; defaults to false
    isStack?: boolean;

    // Whether to enable step mode; disabled by default. 'start', 'middle', 'end' indicate the position of the data point on the step surface
    step?: 'start' | 'middle' | 'end' | boolean;

    // Whether to always show in stack mode; shown by default
    showTotal?: boolean

    // Whether to show the x-axis
    showXAxis?: boolean;

    // Whether to show the y-axis
    showYAxis?: boolean;

    // x-axis type, defaults to category; if set to a value axis, axisData must be numeric, and a value axis does not allow stacking (isStack)
    xType?: 'value' | 'category';

    // Whether to hide the legend
    hideLegend?: boolean;

    // Whether to show symbols
    showSymbol?: boolean;

    // Legend position
    legendPosition?: 'top' | 'right';

    // Array of threshold lines
    thresholdList?: number[];

    // Array of threshold line statuses; statuses include 'hints', 'danger', 'warning', 'attention', 'safty', corresponding to different colors
    thresholdStatusList?: string[];

    // Whether to show the area
    showArea?: boolean;

    // Mapped value of the right y-axis, only valid for the basic type
    rightYAxis?: string[];

    // Unit corresponding to the left y-axis data
    unit?: string;

    // Unit corresponding to the right y-axis data
    unit2?: string;

    // Whether to enable selection mode, which can select a single data point or a series
    selectedMode?: false | 'single' | 'series';

    // Range forecast type
    forecasts?: {
      min: number[];
      max: number[];
      outRangeColor?: string;
      areaColor?: string;
    };

    // only future-trend type work
    // Index of the data corresponding to the current time
    currentTimeIndex?: number;
    // Forecast range type: equidistant or diffused
    forecastRangeType?: 'stable' | 'diffused';
    // Range value
    rangeValue?: number;
    // Line type under future-trend type
    lineType?: 'normal' | 'bolder';

    // Whether x-axis zooming is supported
    showXDataZoom?: boolean;
    // Whether to show the zoom control bar; if not shown, only mouse wheel zooming is available
    showZoomControlBar?: boolean;
    // Initial zoom range in percent; defaults to 0-25%, [0,25].
    dataZoomRange?: number[];

    // Sorts the tooltip data display order; no sorting by default
    tooltipOrder?: 'valueAsc' | 'valueDesc';

    // Distance from the coordinate system to the top, bottom, left, and right canvas boundaries
    gridTopPadding?: number | string;
    gridBottomPadding?: number | string;
    gridRightPadding?: number | string;
    gridLeftPadding?: number | string;

    // Whether to allow hover tooltip; use when the tooltip content needs to be scrolled
    canHoverTooltip?: boolean;
    // Whether the basic line chart focuses on only one point
    onlyOneFocus?: boolean;
    // Whether to skip null data and connect lines; defaults to true
    connectNull?: boolean;
  };
```

### CommonDataSet

```ts
/**
 * @example:
 *  data = {
 *     'axisData': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
 *     'GroupA': [820, 932, 901, 934, 1290, 1330, 1320],
 *     'GroupB': [223, 432, 801, 434, 1490, 1130, 1020]
 *  }
 */
export interface CommonDataSet {
  /**
   * Required, axis data. For example, for a 2D coordinate system it is the x-axis data, for a pie chart it is the category data, and for a radar chart it is the radar dimension
   */
  axisData: Array<string | number>;
  /**
   * properName is the data series name, and the value array is the corresponding data
   */
  [properName: string]: Array<string | number>;
}
```
