# Slider Slider Input Bar

Slider input bar

#### How to Use



## Basic Usage



```vue
<template>
  <div>
    <d-slider :min="minValue" :max="maxValue" v-model="inputValue"></d-slider>
    <span>{{ minValue }}</span>
    <span>{{ maxValue }}</span>
  </div>
</template>
<script setup>
import { ref } from 'vue';

const inputValue = ref(12);
const minValue = ref(0);
const maxValue = ref(20);
</script>
```



### Slider Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|max|`number`|100|Optional, the maximum value of the slider input bar|
|min|`number`|0|Optional, the minimum value of the slider input bar|
|step|`number`|1|Optional, the step of the slider input bar|
|disabled|`boolean`|false|Optional, when the value is true, user input is disabled|
|tips-renderer|`function`|(val) => String(val)|Optional, the function that renders the Popover content; when null is passed, the Popover is not displayed|
|scale-mark `2.43.0`|`boolean \|(val: number) => string \|VNode`|false|Optional, whether to display scale marks|

### Slider Slots

|Slot Name|Type|Description|
|:---|:---|:---|
|mark `2.43.0`|`scope: number`|Customize the content displayed by the scale marks|
