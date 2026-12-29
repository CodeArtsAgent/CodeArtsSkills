# How to Use

Import it in the module:

```ts
import { DatepickerProModule } from "@avenueui/ng-devui/datepicker-pro";
```

```html
<d-datepicker-pro
  [(ngModel)]="value"
  [minDate]="minDate"
  [maxDate]="maxDate"
  [allowClear]="false"
  [calenderRange]="[2000, 2030]"
></d-datepicker-pro>
<d-range-datepicker-pro
  [(ngModel)]="rangeValue"
  (ngModelChange)="onChange($event)"
></d-range-datepicker-pro>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-datepicker-pro-basic",
  templateUrl: "./basic-datepicker-pro.component.html",
})
export class BasicDatepickerProComponent {
  value = new Date();
  rangeValue = [new Date("2020/03/01"), new Date("2020/04/20")];
  minDate = new Date('2023/4/19 20:30:30');
  maxDate = new Date().setHours(21);

  onChange(dateList) {
    console.log(dateList);
  }
}
```

## d-datepicker-pro

### d-datepicker-pro Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|cssClass|`string`|--|Optional. Custom class||
|format|[ng custom date format](https://angular.cn/api/common/DatePipe#custom-format-options)|'y-MM-dd' \|'y-MM-dd HH:mm:ss'|Optional. Pass in the format. Different default values are used depending on whether showTime is set|[Basic Usage](demo#basic-usage)|
|showTime|`boolean`|false|Optional. Whether to display hours, minutes, and seconds|[Show Time](demo#show-time)|
|disabled|`boolean`|false|Optional. Whether the picker is disabled|[Basic Usage](demo#basic-usage)|
|autoOpen|`boolean`|false|Optional. Whether to expand directly on initialization|[Show Time](demo#show-time)|
|closeTime|`'selected' \|'none' \|'confirm'`|'selected'|Optional. Effective in non-time mode. Configures when the dropdown closes automatically: selected means close after selection is complete, confirm means close when the OK button is clicked||
|closeScope|`'all' \|'blank' \|'none'`|'all'|Optional. The click area for closing. blank means close only when clicking blank space outside the menu, all means close when clicking both inside and outside the menu, none means never close inside or outside the menu and only the dropdown button can close it||
|calenderRange|`number[]`|[1970, 2099]|Optional. Pass in the year range of the calendar|[Basic Usage](demo#basic-usage)|
|minDate|`Date`|new Date(calenderRange[0])|Optional. Limits the minimum selectable date|[Basic Usage](demo#basic-usage)|
|maxDate|`Date`|new Date(calenderRange[1])|Optional. Limits the maximum selectable date|[Basic Usage](demo#basic-usage)|
|showAnimation|`boolean`|true|Optional. Whether to enable animation||✔|
|width|`string`|--|Sets the width of the picker||
|allowClear|`boolean`|true|Whether to allow the user to clear the date, i.e. display the clear button||
|placeholder|`string`|--|The placeholder of the input box||
|mode|`'year' \|'month' \|'date'`|'date'|Panel mode|[Year-Month Picker](demo#monthYear)|
|markedDateList|`Date[]`|[]|The list of marked dates; can be used with the MarkDateInfoTemplate template to display hint information|[Marked Information](demo#date-marked)|
|markedRangeDateList|`Date[][]`|[]|The list of marked date ranges|[Marked Information](demo#date-marked)|
|showGlowStyle|`boolean`|true|Optional. Whether to display the floating glow effect||✔|
|appendToBody|`boolean`|true|Optional. Attaches the dropdown to body||
|appendToBodyScrollStrategy|`AppendToBodyScrollStrategyType`|'reposition'|Optional. The policy for handling the popup during scrolling. See [AppendToBodyScrollStrategyType Description](#appendtobodyscrollstrategytype)||✔|

### d-datepicker-pro Events

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|dropdownToggle|`EventEmitter<boolean>`|--|Triggered when the dropdown panel opens or closes; returns open (true) or closed (false)||
|confirmEvent|`EventEmitter<Date>`|--|Triggered after the OK button is clicked; returns the current Date value||

## d-range-datepicker-pro

### d-range-datepicker-pro Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|cssClass|`string`|--|Optional. Custom class||
|format|[ng custom date format](https://angular.cn/api/common/DatePipe#custom-format-options)|'y-MM-dd' \|'y-MM-dd HH:mm:ss'|Optional. Pass in the format. Different default values are used depending on whether showTime is set|[Basic Usage](demo#basic-usage)|
|showTime|`boolean`|false|Optional. Whether to display hours, minutes, and seconds|[Range Picker](demo#range-picker)|
|disabled|`boolean`|false|Optional. Whether the picker is disabled|[Basic Usage](demo#basic-usage)|
|autoOpen|`boolean`|false|Optional. Whether to expand directly on initialization|[Show Time](demo#show-time)|
|closeTime|`'selected' \|'none' \|'confirm'`|'selected'|Optional. Effective in non-time mode. Configures when the dropdown closes automatically: selected means close after selection is complete, confirm means close when the OK button is clicked|-|
|closeScope|`'all' \|'blank' \|'none'`|'all'|Optional. The click area for closing. blank means close only when clicking blank space outside the menu, all means close when clicking both inside and outside the menu, none means never close inside or outside the menu and only the dropdown button can close it|-|
|calenderRange|`number[]`|[1970, 2099]|Optional. Pass in the year range of the calendar|[Basic Usage](demo#basic-usage)|
|minDate|`Date`|new Date(calenderRange[0])|Optional. Limits the minimum selectable date|[Basic Usage](demo#basic-usage)|
|maxDate|`Date`|new Date(calenderRange[1])|Optional. Limits the maximum selectable date|[Basic Usage](demo#basic-usage)|
|splitter|`string`|--|Optional. Sets the connector between the range dates||
|showAnimation|`boolean`|true|Optional. Whether to enable animation||✔|
|width|`string`|--|Optional. Sets the width of the range picker||
|placeholder|`string[]`|--|Optional. The placeholder array of the input box; the start and end placeholders must be passed in||
|mode|`'year' \|'month' \|'date' \|'week'`|'date'|Optional. Panel mode|[Range Picker](demo#range-picker)|
|startIndexOfWeek|`number`|0|Optional. When selecting by week, the start day of each week. 0 means Sunday and 6 means Saturday, the same as Date.getDay()|[Range Picker](demo#range-picker)|
|markedDateList|`Date[]`|[]|Optional. The list of marked dates; can be used with the MarkDateInfoTemplate template to display hint information|[Marked Information](demo#date-marked)|
|markedRangeDateList|`Date[][]`|[]|Optional. The list of marked date ranges|[Marked Information](demo#date-marked)|
|appendToBody|`boolean`|true|Optional. Attaches the dropdown to body||
|appendToBodyScrollStrategy|`AppendToBodyScrollStrategyType`|'reposition'|Optional. The policy for handling the popup during scrolling. See [AppendToBodyScrollStrategyType Description](#appendtobodyscrollstrategytype)||✔|

### d-range-datepicker-pro Events

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|dropdownToggle|`EventEmitter<boolean>`|--|Triggered when the dropdown panel opens or closes; returns open (true) or closed (false)||
|confirmEvent|`EventEmitter<Date[]>`|--|Triggered after the OK button is clicked; returns the current Date range value||

## d-datepicker-static-panel

### d-datepicker-static-panel Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|isRangeType|`boolean`|false|Optional. Whether to display range mode||
|mode|`'year' \|'month' \|'date' \|'week'`|'date'|Optional. Display type||
|showTime|`boolean`|false|Optional. Whether time can be configured in date mode||
|startIndexOfWeek|`number`|0|Optional. When selecting by week, the start day of each week. 0 means Sunday and 6 means Saturday, the same as Date.getDay()||
|activeRangeType|`'start' \|'end'`|'start'|Optional. Activates the start or end date in range mode||
|showRangeHeader|`boolean`|true|Optional. In range mode, whether to display the header to show the input for switching the range||
|splitter|`string`|--|Optional. The date separator in range mode||
|markedDateList|`Date[]`|[]|Optional. The list of marked dates; can be used with the MarkDateInfoTemplate template to display hint information|[Marked Information](demo#date-marked)|
|markedRangeDateList|`Date[][]`|[]|Optional. The list of marked date ranges|[Marked Information](demo#date-marked)|
|minDate|`Date`|--|Optional. Limits the minimum selectable date|[Basic Usage](demo#basic-usage)|
|maxDate|`Date`|--|Optional. Limits the maximum selectable date|[Basic Usage](demo#basic-usage)|

### d-datepicker-static-panel Events

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|confirmEvent|`EventEmitter<Date[]>`|--|Triggered after the OK button is clicked; returns the current Date range value||
|cancelEvent|`EventEmitter<void>`|--|Triggered after the Cancel button is clicked||

## ngModel

In single-date mode, ngModel is bound to `Date`.

In range mode, ngModel is bound to `Date[]`.

ngModelChange can be used to listen for changes.

## Custom Templates

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|customTemplate|`TemplateRef<any>`|--|Optional. Custom template for the right side area|[Pass In Template](demo#template)|
|footerTemplate|`TemplateRef<any>`|--|Optional. Custom footer template|[Pass In Template](demo#template)|
|hostTemplate|`TemplateRef<any>`|--|Optional. Custom template for the datepicker host|[Pass In Template](demo#host-template)|
|markDateInfoTemplate|`TemplateRef<any>`|--|Optional. The hint information template for marked dates; the information is displayed as a popover|[Marked Information](demo#date-marked)|

## Interface & Type Definitions

### AppendToBodyScrollStrategyType

```typescript
export type AppendToBodyScrollStrategyType = "close" | "noop" | "reposition";
```

Please refer to [CDK Component Description](https://material.angular.io/cdk/overlay/api#ScrollStrategyOptions)
