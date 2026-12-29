# How to Use

Import it in your module:

```ts
import { RateModule } from "@avenueui/ng-devui/rate";
```

```html
<d-rate [readonly]="true" [ngModel]="value" [count]="5"></d-rate>
<d-rate [(ngModel)]="value" [icon]="'icon-star-o'"></d-rate>
```

```typescript
import { Component } from "@angular/core";
@Component({
  selector: "d-rate-demo-onlyread",
  templateUrl: "./onlyread.component.html",
})
export class RateDemoOnlyReadComponent {
  value = 3.5;
}
```

## Rate

## d-rate Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|readonly|`boolean`|false|Optional, sets whether it is in read-only mode; read-only mode cannot be interacted with|[Read-Only Mode](demo#read-only-mode)|
|count|`number`|5|Optional, sets the total number of levels|[Read-Only Mode](demo#read-only-mode)|
|~~type~~|`'success'\|'warning'\|'error'`|--|Optional, sets the type of the current rating; different types correspond to different colors (`deprecated, please use color`)|[Setting Color](demo#using-the-type-parameter)|
|color|`string`|--|Optional, star color|[Dynamic Mode - Custom](demo#dynamic-mode-Custom)|
|~~icon~~|`string`|--|Optional, the style of the rating icon; only supports all icons in the devUI icon library (`deprecated, please use character`)|[Dynamic Mode](demo#dynamic-mode)|
|character|`string\|TemplateRef`|--|Optional, the style of the rating icon; supports passing text or a template|[Dynamic Mode - Custom](demo#dynamic-mode-Custom)|
|allowHalf|`boolean`|false|Optional, in dynamic mode, whether half selection is allowed|[Half Selection Mode](demo#rate-half)|
|allowClear|`boolean`|false|Optional, whether clearing is allowed|[Clear Mode](demo#rate-clear)|
