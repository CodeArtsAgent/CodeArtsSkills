# AutoFocus

Supports automatically focusing input boxes, buttons, and the like after rendering is complete.

## Basic Usage

```vue
<template>
  <d-button @click="show = true">Click here to show the input box</d-button>
  <input v-if="show" v-dAutoFocus="true" placeholder="Auto-focus after rendering" />
</template>

<script setup>
import { ref } from 'vue';

const show = ref(false);
</script>
```

### AutoFocus Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|v-dAutoFocus|`boolean`|false|Whether to focus automatically.|
