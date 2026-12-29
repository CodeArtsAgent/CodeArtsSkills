# ColorPicker

A control for entering or selecting a color.

## Basic Usage

```vue
<template>
  <div>
    <d-color-picker :type="['solid', 'linear', 'radial']" :color="defaultColor" @select-color="select"></d-color-picker>
    <div>
      <h3>Color Preview</h3>
      <div></div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const defaultColor = ref('rgba(71,198,176,0.5)');
const renderColor = ref('rgba(71,198,176,0.5)');

const select = color => {
  console.log('demo', color);
  renderColor.value = color;
};
</script>
```

### ColorPicker Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|color|`string`|'rgba(0,123,255,1)'|The currently selected color, which must be a string in hexadecimal, rgb or rgba form|
|basic-colors|`Array<string>`|[DEFAULT_BASIC_COLORS](#default_basic_colors)|Basic color palette|
|recent-use-limit|`number`|10|Sets the number of recently used colors to display|
|recently-used-colors|`Array<string>`|Reads recently selected colors from localStorage|Sets the recently used colors|
|clearable|`boolean`|false|Optional, whether the color can be cleared|

### ColorPicker Events

|Event|Callback Parameters|Description|
|:---|:---|:---|
|select-color|`Function(color: string)`|Callback function when a color is selected; the parameter is the currently selected color|

### Type Definitions

#### DEFAULT_BASIC_COLORS

```ts
const DEFAULT_BASIC_COLORS = [
  '#0B81F6',
  '#A3D7FF',
  '#FCA44C',
  '#FFDBAD',
  '#715DD4',
  '#D0C1FF',
  '#47C6B0',
  '#ADF9E7',
  '#505B90',
  '#BDCCF4',
  '#54D2EB',
  '#ABF0F8',
  '#55B164',
  '#AEF6B5',
  '#EDD249',
  '#FAF19C',
  '#B05BC1',
  '#EFB8F5',
  '#FE7E64',
  '#FBC1AF',
];
```
