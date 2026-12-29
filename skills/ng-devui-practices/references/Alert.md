# How to Use

Import it in the module:

```ts
import { AlertModule } from '@avenueui/ng-devui/alert';
```

```html
<d-alert
  [type]="'info'"
  [autoplay]="true"
  [operationTemplate]="operationTemplate"
>
  <d-alert-carousel-item *ngFor="let item of data"
    >{{ item.content }}</d-alert-carousel-item
  >
</d-alert>

<ng-template #operationTemplate let-close="close">
  <span title="Don't prompt again" (click)="close()"
    >Don't prompt again</span
  >
</ng-template>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-alert-carousel",
  templateUrl: "./carousel.component.html",
})
export class CarouselComponent {
  data = [
    {
      id: 1,
      content: `info 1`,
    },
    {
      id: 2,
      content: "info 2",
    },
    {
      id: 3,
      content: "info 3",
    },
  ];
}
```

## d-alert

### d-alert Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|type|`'success' \| 'danger' \| 'warning' \| 'info' \| 'simple'`|'info'|Required. Specifies the style of the alert|[Basic Usage](demo#basic-usage)|
|cssClass|`string`|--|Optional. Custom class name|
|closeable|`boolean`|true|Optional. Shows the close button by default|[Tips to Close](demo#tips-to-close)|
|dismissTime|`number`|--|Optional. The delay before the alert is automatically closed, in `ms`|
|showIcon|`boolean`|true|Optional. Whether to use the default type icon|[Without Icon](demo#without-icon)|
|autoplay|`boolean`|false|Optional. Whether to auto-play the carousel|[Autoplay](demo#carousel)|
|autoplaySpeed|`number`|3000|Optional. Used together with `autoplay`. The autoplay speed in ms|[Autoplay](demo#carousel)|
|transitionSpeed|`number`|500|Optional. The speed of the content transition animation, in `ms`|[Autoplay](demo#carousel)|
|operationTemplate|`TemplateRef<any>`|--|Optional. Custom template for the content of the operation area|[Autoplay](demo#carousel)|

### d-alert Events

|Parameter|Type|Description|
|---|---|---|---|
|closeEvent|`EventEmitter<AlertComponent>`|Optional. The callback triggered when the alert is closed|[Closable Tips](demo#tips-to-close)|
