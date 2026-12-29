# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import it in the module:

```ts
import { BarChartModule } from "@avenueui/devui-charts/bar-chart";
```

```html
<div>
  <d-bar-chart
    [data]="data"
    [chartConfig]="chartConfig"
    (chartReady)="onReady($event)"
  ></d-bar-chart>
</div>
<div>
  <h3>Vertical Grouped Bar Chart</h3>
  <d-bar-chart
    [data]="dataGroup"
    [chartConfig]="chartConfig2"
    (chartReady)="onReady($event)"
  ></d-bar-chart>
</div>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-demo-echarts-temp-bar-chart",
  templateUrl: "./echarts-temp-bar-chart.component.html",
})
export class EchartsTempBarChartComponent {
  constructor() {}
  dataGroup = {
    axisData: [
      "Matcha Latte",
      "Milk Tea",
      "Cheese Cocoa",
      "Walnut Brownie",
      "aa Latte",
    ],
    "2015": [23.3, 33.1, 46.4, 52.4, 63.3],
    "2016": [45.8, 53.4, 65.2, 73.9, 85.8],
    "2017": [33.7, 45.1, 72.5, 69.1, 53.7],
  };
  data = {
    axisData: [
      "Matcha Latte",
      "Milk Tea",
      "Cheese Cocoa",
      "Walnut Brownie",
      "aa Latte",
    ],
    "2015": [23.3, 33.1, 46.4, 52.4, 63.3],
  };

  chartConfig = {};

  customBarConfig = {
    customBarColor: {
      "2015": [null, null, null, null, "#f66f6a"],
    },
  };

  chartConfig2 = {
    yName: "Domestic Sales",
    yName2: "Overseas Sales",
    rightYAxis: ["2016"],
    unit: "Y",
    unit2: "$",
  };

  onReady(echart) {
    console.log(echart);
  }
}
```

## d-bar-chart

### d-bar-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|data|[`CommonDataSet`](#CommonDataSet)|--|Required. Bar chart data|[Basic Bar Chart](demo#echarts-temp-bar-chart)|
|type|`'basic'  \|'lineBar' \|'two' \|'horizontal' \|'simple'`|'basic'|Optional. The bar chart template style type|[Basic Bar Chart](demo#echarts-temp-bar-chart)|
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional. Bar chart configuration parameters|[Basic Bar Chart](demo#echarts-temp-bar-chart)|
|customOption|`echart option`|--|Optional. The native echart option configuration; custom configuration can override the component configuration|[Two-Way Bar Chart](demo#echarts-bar-two)|
|width|`string`|'100%'|Optional. Chart width|[Basic Bar Chart](demo#echarts-temp-bar-chart)|
|height|`string`|'400px'|Optional. Chart height|[Basic Bar Chart](demo#echarts-temp-bar-chart)|
|autoResize|`boolean`|true|Optional. Whether to adapt the size automatically when the window changes||
|sharedUrl|`string`|''|Optional. The share URL used when sharing the image; defaults to the current URL||
|renderType|`'canvas' \|'svg'`|canvas|Optional. The chart rendering mode, defaulting to canvas. Use svg rendering to avoid blurriness caused by scaling||
|autoShowNodata|`boolean`|true|Optional. Whether to automatically display the no-data image, defaulting to true. It needs to be turned off proactively for small charts so that the no-data image can be displayed||
|colorList|`string[]`|--|Optional. Pass in a color palette to replace the default palette. Hex strings are required, e.g. ['#f50']|[How to Use](../charts/zh-cn/chart-color-list)|
|tooltipHeaderFormatter|`(param) => string`|--|Optional. The custom function for the data header of the tooltip's default label; defaults to the corresponding axis data point name||
|tooltipFooterFormatter|`(param) => string`|--|Optional. The custom function for the bottom HTML of the tooltip's default label||
|tooltipMaxWidth|`string`|'400px'|Optional. The maximum width of the tooltip; overflow content is wrapped||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Optional. Pass in a callback that returns a responsive configuration; the returned items are object-merged with the original configuration|[How to Use](../charts/zh-cn/chart-responsive)|
|isDarkTheme|`boolean`|false|Optional. Specifies that the current chart theme is a dark theme and is not affected by the global theme||

### d-bar-chart Events

|Parameter|Type|Default|Description|
|---|---|---|---|
|chartReady|`EventEmitter<any>`|--|Returns the echart instance after the chart is loaded|
|chartSelectedChange|`EventEmitter<{type: 'single' \|'series' \|'blur', param: echartsEvent}>`|--|The select and deselect events emitted after the selection mode is set|

## Interface & Type Definitions

### chartConfig

```ts
  chartConfig?: {
    // x-axis name
    xName?: string;

    // y-axis name
    yName?: string;

    // right y-axis name
    yName2?: string;

    // left y-axis name unit
    unit?: string;

    // right y-axis name unit
    unit2?: string;

    // Whether there is a bar background, default false
    showBackground?: boolean;

    // Whether to display the data size label of each bar after the bar background
    showDataLabelAfterBg?: boolean;

    // Whether to display the x-axis
    showXAxis?: boolean;

    // Whether to display the y-axis
    showYAxis?: boolean;

    // Whether to hide the legend
    hideLegend?: boolean;

    // legend position
    legendPosition?: 'top' | 'right';

    // Threshold line array
    thresholdList?: [number[], number[]];

    // Bars exceeding this threshold gradually turn red
    redNumber?: number;

    // Bar width
    barWidth?: number | string;

    // Maximum bar width
    barMaxWidth?: number | string;

    // Whether to simplify the tooltip; when simplified, only the value is displayed
    simpleTooltip?: boolean;

    // Distance between bars of the same series
    barCategoryGap?: number | string;

    // Rounded corners of bars
    barBorderRadius?: number | string;

    // In horizontal mode, sets whether the axis label is inside or outside
    yLabelInside?: boolean;

    // Whether to enable selectable mode, which is divided into single data selection and series selection
    selectedMode?: false | 'single' | 'series';

    // Distance between bars of different series
    barGap?: number | string;

    // Whether the data is stacked
    isStack?: boolean;

    // Whether to display the total in stacked mode; displayed by default
    showTotal?: boolean

    // Whether to display bar data labels; only valid for basic and horizontal bar charts
    showLabel?: boolean;

    // Whether to display the stack label of the stacked bar chart; only valid in the stacked mode of the basic bar chart
    showStackLabel?: boolean;

    // The mapping value of the right y-axis; only valid for the basic type
    rightYAxis?: string[];

    // List of line data in a line-bar chart
    lineAxis?: string[]

    // Line type in a line-bar chart
    lineType?: 'basic' | 'bolder';

    // Whether the line displays the covered area
    lineShowArea?: boolean;

    // Whether x-axis zooming is supported
    showXDataZoom?: boolean;
    // Whether y-axis zooming is supported
    showYDataZoom?: boolean;
    // Whether to display the zoom control bar; if not displayed, zooming is only possible with the mouse wheel
    showZoomControlBar?: boolean;
    // The initial zoom range, in percentage, default 0-25%, [0,25].
    dataZoomRange?: number[];

    // Whether to allow hover tooltip; use when tooltip content needs to be scrolled
    canHoverTooltip?: boolean;

    // Sorts the order in which tooltip data is displayed; not sorted by default
    tooltipOrder?: 'valueAsc' | 'valueDesc';

    // The distance from the coordinate system to the top, bottom, left, and right boundaries of the canvas
    gridTopPadding?: number | string;
    gridBottomPadding?: number | string;
    gridRightPadding?: number | string;
    gridLeftPadding?: number | string;

    // Customize the color of a certain bar; only valid in basic and simple modes
    customBarColor?: {
      [prop: string]: string[];
    };
  };
```

### CommonDataSet

```ts
/**
 * @example:
 * data = [
 *   ['product', '2015', '2016', '2017'],
 *   ['Matcha Latte', 43.3, 85.8, 93.7],
 *   ['Milk Tea', 83.1, 73.4, 55.1],
 *   ['Cheese Cocoa', 86.4, 65.2, 82.5],
 *   ['Walnut Brownie', 72.4, 53.9, 39.1],
 * ];
 */

CommonDataSet: (Array < string) | (number > []);
```
