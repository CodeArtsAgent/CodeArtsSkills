# How to Use

Import it in the module:

```ts
import { BackTopModule } from "@avenueui/ng-devui/back-top";
```

```html
<d-back-top
  [customTemplate]="customTemplate"
  [bottom]="'100px'"
  [draggable]="true"
  (backTopEvent)="backTop($event)"
>
  <ng-template #customTemplate>
    <span class="icon-chevron-up"></span>
  </ng-template>
</d-back-top>
```

## d-back-top

### d-back-top Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|customTemplate|`TemplateRef<any>`|--|Optional. Custom button style|[Customize](demo#back-top-customize)||
|bottom|`string`|'50px'|Optional. The distance of the button from the bottom of the page|[Customize](demo#back-top-customize)||
|right|`string`|'30px'|Optional. The distance of the button from the right of the page|[Customize](demo#back-top-customize)||
|visibleHeight|`number`|300|Optional. The back-to-top button is displayed after the scroll height reaches the value set by visibleHeight, in `px`|[Customize](demo#back-top-customize)||
|scrollTarget|`HTMLElement`|Window|Optional. The object that triggers scrolling|[Scroll Container](demo#back-top-scroll-container)||
|draggable|`boolean`|false|Optional. Whether dragging to change position is allowed; hold down the mouse button to start dragging|[Scroll Container](demo#back-top-scroll-container)||

### d-back-top Events

|Parameter|Type|Description|
|---|---|---|
|backTopEvent|`EventEmitter<boolean>`|Optional. The callback when the back-to-top button is clicked|[Basic Usage](demo#back-top-basic)|
|dragEvent|`EventEmitter<boolean>`|Optional. The callback when dragging starts or ends|[Customize](demo#back-top-customize)|
