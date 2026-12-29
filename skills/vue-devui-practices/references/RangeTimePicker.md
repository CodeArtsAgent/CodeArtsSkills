# RangeTimePicker Time Range Picker

## Basic Usage

When `v-model` has no value set, clicking the input box preselects the current time by default. When the end time is earlier than the start time, the start and end times are automatically swapped when the confirm button is clicked to complete the selection.

```vue
<template>
  <h5>Default</h5>
  <d-range-time-picker v-model="selected" clearable @confirm="onConfirm" @toggle-change="onToggleChange"></d-range-time-picker>
  <h5>Disabled</h5>
  <d-range-time-picker v-model="selected" disabled></d-range-time-picker>
</template>

<script setup>
import { ref } from 'vue';

const selected = ref([]);
const onToggleChange = e => {
  console.log('toggle-change', e);
};
const onConfirm = e => {
  console.log('confirm', e);
};
</script>
```

### RangeTimePicker Parameters

|Parameter Name|Type|Default|Description|
|---|---|---|---|
|v-model|`string[]`|[]|Optional. Two-way bound value|
|disabled|`boolean`|false|Optional. Whether disabled|
|clearable|`boolean`|false|Optional. Whether clearing is supported|
|readonly|`boolean`|false|Optional. Whether read-only|
|placeholder|`string[]`|['Please select a time','Please select a time']|Optional. Input box placeholders|
|format|`string`|'hh:mm:ss'|Optional. Format that controls the display and the bound value|
|min-time|`string`|'00:00:00'|Optional. Restricts the minimum selectable time|
|max-time|`string`|'23:59:59'|Optional. Restricts the maximum selectable time|
|size|`'sm' \|'md' \|'lg'`|'md'|Optional. Size|
|menu-width|`number`|--|Optional. Width of the dropdown|
|append-to-body|`boolean`|true|Optional. Whether to render the popup layer under body|
|position|[Placement[]](#placement)|['bottom-start', 'top-start']|Optional. Expansion position of the dropdown|

### RangeTimePicker Events

|Event Name|Type|Description|
|---|---|---|
|toggleChange|`Function(e: boolean)`|Optional. Event triggered when the dropdown is expanded or collapsed. The parameter is the current expanded or collapsed state|
|confirm|`Function(e: string[])`|Optional. Event triggered when the confirm button is clicked after selecting a time. The parameter is the selected value|

### RangeTimePicker Slots

|Slot Name|Description|
|---|---|
|customView|Customizes the area to the left of the confirm button in the dropdown|

### RangeTimePicker Methods

|Slot Name|Type|Description|
|---|---|---|
|toggleMenu|`(status?: boolean) => void`|Expands or collapses the dropdown. The expanded or collapsed state can be specified via `status`|

### Type Definitions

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
