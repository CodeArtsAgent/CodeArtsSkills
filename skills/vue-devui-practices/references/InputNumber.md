# InputNumber Number Input Box

Number input box component.

#### How to Use



## Basic Usage

Simply bind a variable in the d-input-number element using `v-model`; the initial value of the variable is the default value.

```vue
<template>
  <div>
    <d-input-number v-model="num" @change="onChange" placeholder="Please enter"></d-input-number>
  </div>
</template>
<script setup>
import { ref } from 'vue';

const num = ref(0);
const onChange = (newVal, oldVal) => {
  console.log(newVal, oldVal);
};
</script>
```

### InputNumber Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|`number`|--|Optional, value of the text box|
|step|`number`|1|Optional, step size|
|placeholder|`string`|--|Optional, text box placeholder|
|max|`number`|Infinity|Optional, maximum value max of the input box|
|min|`number`|-Infinity|Optional, minimum value min of the input box|
|disabled|`boolean`|false|Optional, whether the text box is disabled|
|precision|`number`|--|Optional, numeric precision|
|size|`'lg' \|'md' \|'sm'`|'md'|Optional, text box size|
|formatter|`(val: number \|string) => number \|string`|--|Optional, used to format the content displayed in the input box|

### InputNumber Events

|Event Name|Callback Parameter|Description|
|:---|:---|:---|
|change|`Function(currentVal: number \|undefined, oldVal:number \|undefined)`|Triggered when the bound value changes|
|blur|`Function(event: Event)`|Triggered when the Input loses focus|
|focus|`Function(event: Event)`|Triggered when the Input gains focus|
|input|`Function(currentValue: number \|undefined)`|Triggered when the Input receives input|

### InputNumber Methods

|Method Name|Type|Description|
|:---|:---|:---|
|focus|`() => void`|Makes the Input gain focus|
|blur|`() => void`|Makes the Input lose focus|
|select|`() => void`|Selects the content in the Input|
