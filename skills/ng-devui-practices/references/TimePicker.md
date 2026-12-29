# How to Use

Import in your module:

```ts
import { TimePickerModule } from "@avenueui/ng-devui/time-picker";
```

```html
<input
  #timePicker="timePicker"
  placeholder="y-MM-dd"
  autocomplete="off"
  dTimePicker
  [timePickerWidth]="250"
  [(ngModel)]="selectedTime"
  (ngModelChange)="modelChange($event)"
  (click)="timePicker.toggle()"
  (selectedTimeChange)="timeChange($event)"
/>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic-demo",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  selectedTime;

  timeChange($event) {
    console.log("change", $event);
  }

  modelChange($event) {
    console.log("model", $event);
  }
}
```

## TimePicker

### TimePicker Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|disabled|`boolean`|false|Optional. Disable selection|[Basic Usage](demo#basic-usage)|
|timePickerWidth|`number`|--|Optional. Width of the dropdown box|[Basic Usage](demo#basic-usage)|
|autoOpen|`boolean`|false|Optional. Whether to expand directly on initialization|[Basic Usage](demo#basic-usage)|
|format|`string`|'hh:mm:ss'|Optional. Pass in a format to control the time format|[Format](demo#format)|
|minTime|`string`|'00:00:00'|Optional. Restricts the minimum selectable time|[Format](demo#format)|
|maxTime|`string`|'23:59:59'|Optional. Restricts the maximum selectable time|[Format](demo#format)|
|customViewTemplate|`TemplateRef`|--|Optional. Customize quick time settings or the content of the custom operation area|[Pass in Template](demo#custom)|
|appendToBodyDirections|`Array<AppendToBodyDirection \|ConnectedPosition>`|`['rightDown', 'leftDown', 'rightUp', 'leftUp']`|For the direction array, the earlier position in the array takes priority|--|
|showAnimation|`boolean`|true|Optional. Whether to enable animation||✔|

## TimePicker Events

|Event|Type|Description|
|---|---|---|---|
|selectedTimeChange|`EventEmitter<string>`|Optional. Emits the data of the newly activated child item when confirmed|[Basic Usage](demo#basic-usage)|

## Callable Component Internal Methods

See [Pass in Template](demo#custom) for details

```TypeScript
// The timeObj parameter is required. Selecting the corresponding time triggers selectedTimeChange
chooseTime(timeObj)
// It must contain time: a time string. If type is not passed, time must be a complete time and the corresponding time is selected directly; if type is passed, time must be a single time and the corresponding event is selected
// type is optional: a string that can only be one of 'hh', 'mm', 'ss', case-insensitive, used together with time above
TimeObj {
  time: string;
  type?: string;
}
// The timeObj parameter is required. Selecting the corresponding time triggers confirmTimeChange
confirmTime(timeObj)
// Clears the selected time
clearAll()
// Hides the picker. Calling chooseTime does not trigger closing, so you need to close it manually; calling confirmTime closes it directly
hide()
```
