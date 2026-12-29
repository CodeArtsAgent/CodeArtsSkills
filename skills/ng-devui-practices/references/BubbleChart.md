<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import it in the module:

```ts
import { GraphBubbleChartModule } from "@avenueui/devui-charts";
```

Use it in the page:

```xml
<d-graph-bubble-chart></d-graph-bubble-chart>
```


## Basic Demo

```html
<div style="text-align: center">
  <d-graph-bubble-chart #chart [data]="data" [chartConfig]="chartConfig"></d-graph-bubble-chart>
</div>
```

```ts
import { Component } from '@angular/core';

@Component({
  selector: 'd-basic-graph-bubble-chart',
  templateUrl: './basic-graph-bubble-chart.component.html'
})
export class BasicGraphBubbleChartComponent {
  data = {
    'axisData': ['Combat Power'],
    'Han Fei': [100],
    'Wang Fei': [200],
    'Li Fei': [240],
    'Li Shishi': [300],
    'Luo Cheng': [400],
    'Zhao Jie': [500],
    'Wang Xiaoqian': [600],
    'Li Ming': [700],
    'Li Jie': [800],
    'Han Fei': [1000]
  };

  chartConfig = {
    min: 100,
    max: 1000,
    maxSize: 200,
    minSize: 50,
    fixMaxPosition: [600, 200],
    detailInfo: {
      'Han Fei': {
        imgSrc: "assets/charts/default.png",
        userName: 'Example User',
        'Number of Issue Cases': '28',
        'Number of Created Cases': '42',
        'Main Issue Case Type': 'Expected Result Writing'
      }
    }
  };
}

```

## d-graph-bubble-chart

### d-graph-bubble-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|data|[`CommonDataSet`](#CommonDataSet)|--|Required. Bubble data|
|type|`'basic'`|'basic'|Optional. The relationship bubble chart type|
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional. Relationship bubble chart configuration parameters|
|customOption|`echart option`|--|Optional. The native echart option configuration; custom configuration can override the component configuration. Objects and arrays can override each other, and the string 'undefined' can be used to delete properties|
|width|`string`|'100%'|Optional. Chart width|
|height|`string`|'400px'|Optional. Chart height|
|autoResize|`boolean`|true|Optional. Whether to adapt the size automatically when the window changes|
|autoShowNodata|`boolean`|true|Optional. Whether to automatically display the no-data image, defaulting to true. It needs to be turned off proactively for small charts so that the no-data image can be displayed|
|colorList|`string[]`|--|Optional. Pass in a color palette to replace the default palette. Hex strings are required, e.g. ['#f50']|
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Optional. Pass in a callback that returns a responsive configuration; the returned items are object-merged with the original configuration|
|isDarkTheme|`boolean`|false|Optional. Specifies that the current chart theme is a dark theme and is not affected by the global theme|

## Interface & Type Definitions

### chartConfig

```ts
  chartConfig: {
    min?: number;
    max?: number;
    minSize?: number;
    maxSize?: number;
    fixMaxPosition?: number[];
    gravity?: number;
    detailInfo?: {
      imgSrc?: string;
      userName?: string;
      [prop: string]: string;
    };
  }
```

### CommonDataSet

```ts
  /**
   * Single data is recommended for relationship data
   * @example:
   * data = {
   *    'axisData': ['Traffic'],
   *    'Han Fei': [100],
   *    'Wang Fei': [200],
   *    'Li Fei': [240],
   *  }
   */
  CommonDataSet {
    axisData: Array<string>;
    /**
     * propName is the data series name, and the value array is the corresponding data
     */
    [propName: string]: [number];
  }
```
