# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import it in your module:

```ts
import { HexBinChartModule } from "@avenueui/devui-charts/hex-bin-chart";
```

```html
<h2>Gradient by Value</h2>
<div>
  <d-hex-bin-chart
    #chart
    [data]="data"
    [chartConfig]="chartConfig"
    [width]="'500px'"
  ></d-hex-bin-chart>
</div>

<h2>Set Color by Status</h2>
<div>
  <d-hex-bin-chart
    #chart
    [data]="data2"
    [type]="'status'"
    [chartConfig]="chartConfig"
    [width]="'500px'"
  ></d-hex-bin-chart>
</div>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic-hex-bin-chart",
  templateUrl: "./basic-hex-bin-chart.component.html",
})
export class BasicHexBinChartComponent {
  statusList = ["danger", "warning", "attention", "safty", "hints", "disable"];
  data = {
    axisData: new Array(70).fill(1).map((t, i) => "service" + i),
    Load: new Array(70).fill(1).map((value) => (Math.random() * 10).toFixed(2)),
  };

  data2 = {
    axisData: new Array(70).fill(1).map((t, i) => "service" + i),
    status: new Array(70)
      .fill(1)
      .map((value) => this.statusList[Math.floor(Math.random() * 6)]),
  };

  chartConfig = {
    min: 0,
    max: 10,
    showController: true,
    fixedBinEdge: 28,
    controllerLocation: "top",
    customStatusObj: {
      danger: "#F65E59",
      warning: "#FA8831",
      attention: "#F3C836",
      safty: "#4FBF67",
      hints: "#419AF2",
      disable: "#CACBCC",
    },
  };
}
```

## d-hex-bin-chart

### d-hex-bin-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|data|[`CommonDataSet`](#CommonDataSet)|--|Required, hex bin chart data|[Auto Layout Hex Bin Chart](demo#d-hex-bin-chart)|
|type|`'basic' \|'status'`|'basic'|Optional, hex bin chart template style type|[Auto Layout Hex Bin Chart](demo#d-hex-bin-chart)|
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional, hex bin chart configuration parameters|[Auto Layout Hex Bin Chart](demo#d-hex-bin-chart)|
|customOption|`echart option`|--|Optional, native echart option configuration; custom configuration can override the component configuration|
|width|`string`|'100%'|Optional, chart width|[Auto Layout Hex Bin Chart](demo#d-hex-bin-chart)|
|height|`string`|'400px'|Optional, chart height|[Auto Layout Hex Bin Chart](demo#d-hex-bin-chart)|
|autoResize|`boolean`|true|Optional, whether to adapt the size automatically when the window changes||
|sharedUrl|`string`|''|Optional, custom share URL when sharing the image. Defaults to the current URL||
|autoShowNodata|`boolean`|true|Optional, whether to automatically show the no-data image. Defaults to true. For small charts it should be actively turned off to prevent the no-data image from being cut off||
|colorList|`string[]`|--|Optional, pass in a color palette to replace the default palette; Hex strings are required, such as ['#f50']|[How to Use](../charts/zh-cn/chart-color-list)|
|renderType|`'canvas' \|'svg'`|canvas|Optional, chart rendering mode. Defaults to canvas. If blurriness is caused by scaling, svg rendering can be used to avoid it||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Optional, pass in a callback function that returns a responsive configuration; the returned items are object-merged with the original configuration|[How to Use](../charts/zh-cn/chart-responsive)|
|isDarkTheme|`boolean`|false|Optional, specifies the current chart theme as a dark theme, independent of the global theme||

## d-hex-bin-chart Events

|Parameter|Type|Default|Description|
|---|---|---|---|
|chartReady|`EventEmitter<any>`|--|Returns the echart instance after the chart has loaded|

## Interfaces & Type Definitions

### chartConfig

```ts
  chartConfig: {
    // Minimum value of the input data
    min: number;

    // Maximum value of the input data
    max: number;

    // Bin color, rendered in shades according to the input value and the min/max values
    color?: string;

    // Number of bin columns
    colNum: number;

    // Number of bin rows
    rowNum: number;

    // Whether to show the controller, which controls the display
    showController?: boolean;

    // Controller position, only valid in the status type
    controllerLocation?: 'right' | 'top';

    // Layout mode for auto layout: fill or square
    autoLayoutType?: 'cover' | 'contain';

    // Status colors in status mode
    dangerousColor?: string;
    warningColor?: string;
    attentionColor?: string;
    saftyColor?: string;

    // Fixed bin edge length, in px
    fixedBinEdge?: number;

    // Custom status object; the property name is the status name and the value is the status color
    customStatusObj?: {
      [status: string]: string;
    };
    // Whether to show status text in the legend
    showStatusText?: boolean;
    // Whether to allow hover tooltip; use when the tooltip content needs to be scrolled
    canHoverTooltip?: boolean;
    // Distance from the rendering area to the right edge
    gridPaddingRight?: number;
    // Distance from the rendering area to the top edge
    gridPaddingTop?: number;

    // Whether to show the label inside the bin
    showLabel?: boolean;
  }
```

### CommonDataSet

```ts
/**
 * @example:
 *  data = {
 *     axisData': ['service1', 'service2', 'service3'],
 *      'Load': [ 30, 20, 83],
 *  }
 */
export interface CommonDataSet {
  axisData: Array<string>;
  [properName: string]: Array<number>;
}
```
