# TimePicker Component

A time selector.

## Basic Usage

```vue
<template>
  <div>
    <h4>basic</h4>
    <d-time-picker v-model="time01" placeholder="Please select a time" />
  </div>
  <div>
    <h4>default open</h4>
    <d-time-picker v-model="vModelValue" :time-picker-width="300" :autoOpen="true" />
  </div>
  <div>
    <h4>disabled</h4>
    <d-time-picker v-model="vModelValue" disabled />
  </div>
</template>

<script setup>
import { ref } from 'vue';

let vModelValue = ref('12:30:40');
let time01 = ref('');
</script>
```



### TimePicker Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|disabled|`boolean`|false|Optional, disables selection|
|timePickerWidth / time-picker-width|`number`|---|Optional, the width of the dropdown|
|autoOpen|`boolean`|false|Optional, whether to expand directly on initialization|
|format|`string`|'hh:mm:ss'|Optional, the format string passed in, controls the time format|
|minTime / min-time|`string`|'00:00:00'|Optional, restricts the minimum selectable time|
|maxTime / max-time|`string`|'23:59:59'|Optional, restricts the maximum selectable time|
|customViewTemplate|`TemplateRef`|--|Optional, customize the shortcut time-setting or the custom action area content|
|showAnimation|`boolean`|true|Optional, whether to enable animation|
|append-to-body|`boolean`|true|Optional, whether to render the popup layer under the body|
|position|[Placement[]](#placement)|['bottom-start', 'top-start']|Optional, the expand position of the dropdown|

### TimePicker Events

|Event|Type|Description|
|---|---|---|
|change|EventEmitter|Optional, emits the data of the newly activated sub-item when confirmed|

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
