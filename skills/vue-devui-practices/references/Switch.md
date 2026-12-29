# Switch Switch

On/off toggle component.

### size

  size options: `sm | md | lg`, `md` by default

```vue
<template>
  <d-switch v-model="checkedSmall" size="sm"></d-switch>
  <d-switch v-model="uncheckedMiddle"></d-switch>
  <d-switch v-model="checkedLarge" size="lg"></d-switch>
</template>
<script setup>
import { ref } from 'vue';

const checkedSmall = ref(true);
const uncheckedMiddle = ref(false);
const checkedLarge = ref(true);
</script>
```

### Switch Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|`string\|number \|boolean`|--|The bound value|
|size|`sm \|md \|lg`|`md`|Optional, the size of the switch|
|color|`string`|--|Optional, the custom color when the switch is on|
|disabled|`boolean`|false|Optional, whether to disable the switch|
|active-value|`string\|number \|boolean`|true|Optional, the value when the switch is on|
|inactive-value|`string\|number \|boolean`|true|Optional, the value when the switch is off|

### Switch Events

|Event|Type|Description|
|:---|:---|:---|
|change|`EventEmitter<boolean>`|Optional, returns true when the switch is on and false when it is off|

### Switch Slots

|Name|Description|Parameter|
|---|---|---|
|checkedContent|The text in the on state|`-`|
|uncheckedContent|The text in the off state|`-`|
