# How to Use

Import it in your module:

```ts
import { RadioModule } from "@avenueui/ng-devui/radio";
```

```html
<d-radio
  *ngFor="let item of items"
  [beforeChange]="beforeChange"
  [name]="'condition-radio'"
  [value]="item"
  [(ngModel)]="chosenItem"
  (change)="valueChange($event)"
>
  <span>The Radio item is: {{ item }}</span>
</d-radio>
<d-radio-group
  [name]="'item-group'"
  [values]="items"
  [beforeChange]="beforeChange"
  [direction]="'row'"
  [(ngModel)]="currentSelectedItem"
  (change)="valueChange($event)"
>
</d-radio-group>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  items = ["Item1", "Item2", "Item3"];
  chosenItem = "Item1";

  beforeChange = (item: string): boolean => {
    return item !== "Item2";
  };

  valueChange(item: string): void {
    console.log(item);
  }
}
```

## d-radio

### d-radio Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|name|`string`|--|Required, radio option name|[Independent Radio Options](demo#basic-usage)|
|value|`string`|--|Required, radio option value|[Independent Radio Options](demo#basic-usage)|
|disabled|`boolean`|false|Optional, whether to disable this radio option|[Disabled](demo#disabled)|
|beforeChange|`Function \|Promise \|Observable`|--|Optional, callback function before the radio switches; returns a boolean, and returning false can prevent the radio from switching|[Callback Switch](demo#condition-change)|
|showGlowStyle|`boolean`|true|Optional, whether to show the hover glow effect|

### d-radio Events

|Event|Type|Description|
|---|---|---|---|
|ngModelChange|`EventEmitter<string>`|Form event, triggered when the radio option value changes; returns the selected value|[Independent Radio Options](demo#basic-usage)|

## d-radio-group

### d-radio-group Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|name|`string`|--|Required, radio option name (radio unique identifier)|[Vertical Arrangement](demo#vertical)|
|values|`array`|--|Required, radio data group|[Vertical Arrangement](demo#vertical)|
|disabled|`boolean`|false|Optional, whether to disable this option group|[radio-group Terminating the Switch Operation Based on Conditions](demo#condition-radio-group)|
|showGlowStyle|`boolean`|true|Optional, whether to show the hover glow effect|
|~~cssStyle~~|`'row' \|'column'`|'column'|Optional, sets horizontal or vertical arrangement (`deprecated, please use direction`)|[Horizontal Arrangement](demo#horizontal)|
|direction|`'row' \|'column'`|'column'|Optional, sets horizontal or vertical arrangement|[Horizontal Arrangement](demo#horizontal)|
|beforeChange|`Function \|Promise \|Observable`|--|Optional, callback function before radio-group switches; returns a boolean, and returning false can prevent radio-group from switching|[Callback Switch](demo#condition-radio-group)|

### d-radio-group Events

|Event|Type|Description|
|---|---|---|---|
|change|`EventEmitter<string \|object>`|Triggered when the radio option value changes; returns the selected value|[Vertical Arrangement](demo#vertical)|
