# How to Use

Import in your module:

```ts
import { TrendModule } from "@avenueui/ng-devui/trend";
```

```html
<d-trend [trendValue]="'11%'" [trendSize]="'md'" [trendType]="'down'"
  >123</d-trend
>
<d-trend [trendValue]="'0%'" [trendSize]="'lg'" [trendType]="'equal'"
  >456</d-trend
>
<d-trend [trendValue]="'13%'" [showTrend]="false">789</d-trend>
<d-trend [trendValue]="'15%'" [trendPosition]="'bottom'">999</d-trend>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-demo-trend-basic",
  templateUrl: "./trend-basic.component.html",
})
export class TrendBasicComponent {}
```

## d-trend

### d-trend Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|trendSize|`'sm' \|'md' \|'lg'`|'sm'|Optional. Size of the trend number|[Basic Usage](demo#trend-basic)|
|showTrend|`boolean`|true|Optional. Whether to display the trend|[Control Trend Display](demo#show-trend-usage)|
|trendType|`'up' \|'down' \|'equal'`|'up'|Optional. Trend type. Defaults to upward trend|[Basic Usage](demo#trend-basic)|
|trendValue|`string`|--|Required. Trend value|[Basic Usage](demo#trend-basic)|
|trendPosition|`'right-top' \|'right-bottom' \|'bottom'`|'right-bottom'|Optional. Position of the trend relative to the number. Three positions are supported; defaults to bottom right|[Trend Display Position](demo#trend-position-usage)|
|numberStyle|`any`|-|Optional. Pass-through style for the number|[Custom Trend Number Style](demo#custom-trend-style-usage)|
|trendIconTemplate|`TemplateRef<any>`|--|Optional. Supports passing a custom trend icon template|[Custom Trend Icon](demo#trend-icon-template)|
