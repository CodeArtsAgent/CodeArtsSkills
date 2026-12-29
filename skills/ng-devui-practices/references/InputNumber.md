# How to Use

Import it in your module:

```ts
import { InputNumberModule } from "@avenueui/ng-devui";
```

```html
<d-input-number
  [(ngModel)]="value"
  [autoFocus]="true"
></d-input-number>
<d-input-number
  size="sm"
  [(ngModel)]="value"
></d-input-number>
<d-input-number
  [min]="min"
  [max]="max"
  [step]="step"
  [(ngModel)]="value"
  (whileValueChanging)="showValue($event, 'typing')"
  (ngModelChange)="showValue($event, 'model')"
  (afterValueChanged)="showValue($event, 'typed')"
>
</d-input-number>
<d-input-number
  size="lg"
  [min]="min"
  [max]="max"
  [step]="step"
  [(ngModel)]="value"
></d-input-number>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-input-number-basic",
  templateUrl: "./input-number-basic.component.html",
})
export class InputNumberBasicComponent {
  min = 15;
  max = 1000;
  step = 1;
  value = 2;

  showValue($event, text = null) {
    console.log(text ? text + " " + $event : $event);
  }
}
```

## d-input-number

### d-input-number Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|max|`number`|Number.MAX_SAFE_INTEGER|Optional, maximum value|[Basic Usage](demo#number-basic)|
|min|`number`|Number.MIN_SAFE_INTEGER|Optional, minimum value|[Basic Usage](demo#number-basic)|
|step|`number`|1|Optional, step value|[Basic Usage](demo#number-basic)|
|disabled|`boolean`|false|Optional, toggles the disabled input state|[Disabled Input State](demo#number-disabled)|
|size|`'' \|'sm' \|'lg'`|''|Optional, component size|[Basic Usage](demo#number-basic)|
|ngModel|`number`|--|Optional, component value|[Basic Usage](demo#number-basic)|
|decimalLimit|`number`|--|Optional, limits the number of digits after the decimal point|[Limiting Decimals](demo#decimal-limit-auto-focus)|
|autoFocus|`boolean`|false|Optional, automatically gets focus|[Basic Usage](demo#number-basic)|
|allowEmpty|`boolean`|false|Optional, whether to allow an empty value|[Allowing Empty Values](demo#number-empty)|
|placeholder|`string`|--|Optional, the placeholder to display|[placeholder and maxLength](demo#number-placeholder-maxlength)|
|maxLength|`number`|0|Optional, limits the maximum input length; 0 means no limit|[placeholder and maxLength](demo#number-placeholder-maxlength)|
|reg|`RegExp \|string`|--|Optional, a regular expression or regular expression string used to restrict input|[Regular Expression Restriction](demo#number-reg)|
|showGlowStyle|`boolean`|true|Optional, whether to show the hover glow effect|

## d-input-number Events

|Event|Type|Description|
|---|---|---|---|
|whileValueChanging|`EventEmitter<number>`|Event emitted when the user types with the keyboard|[Basic Usage](demo#number-basic)|
|afterValueChanged|`EventEmitter<number>`|Event emitted when the component value changes; use ngModelChange to listen for value changes|[Basic Usage](demo#number-basic)|
