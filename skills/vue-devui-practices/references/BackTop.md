# BackTop

Back to top.

## Usage

Returns to the top of a container. When scrollTarget is not passed, it returns to the top of the current page.

```vue
<template>
  <div>
    <div ref="scrollTarget">
      <d-list-item v-for="item in 100">{{ item }}. Scroll down</d-list-item>
    </div>
    <d-back-top :scroll-target="scrollTarget" />
  </div>
</template>

<script setup>
import { ref } from 'vue';

const scrollTarget = ref(null);
</script>
```

### BackTop Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|right|`number`|40|Optional. Distance from the button to the right edge of the page.|
|bottom|`number`|40|Optional. Distance from the button to the bottom edge of the page.|
|scrollTarget|`HTMLElement`|document.documentElement|Optional. The object that triggers scrolling.|
|visibleHeight|`number`|200|Optional. The back-to-top button is displayed after the scroll height reaches the value set by visibleHeight, in px.|
