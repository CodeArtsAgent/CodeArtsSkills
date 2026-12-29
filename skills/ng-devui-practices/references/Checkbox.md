# How to Use

Import it in the module:

```ts
import { CheckBoxModule } from "@avenueui/ng-devui/checkbox";
```

```html
<d-checkbox
  [label]="'Checked'"
  [isShowTitle]="false"
  (change)="onCheckboxChange($event)"
  [ngModel]="true"
>
</d-checkbox>
<d-checkbox
  [label]="'Custom title'"
  [isShowTitle]="true"
  [title]="'my title'"
  (change)="onCheckboxChange($event)"
  [ngModel]="false"
>
</d-checkbox>
<d-checkbox-group
  [(ngModel)]="values"
  [name]="'City'"
  [options]="options"
  [filterKey]="'name'"
  [labelTemplate]="labelTpl"
  [isShowTitle]="true"
  (change)="onCheckbox1Change($event)"
>
  <ng-template
    #labelTpl
    let-disabled="disabled"
    let-label="label"
    let-data="data"
  >
    <span>{{ data.id }}. {{ label }}</span>
  </ng-template>
</d-checkbox-group>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  options = [
    { name: "data1", disabled: "true", value: 1, id: 1 },
    { name: "data2", value: 2, id: 2 },
    { name: "data3", value: 3, id: 3 },
  ];
  values = [{ name: "data2", value: 2, id: 2 }];

  onCheckboxChange(value) {
    console.log("checkbox1 checked:", value);
  }
}
```

## d-checkbox

### d-checkbox Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|name|`string`|--|Optional. The form field name, the native name attribute of input|[Basic Usage](demo#checkbox-basic)|
|label|`string`|--|Optional. The displayed label|[Basic Usage](demo#checkbox-basic)|
|isShowTitle|`boolean`|true|Optional. Whether to display the title tooltip; by default, displays the value of the `label` parameter|[Basic Usage](demo#checkbox-basic)|
|title|`string`|--|Optional. Displays custom title tooltip content|[Basic Usage](demo#checkbox-basic)|
|disabled|`boolean`|false|Optional. Whether to disable|[Basic Usage](demo#checkbox-basic)|
|labelTemplate|`TemplateRef`|--|Optional. Custom template for the label|[Basic Usage](demo#checkbox-basic)|
|halfchecked|`boolean`|false|Optional. Half-checked state|[Basic Usage](demo#checkbox-basic)|
|color|`string`|--|Optional. Checkbox color|[Basic Usage](demo#checkbox-basic)|
|showAnimation|`boolean`|true|Optional. Controls whether to display animation|[Basic Usage](demo#checkbox-basic)|✔|
|beforeChange|`Function\|Promise\|Observable`|--|Optional. The callback before the checkbox toggles. Returns a boolean; returning false prevents the checkbox from toggling|[Conditional Toggle](demo#condition-change)|
|cssClass|`string`|--|Optional. The className of the checkbox|
|showGlowStyle|`boolean`|true|Optional. Whether to display the floating glow effect|

### d-checkbox Events

|Event|Type|Description|
|---|---|---|
|change|`EventEmitter<boolean>`|The event emitted when the value of the checkbox changes; the value is the current state|[Basic Usage](demo#checkbox-basic)|

## d-checkbox-group

### d-checkbox-group Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|name|`string`|--|Optional. The form field name, the native name attribute of input|[Using CheckBoxGroup](demo#tabs-group)|
|direction|`'row'\|'column'`|'column'|Optional. Display direction|[Using CheckBoxGroup](demo#tabs-group)|
|itemWidth|`number`|--|Optional. The width of each checkbox item (`px`)|[Using CheckBoxGroup](demo#tabs-group)|
|isShowTitle|`boolean`|true|Optional. Whether to display the title tooltip|[Using CheckBoxGroup](demo#tabs-group)|
|options|`Array<any>`|[]|Optional. The checkbox options array|[Using CheckBoxGroup](demo#tabs-group)|
|filterKey|`string`|--|Optional. When options is an array of objects, the key identifying the unique id of an option|[Using CheckBoxGroup](demo#tabs-group)|
|labelTemplate|`TemplateRef`|--|Optional. Custom template for the label|[Using CheckBoxGroup](demo#tabs-group)|
|color|`string`|--|Optional. Checkbox color|[Using CheckBoxGroup](demo#tabs-group)|
|showAnimation|`boolean`|true|Optional. Controls whether to display animation|[Using CheckBoxGroup](demo#tabs-group)|✔|
|beforeChange|`Function\|Promise\|Observable`|--|Optional. The callback before the checkbox toggles. Returns a boolean; returning false prevents the checkbox-group from toggling|[Conditional Toggle](demo#condition-change)|
|disabled|`boolean`|false|Optional. Whether to disable the entire button group|[Using CheckBoxGroup](demo#tabs-group)|
|showGlowStyle|`boolean`|true|Optional. Whether to display the floating glow effect|

### d-checkbox-group Events

|Event|Type|Description|
|---|---|---|
|change|`EventEmitter<boolean>`|The checkbox value change event|[Using CheckBoxGroup](demo#tabs-group)|
