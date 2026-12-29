# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import it in your module:

```ts
import { PieChartModule } from '@avenueui/devui-charts/pie-chart';
```

```html
<div>
  <d-pie-chart [type]="'basic'" [data]="data" [chartConfig]="chartConfig" (chartReady)="onReady($event)" [width]="'600px'"></d-pie-chart>
</div>
<div>
  <h3>doughnut type</h3>
  <d-pie-chart
    [type]="'basic'"
    [data]="data"
    [width]="'600px'"
    [chartConfig]="doughnutChartConfig"
    (chartReady)="onReady($event)"
  ></d-pie-chart>
</div>
```

```typescript
import { Component } from '@angular/core';

@Component({
  selector: 'd-basic-pie-demo',
  templateUrl: './basic-pie-demo.component.html',
})
export class BasicPieDemoComponent {
  data = {
    axisData: ['Number of data centers'],
    Wuhan: [273],
    Beijing: [250],
    Shanghai: [200],
    Chongqing: [160],
    Chengdu: [150],
    Qingdao: [110],
  };
  chartConfig = {
  };
  doughnutChartConfig = {
    radius: ['40%', '70%'],
    borderWidth: 1,
    showTotalInCenter: true,
    legendPosition: 'left',
    legendShowData: true,
    showLabel: false
  };

  onReady(echart) {
    console.log(echart);
  }
}
```

## d-pie-chart

### d-pie-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|data|[`CommonDataSet`](#CommonDataSet)|--|Required, pie chart data|[Pie Chart](demo#basic-pie-chartDemo)|
|type|`'basic' \|'nested'`|'basic'|Optional, pie chart template style type|[Pie Chart](demo#basic-pie-chartDemo)|
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional, pie chart configuration parameters|[Pie Chart](demo#basic-pie-chartDemo)|
|customOption|`echart option`|--|Optional, native echart option configuration; custom configuration can override the component configuration||
|width|`string`|'100%'|Optional, chart width|[Pie Chart](demo#basic-pie-chartDemo)|
|height|`string`|'400px'|Optional, chart height|[Pie Chart](demo#basic-pie-chartDemo)|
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

## d-pie-chart Events

|Parameter|Type|Default|Description|
|---|---|---|---|
|chartReady|`EventEmitter<any>`|--|Returns the echart instance after the chart has loaded|
|chartSelectedChange|`EventEmitter<{type: 'single' \|'series' \|'blur', param: echartsEvent}>`|--|Selection and deselection events emitted after the selection mode is set|

## Interfaces & Type Definitions

### chartConfig

```ts
  chartConfig: {
    // Optional, radius
    radius?: string | string[];

    // Whether to hide the legend
    hideLegend? : boolean;

    // Legend position
    legendPosition? : 'top' | 'right';

    // Border radius
    borderRadius?: number | number[] | string | string[];

    // Border color
    borderColor?: string;

    // Border width
    borderWidth?: number;

    // Rose pie chart type
    roseType?: string | boolean;

    // Data unit
    unit?: string;

    // Whether to show the total in the center; use it with doughnut charts
    showTotalInCenter?: boolean;

    // Font size of the total shown in the center
    centerLabelFontSize?: number;

    // Whether the legend shows data by default
    legendShowData?: boolean;

    // Whether to allow hover tooltip; use when the tooltip content needs to be scrolled
    canHoverTooltip?: boolean;
    // Whether to show labels
    showLabel?: boolean;

    // Whether to enable selection mode, which can select a single data point or a series
    selectedMode?: false | 'single' | 'series';

    // Whether to show the connecting lines between labels and the shape; shown by default
    showLabelLine?: boolean;

    // Data of the inner pie chart under the children type
    innerDataList?: string[];

    // Radius of the inner pie chart under the children type; defaults to '40%'
    innerDataRadius?: string | string[];

    // Positioning parameters: distance of the pie chart center from the top and left sides
    top?: number | string;
    left?: number | string;

    // Whether to display the pie chart as a semicircle; only effective for the basic type
    isSemicircle?: boolean;
  };
```

### CommonDataSet

```ts
  /**
   * @example:
   *
   * data = {
    axisData: ['Number of data centers'],
    Wuhan: [273],
    Beijing: [250],
    Shanghai: [200],
    Chongqing: [160],
    Chengdu: [150],
    Qingdao: [18],
    Xiamen: [26],
    Shenzhen: [41],
    Haikou: [44],
    Dalian: [47],
    Shenyang: [50],
    };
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
