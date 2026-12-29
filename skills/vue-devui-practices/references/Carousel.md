# Carousel

A set of rotating areas.

## Basic Usage

```vue
<template>
  <d-carousel height="200px">
    <d-carousel-item v-for="item in items" :key="item">{{ item }}</d-carousel-item>
  </d-carousel>
</template>
<script setup>
import { ref } from 'vue';

const items = ref(['page 1', 'page 2', 'page 3', 'page 4']);
</script>
```

### Carousel Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|arrow-trigger|`'hover' \|'never' \|'always'`|'hover'|Optional. Specifies how the switch arrows are displayed. **Arrows are not shown in the vertical direction.**|
|autoplay|`boolean`|false|Optional. Whether to autoplay the carousel.|
|autoplay-speed|`number`|3000|Optional. Used with `autoplay`; the autoplay speed, in ms.|
|height|`string`|'100%'|Optional. Carousel container height.|
|show-dots|`boolean`|true|Optional. Whether to show the panel indicators.|
|dot-position|`'bottom' \|'top' \|'left' \|'right'`|'bottom'|Optional. Position of the panel indicators. In the vertical direction, the default value is `right`.|
|dot-trigger|`'click' \|'hover'`|'click'|Optional. How the indicators trigger the carousel.|
|v-model:active-index|`number`|0|Optional. Index of the active card.|
|loop|`boolean`|true|Optional. Whether to loop.|
|direction|`'horizontal' \|'vertical'`|'horizontal'|Optional. Carousel direction.|

### Carousel Events

|Event|Type|Description|
|:---|:---|:---|
|active-index-change|`EventEmitter<number>`|When the card switches, returns the index of the current card, starting from 0.|
|update:active-index|`EventEmitter<number>`|Two-way binding event for active-index.|

### Carousel Methods

|Method|Description|
|:---|:---|
|prev()|Switches to the previous card.|
|next()|Switches to the next card.|
|goto(index)|Switches to the card at the specified index; the index starts from 0.|
