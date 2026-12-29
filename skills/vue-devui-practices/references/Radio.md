# Radio Radio Button

Radio button.

## Mutually Independent Radio Buttons

```vue
<template>
  <d-radio v-for="item in baseList" v-model="baseChoose" :key="item" :value="item">The Radio value is: {{ item }}</d-radio>
</template>

<script setup>
import { ref } from 'vue';

const baseList = ref(['Item1', 'Item2', 'Item3']);
const baseChoose = ref('Item1');
</script>
```

### radio-group Terminating the Toggle Operation Based on a Condition

Based on the condition, the second radio-group is prevented from switching.

```vue
<template>
  <d-radio-group direction="row" v-model="groupFilterChoose1" :beforeChange="groupFilterBeforeChange">
    <d-radio v-for="item in groupFilterList1" :key="item" :value="item">
      {{ item }}
    </d-radio>
  </d-radio-group>
  <d-radio-group v-model="groupFilterChoose2" direction="row" disabled>
    <d-radio v-for="item in groupFilterList2" :key="item" :value="item">
      {{ item }}
    </d-radio>
  </d-radio-group>
</template>

<script setup>
import { ref } from 'vue';

const groupFilterList1 = ref(['Item1', 'Item2', 'Item3']);
const groupFilterChoose1 = ref('Item1');

const groupFilterList2 = ['Spring', 'Summer', 'Autumn', 'Winter'];
const groupFilterChoose2 = ref('Summer');
const groupFilterBeforeChange = value => {
  return value !== 'Item2';
};
</script>
```

### Radio Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|`string \|number \|boolean`|--|Bound value|
|value|`string \|number \|boolean`|--|Required. The radio button value|
|name|`string`|--|Optional. The radio button name|
|disabled|`boolean`|false|Optional. Whether to disable this radio button|
|before-change|`Function / Promise`|--|Optional. Callback before the radio switches.<br>Returning false prevents the radio from switching|
|border|`boolean`|false|Optional. Whether to have a border|
|size|[IRadioSize](#iradiosize)|md|Optional. The radio size. Only effective when the border attribute is present|
|can-cancel-select|`boolean`|false|Optional. Whether clicking again after selection can cancel the selection|

### Radio Events

|Parameter|Type|Description|
|:---|:---|:---|
|change|`EventEmitter<string>`|Triggered when the radio button value changes. Returns the selected value|

### RadioGroup Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|---|
|v-model|`string \|number \|boolean`|--|Bound value|
|name|`string`|--|Optional. The name of the radio group|
|values|`array`|--|Optional. Radio data group|
|disabled|`boolean`|false|Optional. Whether to disable this option group|
|direction|`'row'` \|`'column'`|'column'|Optional. Sets a horizontal or vertical arrangement|
|before-change|`Function` \|`Promise`|--|Optional. Callback before the radio-group switches.<br>Returning false prevents the radio-group from switching|
|border|`boolean`|false|Optional. Whether to have a border|
|size|[IRadioSize](#iradiosize)|md|Optional. The radio size. Only effective when the border attribute is present|
|radioSize `2.37.0`|[IRadioSize](#iradiosize)|md|Optional. The radio size|
|fill|`string`|--|Optional. The fill color and border color of the button-style Radio when active|
|text-color|`string`|--|Optional. The font style of the selected button. Only exists in button form|

### RadioGroup Events

|Event Name|Type|Description|
|:---|:---|:---|
|change|`EventEmitter<string>`|Triggered when the radio button value changes. Returns the selected value|

### RadioButton Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|value|`string \|number \|boolean`|--|Required. The radio button value|
|name|`string`|--|Optional. The radio button name|
|disabled|`boolean`|false|Optional. Whether to disable this radio button|

### Radio Type Definitions

#### IRadioSize

```ts
type IRadioSize = 'lg' | 'md' | 'sm' | 'xs';
```
