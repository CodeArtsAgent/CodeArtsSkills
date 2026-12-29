# Watermark

Add text or images to a page as a watermark. Supported in `2.38.0` and later versions.

## Basic Usage

```vue
<template>
  <d-watermark :font="font">
    <div />
  </d-watermark>
</template>

<script setup>
import { reactive } from 'vue';

const font = reactive({
  color: 'rgba(0, 0, 0, .15)',
});
</script>
```

### WaterMark Parameters

|Parameter Name|Description|Type|Default|
|---|---|---|---|
|width|Width of the watermark|`number`|120|
|height|Height of the watermark|`number`|64|
|rotate|Rotation angle of the watermark, in "degrees"|`number`|-22|
|zIndex|z-index value of the watermark|`number`|9|
|image|Watermark image|`string`|—|
|content|Watermark text content|`string \|string[]`|'DevUI'|
|font|Text style|[Font type parameters](#font-type-parameters)|[Font type parameters](#font-type-parameters)|
|gap|Spacing of elements within the watermark|`[number, number]`|[100, 100]|
|offset|Offset value of the watermark, with the baseline at the top-left corner of the container|`[number, number]`|[gap[0] / 2, gap[1] / 2]|

### Font Type Parameters

|Parameter Name|Description|Type|Default|
|---|---|---|---|
|color|Font color|`string`|'rgba(0,0,0,.15)'|
|fontSize|Font size|`number`|16|
|fontWeight|Font weight|`'normal' \|'light' \|'weight' \|number`|'normal'|
|fontFamily|Font family|`string`|'sans-serif'|
|fontStyle|Font style|`'none' \|'normal' \|'italic' \|'oblique'`|'normal'|
|textAlign|Text alignment|`'left' \|'right' \|'center' \|'start' \|'end'`|'center'|
|textBaseline|Text baseline|`'top' \|'hanging' \|'middle' \|'alphabetic' \|'ideographic' \|'bottom'`|'hanging'|
