# How to Use

Import in your module:

```ts
import { SliderModule } from "@avenueui/ng-devui/slider";
```

```html
<d-slider
  [min]="minValue"
  [max]="maxValue"
  [scaleMark]="true"
  [scaleTemplate]="scaleTemplate"
  [(ngModel)]="inputValue"
  (ngModelChange)="showVal($event)"
  (afterChange)="afterChange($event)"
></d-slider>
<ng-template #scaleTemplate let-value="value">
  {{ value % 2 === 0 ? value + 'M' : '' }}
</ng-template>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-slider-basic",
  templateUrl: "./slider-basic.component.html",
})
export class SliderBasicComponent {
  minValue = 0;
  maxValue = 20;
  inputValue = 15;

  showVal($event: any) {
    console.log($event);
  }

  afterChange($event: number) {
    console.log("stop value: " + $event);
  }
}
```

## d-slider

### d-slider Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|min|`number`|0|Optional. Minimum value of the slider|[Basic Usage](demo#basic-usage)|
|max|`number`|100|Optional. Maximum value of the slider|[Basic Usage](demo#basic-usage)|
|step|`number`|1|Optional. Step of the slider. The value must be greater than or equal to 0 and must be divisible by (max-min)|[Basic Usage](demo#basic-usage)|
|disabled|`boolean`|false|Optional. When true, user input is disabled|[Disabled State](demo#slider-disabled)|
|scaleMark|`boolean`|false|Optional. Whether to display scale marks|[Basic Usage](demo#basic-usage)|
|scaleTemplate|`TemplateRef<any>`|--|Optional. Custom text display for scale marks. The template parameter value:number is the current scale value|[Basic Usage](demo#basic-usage)|
|tipsRenderer|`function \|null`|(value) => String(value)|Optional. Function that renders the Popover content. When null is passed, the Popover is not displayed|[Custom Popover Content](demo#slider-custom)|

### d-slider Events

|Event|Type|Description|
|---|---|---|---|
|afterChange|`EventEmitter<number>`|Event fired at the end of sliding, triggered at the same time as `onmouseup`; returns the current value.|[Basic Usage](demo#basic-usage)|
