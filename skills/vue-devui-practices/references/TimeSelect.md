# TimeSelect Component

A time selector.

## Basic Usage

```vue
<template>
  <div>
    <h4>basic</h4>
    <d-time-select v-model="time00" />
    <h4>step</h4>
    <d-time-select v-model="time01" step="00:10" />
    <h4>min-time, max-time</h4>
    <div>
      <d-time-select v-model="time02" min-time="02:20" max-time="18:30" />
    </div>
    <h4>min-time, max-time, start, end</h4>
    <div>
      <d-time-select v-model="time03" min-time="09:30" max-time="18:30" start="09:00" end="16:30" />
    </div>
    <h4>disabled</h4>
    <div>
      <d-time-select v-model="time04" disabled />
    </div>
    <h4>Not clearable</h4>
    <div>
      <d-time-select v-model="time04" :clearable="false" />
    </div>
  </div>
</template>
<script setup>
import { ref } from 'vue';

let time00 = ref('');
let time01 = ref('');
let time02 = ref('03:30');
let time03 = ref('09:30');
let time04 = ref('09:30');
</script>
```



### TimeSelect Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|v-model|string|--|The value bound to the selected item|
|disabled|boolean|false|Disabled state|
|size|[ITimeSelect](#itimeselect)|md|Input box size|
|placeholder|string|'Please select a time'|Placeholder content|
|min-time|string|'00:00'|Optional, the earliest time point|
|max-time|string|'24:00'|Optional, the latest time point|
|start|string|'00:00'|Optional, the start time|
|end|string|'24:00'|Optional, the end time|
|step|string|'00:30'|Optional, the interval|
|clearable|boolean|true|Optional, whether the value can be cleared|
|append-to-body|`boolean`|true|Optional, whether to render the popup layer under the body|

### TimeSelect Events

|Event|Description|
|---|---|
|change|Optional, triggered when data is selected|

### TimeSelect Type Definitions

#### ITimeSelect

```ts
type ITimeSelect = 'lg' | 'md' | 'sm';
```
