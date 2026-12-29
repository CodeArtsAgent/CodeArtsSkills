# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import it in your module:

```ts
import { MapChartModule } from "@avenueui/devui-charts/map-chart";
```

```html
<d-map-chart
  [type]="'world'"
  [data]="data"
  [chartConfig]="chartConfig"
  (chartReady)="onReady($event)"
  [height]="'400px'"
></d-map-chart>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-demo-echarts-world-chart",
  templateUrl: "./world-chart.component.html",
})
export class WorldMapChartComponent {
  data = {
    axisData: ["Added Ratio"],
    Argentina: [0],
    France: [4],
    Venezuela: [0.22],
    Togo: [0],
    Vietnam: [0],
    Nigeria: [40.8],
    "South Sudan": [0.07],
    Mexico: [1.77],
    "Dominican Republic": [0],
    "Papua New Guinea": [3.88],
    Algeria: [1.09],
    Mozambique: [23.23],
    Serbia: [0],
    Egypt: [8.82],
    Bolivia: [0.09],
    Azerbaijan: [0.4],
    Mali: [13.74],
    Malawi: [42.05],
    Moldova: [0.04],
    Botswana: [0.05],
    "Bosnia and Herzegovina": [0.03],
    Italy: [0.02],
    Senegal: [0.02],
    "Costa Rica": [0.31],
    Afghanistan: [0.01],
    Greece: [0.29],
    Gambia: [0.72],
    Tonga: [0],
    Chad: [35.1],
    Peru: [0.18],
    Colombia: [0.38],
    Nicaragua: [0],
    Ecuador: [0.09],
    Angola: [491.01],
    Australia: [32.18],
    Eswatini: [0.09],
    "Central African Republic": [0],
    "United Kingdom": [0.05],
    Uganda: [0.06],
    "El Salvador": [0],
    Guinea: [0.38],
    Zimbabwe: [2.44],
    Jamaica: [0],
    Kyrgyzstan: [0],
    "Cape Verde": [0.07],
    Brunei: [0.02],
    Cameroon: [0.15],
    Brazil: [0.12],
    "French Polynesia": [0.19],
    Belarus: [0.02],
    Uruguay: [0.41],
    Kenya: [1862.48],
    "DR Congo": [86.24],
    Philippines: [319.85],
    Malaysia: [178.82],
    "Burkina Faso": [8.87],
    "Sao Tome and Principe": [0.05],
    "South Africa": [1.87],
    Lesotho: [9.7],
    Turkey: [0.21],
    "Equatorial Guinea": [0.02],
    Yemen: [0.26],
    "Solomon Islands": [7.18],
    Hungary: [0],
    Myanmar: [329.6],
    "Hong Kong, China": [0.07],
    Eritrea: [-0.17],
    India: [0.1],
    Somalia: [5.6],
    Kuwait: [0.17],
    Pakistan: [370.01],
    Poland: [0.07],
    "United Arab Emirates": [16.94],
    Morocco: [18.55],
    Bangladesh: [702.97],
    Madagascar: [0.68],
    Zambia: [119.12],
    "Republic of the Congo": [0.03],
    Thailand: [0.34],
    Comoros: [5.01],
    Ethiopia: [259.96],
    Germany: [23.07],
    "Saudi Arabia": [0.71],
    Mauritius: [10.76],
    Romania: [0.05],
    Indonesia: [429.1],
    Oman: [-0.02],
    Lebanon: [0],
    "Sri Lanka": [0.09],
    China: [5163.24],
    "Cote d'Ivoire": [0.21],
    Libya: [0.08],
    Tajikistan: [0],
    "Source is empty": [2.11],
    Ghana: [49.59],
    Iraq: [9.02],
    Tanzania: [125.91],
    Spain: [0],
    Bahrain: [0],
    Nepal: [0],
    Ireland: [-0.06],
    Bhutan: [0.08],
    Namibia: [0.13],
    Uzbekistan: [0],
    Denmark: [0.19],
    Russia: [0.34],
    Netherlands: [5.52],
    Mauritania: [0.31],
    Gabon: [28.3],
    Liberia: [0],
    Guatemala: [0.15],
    Cambodia: [0.11],
    "Guinea-Bissau": [0.02],
    Japan: [0],
  };

  chartConfig = {
    worldMapUseCN: true,
    showRank: true,
  };

  onReady(echart) {
    console.log(echart);
  }
}
```

## d-map-chart

### d-map-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|data|[`CommonDataSet`](#CommonDataSet)|--|Required, map data|[China Map with Province Data](demo#china-province)|
|type|`'china-province' \|'china-city' \|'world' \|'world-city'`|'china-province'|Optional, map template style type|[China Map with Province Data](demo#china-province)|
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional, map configuration parameters|[China Map with Province Data](demo#china-province)|
|customOption|`echart option`|--|Optional, native echart option configuration; custom configuration can override the component configuration|[China Map with City Data](demo#china-city-province)|
|width|`string`|'100%'|Optional, chart width|[China Map with Province Data](demo#china-province)|
|height|`string`|'400px'|Optional, chart height|[China Map with Province Data](demo#china-province)|
|autoResize|`boolean`|true|Optional, whether to adapt the size automatically when the window changes||
|sharedUrl|`string`|''|Optional, custom share URL when sharing the image. Defaults to the current URL||
|autoShowNodata|`boolean`|true|Optional, whether to automatically show the no-data image. Defaults to true. For small charts it should be actively turned off to prevent the no-data image from being cut off||
|colorList|`string[]`|--|Optional, pass in a color palette to replace the default palette; Hex strings are required, such as ['#f50']|[How to Use](../charts/zh-cn/chart-color-list)|
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Optional, pass in a callback function that returns a responsive configuration; the returned items are object-merged with the original configuration|[How to Use](../charts/zh-cn/chart-responsive)|
|isDarkTheme|`boolean`|false|Optional, specifies the current chart theme as a dark theme, independent of the global theme||

## d-map-chart Events

|Parameter|Type|Default|Description|
|---|---|---|---|
|chartReady|`EventEmitter<any>`|--|Returns the echart instance after the chart has loaded|

## Interfaces & Type Definitions

### chartConfig

```ts
chartConfig: {
  // Maximum value of the mapping; defaults to the maximum value in the data set
  max?: number;
  min?: number;
  // Color of the mapped extremes
  maxColor?: string;
  minColor?: string;
  borderColor?: string;
  areaColor?: string;
  emphasisAreaColor?: string;
  // Whether to show the ranking
  showRank?: boolean;
  // Number of ranked items
  rankNumber?: number;
  // Whether to show the data mapping
  showVirtualMap?: boolean;
  // Data mapping controller type; defaults to the piecewise type
  virtualMapType?: 'piece' | 'continuous';
  virtualMapHeight?: number;
  virtualMapWidth?: number;
  // Whether world map country names are passed in Chinese (English is recommended; Chinese has some issues when the virtualMap data is incomplete)
  worldMapUseCN?: boolean;
  canHoverTooltip?: boolean;
  // Distance from the map to the container boundary
  top?: number | string;
  left?: number | string;
  // Width of the ranking area
  rankWidth?: number;
  // Decimal precision of the data shown in the ranking and the data mapping endpoints
  precision?: number;
  // Custom city coordinate data; the component has built-in domestic prefecture-level city data, others need to be added manually
  cityLocationMap?: any;
  // Whether to show city labels
  showLabel?: boolean;
}
```

### CommonDataSet

```ts
/**
 * @example:
 *  data = {
 *   'axisData': ['Added Ratio'],
 *   'Beijing': [7.980422845863453],
 *   'Tianjin': [8.59545905284815],
 *   'Hebei': [0.6393027310508992],
 *   'Shanxi': [7.949529922714436],
 *   'Inner Mongolia': [2.4604736507750213],
 *   'Liaoning': [0.2065729359911872],
 *   'Jilin': [0.27264027535960134],
 *   'Heilongjiang': [5.75240083478799],
 *   'Shanghai': [6.949968507164208],
 *   'Jiangsu': [3.430300305944838],
 *   'Zhejiang': [9.942597265985398],
 *   'Anhui': [1.7310160632616522],
 *   'Fujian': [8.15979600978255],
 *   'Jiangxi': [4.160714848980993],
 *   'Shandong': [0.4300280725469019],
 *   'Henan': [5.645178486695343],
 *   'Hubei': [0.32540270976399555],
 *   'Hunan': [3.2323262581417977],
 *   'Guangdong': [6.970257650168179],
 *   'Guangxi': [8.700518898928099],
 *   'Hainan': [8.703181380531262],
 *   'Chongqing': [7.937890045638092],
 *   'Sichuan': [5.9684605020816495],
 *   'Guizhou': [9.389736222212552],
 *   'Yunnan': [3.1476238008693436],
 *   'Tibet': [2.6922236574914793],
 *   'Shaanxi': [4.95457698900049],
 *   'Gansu': [3.272910611500832],
 *   'Qinghai': [5.632072376052397],
 *   'Ningxia': [2.2414636357057938],
 *   'Xinjiang': [1.852621464695201],
 *   'Taiwan': [3.1899777410795216],
 *   'Hong Kong': [8.88567521116043],
 *   'Macau': [6.1819460083397875]
 * }
 */
CommonDataSet {
  /**
   * Required, axis data. For example, for a 2D coordinate system it is the x-axis data, for a pie chart it is the category data, and for a radar chart it is the radar dimension
   */
  axisData: Array<string>;
  /**
   * properName is the data series name, and the value array is the corresponding data
   */
  [properName: string]: Array<number>;
}
```
