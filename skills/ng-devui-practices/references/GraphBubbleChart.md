<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import it in your module:

```ts
import { GraphBubbleChartModule } from "@avenueui/devui-charts";
```

```html
<d-graph-bubble-chart
  #chart
  [data]="data"
  [chartConfig]="chartConfig"
></d-graph-bubble-chart>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic-graph-bubble-chart",
  templateUrl: "./basic-graph-bubble-chart.component.html",
})
export class BasicGraphBubbleChartComponent {
  data = {
    axisData: ["Combat Power"],
    Han Fei: [100],
    Wang Fei: [200],
    Li Fei: [240],
    Li Shishi: [300],
    Luo Cheng: [400],
    Zhao Jie: [500],
    Wang Xiaoqian: [600],
    Li Ming: [700],
    Li Jie: [800],
    Han Fei 2: [1000],
  };

  chartConfig = {
    min: 100,
    max: 1000,
    maxSize: 200,
    minSize: 50,
    fixMaxPosition: [600, 200],
    detailInfo: {
      Han Fei: {
        imgSrc: "assets/charts/default.png",
        userName: "Example User",
        problemCaseCount: "28",
        createdCaseCount: "42",
        mainProblemCaseType: "Expected result writing",
      },
    },
  };
}
```

## d-graph-bubble-chart

### d-graph-bubble-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|data|[`CommonDataSet`](#CommonDataSet)|--|Required, bubble data||
|type|`'basic'`|'basic'|Optional, graph bubble chart type||
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional, graph bubble chart configuration parameters||
|customOption|`echart option`|--|Optional, native echart option configuration; custom configuration can override the component configuration||
|width|`string`|'100%'|Optional, chart width||
|height|`string`|'400px'|Optional, chart height||
|autoResize|`boolean`|true|Optional, whether to adapt the size automatically when the window changes||
|autoShowNodata|`boolean`|true|Optional, whether to automatically show the no-data image. Defaults to true. For small charts it should be actively turned off to prevent the no-data image from being cut off||
|colorList|`string[]`|--|Optional, pass in a color palette to replace the default palette; Hex strings are required, such as ['#f50']||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Optional, pass in a callback function that returns a responsive configuration; the returned items are object-merged with the original configuration|[How to Use](../charts/zh-cn/chart-responsive)|
|isDarkTheme|`boolean`|false|Optional, specifies the current chart theme as a dark theme, independent of the global theme||

## Interfaces & Type Definitions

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
   * It is recommended to use single data for relation data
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
