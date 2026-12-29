# Fullscreen

A standard fullscreen mode that fills the current browser window.

```vue
<template>
  <d-fullscreen v-model="isOpen">
    <div>
      <d-button @click="isOpen = !isOpen">{{ btnContent }}</d-button>
    </div>
  </d-fullscreen>
</template>
<script setup>
import { ref, watch } from 'vue';

const isOpen = ref(false);
const btnContent = ref('Fullscreen');

watch(isOpen, newVal => {
  if (newVal) {
    btnContent.value = 'Exit Fullscreen';
  } else {
    btnContent.value = 'Fullscreen';
  }
});
</script>
```

## d-fullscreen Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|v-model|`Boolean`|false|Optional, whether to enable fullscreen|
|mode|`immersive` or `normal`|`normal`|Optional, sets the fullscreen mode|
|z-index|`Number`|10|Optional, sets the fullscreen z-index|
