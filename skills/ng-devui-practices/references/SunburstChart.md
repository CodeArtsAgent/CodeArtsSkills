# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import in your module:

```ts
import { SunburstChartModule } from "@avenueui/devui-charts/sunburst-chart";
```

```html
<d-sunburst-chart
  [colorList]="['#7693f5', '#FFEC6E', '#FECFBF']"
  height="700px"
  [data]="data"
  [chartConfig]="chartConfig"
></d-sunburst-chart>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic-sunburst-demo",
  templateUrl: "./basic-sunburst-demo.component.html",
})
export class BasicSunburstDemoComponent {
  data = [
    {
      name: "Grandpa",
      children: [
        {
          name: "Uncle Leo",
          value: 15,
          itemColor: "",
          children: [
            {
              name: "Cousin Jack",
              value: 2,
            },
            {
              name: "Cousin Mary",
              value: 5,
              children: [
                {
                  name: "Jackson",
                  value: 2,
                },
              ],
            },
            {
              name: "Cousin Ben",
              value: 4,
            },
          ],
        },
        {
          name: "Aunt Jane",
          children: [
            {
              name: "Cousin Kate",
              value: 4,
            },
          ],
        },
        {
          name: "Father",
          value: 10,
          children: [
            {
              name: "Me",
              value: 5,
              itemStyle: {
                color: "red",
              },
            },
            {
              name: "Brother Peter",
              value: 5,
            },
          ],
        },
      ],
    },
    {
      name: "Mike",
      children: [
        {
          name: "Uncle Dan",
          children: [
            {
              name: "Cousin Lucy",
              value: 3,
            },
            {
              name: "Cousin Luck",
              value: 4,
              children: [
                {
                  name: "Nephew",
                  value: 2,
                },
              ],
            },
          ],
        },
      ],
    },
    {
      name: "Nancy",
      children: [
        {
          name: "Uncle Nike",
          children: [
            {
              name: "Cousin Jenny",
              value: 3,
            },
          ],
        },
      ],
    },
  ];

  chartConfig = {
    labelDirect: "tangential",
  };
}
```

## d-sunburst-chart

### d-sunburst-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|data|[`Array<TreeChartData>`](#TreeChartData)|--|Required. Sunburst chart data||
|type|`'sunburst'`|'sunburst'|Optional. Sunburst chart type||
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional. Sunburst chart configuration parameters||
|customOption|`echart option`|--|Optional. Native echart option configuration. Custom configurations can override the component configuration||
|width|`string`|'100%'|Optional. Chart width||
|height|`string`|'400px'|Optional. Chart height||
|autoResize|`boolean`|true|Optional. Whether to adaptively change the size when the window changes||
|sharedUrl|`string`|''|Optional. Custom share URL when sharing images. Defaults to the current URL||
|autoShowNodata|`boolean`|true|Optional. Whether to automatically display the no-data image. Defaults to true. It should be actively disabled for small charts to avoid the no-data image not fitting||
|colorList|`string[]`|--|Optional. Pass a color palette to replace the default palette. Hex strings must be passed, e.g. ['#f50']|[Usage](../charts/zh-cn/chart-color-list)|
|renderType|`'canvas' \|'svg'`|canvas|Optional. Chart rendering mode. Defaults to canvas. When scaling causes blurring, svg rendering can be used to avoid it||
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Optional. Pass a callback function that returns the responsive configuration. The returned items are object-merged with the original configuration|[Usage](../charts/zh-cn/chart-responsive)|
|isDarkTheme|`boolean`|false|Optional. Specifies that the current chart theme is a dark theme, unaffected by the global theme||

## d-scatter-chart Events

|Parameter|Type|Default|Description|
|---|---|---|---|
|chartReady|`EventEmitter<any>`|--|Returns the echart instance after the chart is loaded|
|chartSelectedChange|`EventEmitter<{type: 'single' \|'series' \|'blur', param: echartsEvent}>`|--|Selection and deselection events emitted after the selection mode is set|

## Interfaces & Type Definitions

### chartConfig

```ts
chartConfig: {
  // Inner and outer radius of the sunburst chart
  radius?: Array<string | number>;
  // label direction, radial or tangential
  labelDirect?: 'radial' | 'tangential';
  // Whether to enable click-to-drill-down
  clickToDrillDeep?: boolean;
  showTooltip?: boolean;
};
```

### TreeChartData

```ts
interface TreeChartData {
  value: number;
  children?: Array<TreeChartData>;
  id?: string;
  name: string;
  color?: string;
}
```
