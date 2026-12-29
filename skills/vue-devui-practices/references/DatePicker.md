# DatePickerPro

A component for entering or selecting a date.

## Basic Usage

```vue
<template>
  <div>
    <d-date-picker-pro v-model="datePickerProValue2" />
  </div>
</template>

<script setup>
import { ref } from 'vue';

const datePickerProValue = ref('');
const datePickerProValue2 = ref('');
const datePickerProValue3 = ref('');
</script>
```

### Range Picker

```vue
<template>
  <div>basic range picker</div>
  <d-range-date-picker-pro v-model="rangeDatePickerProValue" :position="['bottom-end']" @change="onChange" />
  <div>time range picker</div>
  <d-range-date-picker-pro v-model="rangeDatePickerProValue1" :showTime="true" />
  <div>year range picker</div>
  <d-range-date-picker-pro v-model="rangeDatePickerProValue2" type="year" />
  <div>month range picker</div>
  <d-range-date-picker-pro v-model="rangeDatePickerProValue3" type="month" />
</template>

<script lang="ts">
import { defineComponent, ref } from 'vue';

export default defineComponent({
  setup() {
    const rangeDatePickerProValue = ref(['', '']);
    const rangeDatePickerProValue1 = ref(['', '']);
    const rangeDatePickerProValue2 = ref(['', '']);
    const rangeDatePickerProValue3 = ref(['', '']);
    const onChange = () => {
      // do something
    };

    return {
      rangeDatePickerProValue,
      rangeDatePickerProValue1,
      rangeDatePickerProValue2,
      rangeDatePickerProValue3,
      onChange,
    };
  },
});
</script>
```

### DatePickerPro Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|`Date`|''|Required, value bound to the selected item|
|format|[Format](#format)|'YYYY/MM/DD' \|'YYYY/MM/DD HH:mm:ss'|Optional, date format displayed in the input box; different defaults depending on showTime|
|value-format|[Format](#format)|--|Optional, date format bound to v-model|
|placeholder|`string`|'Please select a date'|Optional, placeholder of the input box|
|showTime|`boolean`|false|Optional, whether to show hours, minutes and seconds|
|size|`string`|'md'|Optional, size of the input box|
|allowClear|`boolean`|true|Optional, whether it can be cleared|
|disabled|`boolean`|false|Optional, whether to disable the picker|
|readonly|`boolean`|false|Optional, whether the input box is read-only|
|calendarRange|`[number,number]`|[1970, 2099]|Optional, sets the time range displayed on the calendar panel|
|limitDateRange|`[Date,Date]`|--|Optional, sets the selectable time range of the calendar panel|
|disabledDate|`(date: Date) => { isDisabled: boolean; tip: string }`|--|Optional, sets the disabled time of the calendar panel; disabledDate and limitDateRange are mutually exclusive|
|type|`string`|'date'|Optional, sets the date picker type (date/year/month)|
|position|[`Placement[]`](#placement)|`['bottom-start', 'bottom', 'top', 'top-start', 'bottom-end', 'top-end']`|Optional, specifies the relative position of the drop-down box and the input box|
|append-to-body|`boolean`|true|Optional, whether to render the popup layer in the body|
|display-type|`'popup' \|'panel'`|'popup'|Optional, display form of the component; the default is popup form, and the optional value panel is panel form|
|overlay-class|`string`|''|Optional, custom style of the popup layer|
|close-scope|`'all' \|'blank'`|'all'|Optional, closing area on click; `all` means closed by clicking inside or outside the menu, `blank` means closed by clicking the blank area outside the menu; only effective when `showTime=false`|

### DatePickerPro Events

|Event|Type|Description|
|:---|:---|:---|
|toggleChange|`(bool: boolean) => void`|Optional, picker open/close toggle event|
|confirmEvent|`(date: Date) => void`|Optional, triggered when the user confirms the selected value|
|panelChange|`() => { year: string; month?: string }`|Optional, triggered when the date panel changes|
|focus|`(e: MouseEvent) => void`|Optional, triggered when the input box gains focus|
|blur|`() => void`|Optional, triggered when the input box loses focus|

### DatePickerPro Methods

|Method|Type|Description|
|:---|:---|:---|
|toggle|`() => void`|Expand/collapse the date panel|

### DatePickerPro Slots

|Name|Description|
|:---|:---|
|rightArea|Customizes the content on the right side of the DatePickerPro calendar panel, e.g.: date shortcut options|
|footer|Customizes the content at the bottom of the DatePickerPro calendar panel|
|prefix|Customizes the icon on the left side of the input box|
|suffix|Customizes the icon on the right side of the input box|

### DatePickerPro Type Definitions

#### Format

```ts
type Format = string;
```

List of identifiers supported by the date format `format`.

|Identifier|Example|Description|
|:---|:---|:---|
|YY|22|Year, two digits|
|YYYY|2022|Year, four digits|
|M|1-12|Month, starting from 1|
|MM|01-12|Month, two digits|
|MMM|Jan-Dec|Month, English abbreviation|
|D|1-31|Day|
|DD|01-31|Day, two digits|
|H|0-23|24-hour|
|HH|00-23|24-hour, two digits|
|h|1-12|12-hour|
|hh|01-12|12-hour, two digits|
|m|0-59|Minute|
|mm|00-59|Minute, two digits|
|s|0-59|Second|
|ss|00-59|Second, two digits|

#### Placement

```ts
type Placement =
  | 'top'
  | 'right'
  | 'bottom'
  | 'left'
  | 'top-start'
  | 'top-end'
  | 'right-start'
  | 'right-end'
  | 'bottom-start'
  | 'bottom-end'
  | 'left-start'
  | 'left-end';
```

### RangeDatePickerPro Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|`[Date, Date]`|['','']|Required, value bound to the selected item|
|format|[Format](#format)|'YYYY/MM/DD' \|'YYYY/MM/DD HH:mm:ss'|Optional, date format of the bound value; different defaults depending on showTime|
|value-format|[Format](#format)||Optional, date format bound to v-model|
|placeholder|`Array`|['Please select a start date', 'Please select an end date']|Optional, placeholder of the input box|
|showTime|`boolean`|false|Optional, whether to show hours, minutes and seconds|
|separator|`string`|'-'|Optional, separator of the range picker|
|size|`string`|'md'|Optional, size of the input box|
|allowClear|`boolean`|true|Optional, whether it can be cleared|
|disabled|`boolean`|false|Optional, whether to disable the picker|
|readonly|`boolean`|false|Optional, whether the input box is read-only|
|calendarRange|`[number,number]`|[new Date().getFullYear() - 3,new Date().getFullYear() + 3]|Optional, sets the time range displayed on the calendar panel|
|limitDateRange|`[Date,Date]`|[new Date(calendarRange[0]), new Date(calendarRange[1])]|Optional, sets the selectable time range of the calendar panel|
|disabledDate|`(date: Date) => { isDisabled: boolean; tip?: string }`||Optional, sets the disabled time of the calendar panel; disabledDate and limitDateRange are mutually exclusive|
|type|`string`|'date'|Optional, sets the date picker type (date/year/month)|
|position|[`Placement[]`](#placement)|`['bottom-start', 'bottom', 'top', 'top-start', 'bottom-end', 'top-end']`|Optional, specifies the relative position of the drop-down box and the input box|
|display-panel|`'popup' \|'panel'`|'popup'|Optional, display form of the component; the default is popup form, and the optional value panel is panel form|
|overlay-class|`string`|''|Optional, custom style of the popup layer|
|close-scope|`'all' \|'blank'`|'all'|Optional, closing area on click; `all` means closed by clicking inside or outside the menu, `blank` means closed by clicking the blank area outside the menu; only effective when `showTime=false`|

### RangeDatePickerPro Events

|Event|Type|Description|
|:---|:---|:---|
|toggleChange|`(bool: boolean) => void`|Optional, picker open/close toggle event|
|confirmEvent|`(date: Date[]) => void`|Optional, triggered when the user confirms the selected time range|
|panelChange|`() => { year: string; month?: string }`|Optional, triggered when the date panel changes|
|focus|`(e: MouseEvent) => void`|Optional, triggered when the input box gains focus|
|blur|`() => void`|Optional, triggered when the input box loses focus|
|change|`(date: any[]) => void`|Optional, selected time changes|

### RangeDatePickerPro Methods

|Method|Type|Description|
|:---|:---|:---|
|toggle|`() => void`|Expand/collapse the date panel|

### RangeDatePickerPro Slots

|Name|Description|
|:---|:---|
|rightArea|Customizes the content on the right side of the RangeDatePickerPro calendar panel, e.g.: date range shortcut options|
|footer|Customizes the content at the bottom of the RangeDatePickerPro calendar panel|
|prefix|Customizes the icon on the left side of the input box|
|suffix|Customizes the icon on the right side of the input box|
