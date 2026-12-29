# Calendar

## Basic Usage

`v-model` sets the currently selected date. When no value is set, the current time is displayed by default. The panel displays the month of the selected date. The `date-change` event is fired when a date is clicked.

```vue
<template>
  <d-calendar v-model="date" @date-change="onDateChange"></d-calendar>
</template>

<script setup>
import { ref } from 'vue';

const date = ref('2024-10-11');

const onDateChange = (e) => {
  console.log(e);
};
</script>
```

### Calendar Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|`Date \|string \|number`|''|The selected date.|
|show-header|`boolean`|true|Whether to show the header.|
|range `2.42.0`|`Date[] \|string[]`|--|Optional. The selectable date range.|

### Calendar Events

|Event|Type|Description|
|:---|:---|:---|
|date-change|`Function(e: Date)`|Fired when the selected date changes.|

### Calendar Slots

|Slot|Type|Description|
|:---|:---|:---|
|cell|`CalendarDateItem`|Custom date content.|

### Calendar Methods

|Method|Type|Description|
|:---|:---|:---|
|changePanel|`(year: number, month: number) => void`|Changes the currently displayed month.|

### Type Definitions

#### CalendarDateItem

```ts
interface CalendarDateItem {
  year: number; // Year
  month: number; // Month, 1-12
  day: number; // Day
  type: CalendarDateItemType; // Month the date belongs to
  isToday?: boolean; // Whether it is today
  disabled?: boolean; // Whether disabled; dates outside the range are disabled
}
```

#### CalendarDateItemType

The month the date belongs to: the previous month, the current month, or the next month.

```ts
type CalendarDateItemType = 'prev' | 'current' | 'next';
```
