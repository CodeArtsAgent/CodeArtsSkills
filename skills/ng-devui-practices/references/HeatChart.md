# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import it in your module:

```ts
import { HeatChartModule } from "@avenueui/devui-charts/heat-chart";
```

```html
<d-heat-chart [data]="data" [chartConfig]="chartConfig"></d-heat-chart>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-demo-echarts-temp-heat-chart",
  templateUrl: "./echarts-temp-heat-chart.component.html",
})
export class EchartsTempHeatChartComponent {
  data = {
    axisData: [
      [
        "1",
        "2",
        "3",
        "4",
        "5",
        "6",
        "7",
        "8",
        "9",
        "10",
        "11",
        "12",
        "13",
        "14",
        "15",
        "16",
        "17",
        "18",
        "19",
        "20",
        "21",
        "22",
      ],
      ["United States", "China", "Germany", "India", "United Kingdom"],
    ],
    // Axis data should use strings; numbers will be treated as axis indexes
    TrafficDistribution: [
      ["1", "Germany", 1],
      ["2", "United States", 40],
      ["3", "United States", 80],
      ["4", "China", 80],
      ["2", "Germany", 1],
      ["8", "United States", 40],
      ["13", "United States", 10],
      ["14", "China", 20],
      ["2", "India", 1],
      ["8", "United Kingdom", 40],
      ["21", "United States", 10],
      ["20", "China", 40],
      ["13", "India", 1],
      ["14", "United Kingdom", 40],
      ["15", "United States", 10],
      ["16", "China", 40],
      ["17", "India", 1],
      ["18", "United Kingdom", 40],
      ["19", "United States", 10],
      ["22", "China", 40],
    ],
  };

  chartConfig = {
    max: 100,
    min: 0,
  };

  onReady(echart) {
    console.log(echart);
  }

  onchange(data) {
    console.log(data);
  }
}
```

## d-heat-chart

### d-heat-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|data|[`CommonDataSet`](#CommonDataSet)|--|Required, heat map data|[Basic Heat Map](demo#basic-chart)|
|type|`'basic'`|'basic'|Optional, heat map template style type|[Basic Heat Map](demo#basic-chart)|
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional, heat map configuration parameters|[Basic Heat Map](demo#basic-chart)|
|customOption|`echart option`|--|Optional, native echart option configuration; custom configuration can override the component configuration||
|width|`string`|'100%'|Optional, chart width|[Basic Heat Map](demo#basic-chart)|
|height|`string`|'400px'|Optional, chart height|[Basic Heat Map](demo#basic-chart)|
|autoResize|`boolean`|true|Optional, whether to adapt the size automatically when the window changes||
|renderType|`'canvas' \|'svg'`|canvas|Optional, chart rendering mode. Defaults to canvas. If blurriness is caused by scaling, svg rendering can be used to avoid it||
|sharedUrl|`string`|''|Optional, custom share URL when sharing the image. Defaults to the current URL||
|autoShowNodata|`boolean`|true|Optional, whether to automatically show the no-data image. Defaults to true. For small charts it should be actively turned off to prevent the no-data image from being cut off||
|colorList|`string[]`|--|Optional, pass in a color palette to replace the default palette; Hex strings are required, such as ['#f50']|[How to Use](../charts/zh-cn/chart-color-list)|
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Optional, pass in a callback function that returns a responsive configuration; the returned items are object-merged with the original configuration|[How to Use](../charts/zh-cn/chart-responsive)|
|isDarkTheme|`boolean`|false|Optional, specifies the current chart theme as a dark theme, independent of the global theme||

## d-heat-chart Events

|Parameter|Type|Default|Description|
|---|---|---|---|
|chartReady|`EventEmitter<any>`|--|Returns the echart instance after the chart has loaded|

## Interfaces & Type Definitions

### chartConfig

```ts
  chartConfig: {
    yName?: string;
    xName?: string;
    min?: number;
    max?: number;
    minColor?: string;
    maxColor?: string;
  }
```

### CommonDataSet

```ts
  /**
   * Heat map data structure
   * @example:
   * data = {
   *   'axisData': [
   *     ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13', '14', '15','16', '17', '18', '19', '20', '21', '22'],
   *     ['United States', 'China', 'Germany', 'India', 'United Kingdom']
   *   ],
   *   // Axis data should use strings; numbers will be treated as axis indexes
   *   'TrafficDistribution': [
   *     ['1', 'Germany', 1], ['2', 'United States', 40], ['3', 'United States', 80], ['4', 'China', 80],
   *     ['2', 'Germany', 1], ['8', 'United States', 40], ['13', 'United States', 10], ['14', 'China', 20],
   *     ['2', 'India', 1], ['8', 'United Kingdom', 40], ['21', 'United States', 10], ['20', 'China', 40],
   *     ['13', 'India', 1], ['14', 'United Kingdom', 40], ['15', 'United States', 10], ['16', 'China', 40],
   *     ['17', 'India', 1], ['18', 'United Kingdom', 40], ['19', 'United States', 10], ['22', 'China', 40]
   *   ]
   * }
   */
  CategoryDataSet {
    /**
     * Required, X and Y axis data
     */
    axisData?: [Array<string>, Array<string>];

    /**
     * properName is the data series name, and the value array is the corresponding data
     */
    [properName: string]: Array<any[]>;
  }
```
