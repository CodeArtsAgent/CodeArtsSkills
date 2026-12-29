# CheckBox

Checkbox.

## Basic Usage

```vue
<template>
  <div>
    <d-checkbox label="Checked"  title="my title" v-model="checked" />
    <d-checkbox label="Disabled"  v-model="checked" :disabled="true" />
    <d-checkbox label="Half-checked" :isShowTitle="false" :half-checked="halfCheck" v-model="allCheck" @change="onHalfCheckboxChange" />
    <d-checkbox label="Half-checked" :isShowTitle="false" :half-checked="halfCheck" v-model="allCheck" @change="onHalfCheckboxChange" :disabled="true" />
    <d-checkbox :isShowTitle="false" v-model="unchecked3">
      <div>
        <d-select v-model="value1" :options="[1, 2, 3, 4]" size="sm" @click="handleChange"></d-select>
        <span>Custom label template</span>
      </div>
    </d-checkbox>
  </div>
</template>
<script setup>
import { ref } from 'vue';

const checked = ref(true);
const unchecked = ref(false);
const unchecked3 = ref(false);
const halfCheck = ref(true);
const halfCheck2 = ref(true);
const allCheck = ref(false);
const allCheck2 = ref(false);
const customCheck = ref(true);
const value1 = ref(null);

const onHalfCheckboxChange = value => {
  halfCheck.value = !allCheck.value;
  console.log('halfCheckbox checked:', value);
};

const onHalfCheckboxChange2 = value => {
  halfCheck2.value = !allCheck2.value;
  console.log('halfCheckbox checked:', value);
};

const handleChange = $event => {
  $event.preventDefault();
  $event.stopPropagation();
};
</script>
```

### Checkbox Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|---|
|name|`string`|--|Optional, form field name, the native name attribute of input|
|label|`string`|--|Optional, displayed label|
|value|`string\|number`|--|Optional, value of the selected state (only effective within checkbox-group or when bound to an array)|
|half-checked|`boolean`|false|Optional, half-checked state|
|is-show-title|`boolean`|true|Optional, whether to show the title tooltip,<br>displays the value of the `label` parameter by default|
|title|`string`|--|Optional, custom title tooltip content to display|
|color|`string`|--|Optional, checkbox color|
|disabled|`boolean`|false|Optional, whether to disable|
|before-change|`Function\|Promise<boolean>`|--|Optional, callback function before the checkbox toggles,<br>returns a boolean; returning false prevents the checkbox from toggling|
|size|`'lg' \|'md' \|'sm' \|'xs'`|md|Optional, checkbox size, only effective when the border property is present|
|checkboxSize|`'lg' \|'md' \|'sm' \|'xs'`|md|Optional, checkbox size|
|border|`boolean`|false|Optional, whether a border is present|

### Checkbox Events

|Event|Description|
|:---:|:---:|
|change|Event emitted when the checkbox value changes, the value is the current state|

### CheckboxGroup Parameters

|Parameter|Type|Default|Description|
|:---:|:---:|:---:|:---|
|name|`string`|--|Optional, form field name, the native name attribute of input|
|direction|`'row' \|'column'`|'column'|Optional, display direction|
|item-width|`number`|--|Optional, width of each checkbox item (px)|
|options|`array`|[]|Optional, array of checkbox options|
|half-checked|`boolean`|false|Optional, half-checked state|
|is-show-title|`boolean`|true|Optional, whether to show the title tooltip,<br>displays the value of the `label` parameter by default|
|color|`string`|--|Optional, checkbox color|
|show-animation|`boolean`|true|Optional, controls whether to show animations; not available in button form|
|disabled|`boolean`|false|Optional, whether to disable|
|max|`number`|--|Optional, maximum number of checkboxes that can be checked|
|before-change|`Function`\|<br>`Promise<boolean>`|--|Optional, callback function before the checkbox toggles,<br>returning false prevents the checkbox from toggling|
|size|`'lg' \|'md' \|'sm' \|'xs'`|md|Optional, checkbox size, only effective when the border property is present|
|checkboxSize|`'lg' \|'md' \|'sm' \|'xs'`|md|Optional, checkbox size|
|border|`boolean`|false|Optional, whether a border is present|
|text-color|`string`|--|Optional, font style of the selected button; only exists in button form|

### CheckboxGroup Events

|Event|Description|
|:---|:---|
|change|Checkbox value change event|
