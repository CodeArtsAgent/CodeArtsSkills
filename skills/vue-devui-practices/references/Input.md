# Input Input Box

A text input box.

## When to Use

Use when you need to enter text manually.

## Basic Usage

`v-model` performs two-way binding on the input value, and native attributes supported by input such as `placeholder` are inherited automatically.

```vue
<template>
  <div>
    <h4>Default</h4>
    <d-input v-model="valueBasic1" @blur="onBlur"></d-input>
    <h4>Disabled</h4>
    <d-input v-model="valueBasic2" placeholder="Please enter" disabled></d-input>
    <h4>Error</h4>
    <d-input v-model="valueBasic3" placeholder="Please enter" error></d-input>
    <h4>Show Maximum Character Count</h4>
    <d-input v-model="valueCount" show-count :maxlength="200" placeholder="Please enter"></d-input>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const valueBasic1 = ref('');
const valueBasic2 = ref('');
const valueBasic3 = ref('');
const onBlur = () => {
  console.log(111);
};
</script>
```

### Password Box

Use the `show-password` property to get a password box that can toggle visibility.

```vue
<template>
  <div>
    <d-input v-model="valuePsw" show-password placeholder="Please enter"></d-input>
  </div>
</template>

<script setup>
import { ref } from 'vue';
const valuePsw = ref('');
</script>
```

### Input Box with Icons

To add icons in the input box, you can simply use the prefix and suffix properties. Alternatively, you can use the prefix and suffix slots.

```vue
<template>
  <div>
    <d-row :gutter="10">
      <d-col :span="3">Using Properties</d-col>
      <d-col :span="9">
        <d-input v-model="valueIcon1" placeholder="Please enter" suffix="close" />
      </d-col>
      <d-col :span="9">
        <d-input v-model="valueIcon2" placeholder="Please enter" prefix="search" />
      </d-col>
    </d-row>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const valueIcon1 = ref('');
const valueIcon2 = ref('');
</script>
```

### Composite Input Box

You can add an element before or after the input box, usually a label or a button.

```vue
<template>
  <div>
    <d-input v-model="valueSlot1" placeholder="Please enter">
      <template #prepend>https://</template>
    </d-input>

    <d-input v-model="valueSlot2" placeholder="Please enter">
      <template #prepend>
        <d-select v-model="valueSlot5" :options="options"></d-select>
      </template>
      <template #append>
        <d-icon name="search" />
      </template>
    </d-input>

    <d-input v-model="valueSlot3" placeholder="Please enter">
      <template #append>.com</template>
    </d-input>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue';

const items = ['http://', 'https://'];
const options = reactive(items);
const valueSlot1 = ref('');
const valueSlot2 = ref('');
const valueSlot3 = ref('');
const valueSlot4 = ref('');
const valueSlot5 = ref('');
</script>
```

### Input Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|`string`|''|Bound value|[Basic Usage](#basic-usage)|
|placeholder|`string`|''|Placeholder text of the input box|[Basic Usage](#basic-usage)|
|minlength|`number`|-|Native minlength attribute||
|maxlength|`number`|-|Native maxlength attribute, limits the maximum length of input characters|[Show Character Count](#show-character-count)|
|disabled|`boolean`|false|Optional, whether the text box is disabled|[Basic Usage](#basic-usage)|
|error|`boolean`|false|Optional, whether the text box has an input error|[Basic Usage](#basic-usage)|
|size|`'sm' \|'md' \|'lg'`|'md'|Optional, text box size; three options `'lg'`,`'md'`,`'sm'`|[Size](#size)|
|validate-event|`boolean`|true|Optional, whether to trigger form validation on input||
|prefix|`string`|-|Optional, custom prefix icon|[Input Box with Icons](#input-box-with-icons)|
|suffix|`string`|-|Optional, custom suffix icon|[Input Box with Icons](#input-box-with-icons)|
|show-password|`boolean`|false|Optional, whether to display as a password box|[Password Box](#password-box)|
|clearable|`boolean`|false|Optional, whether the input can be cleared|[One-click Clear](#one-click-clear)|
|name|`string`|''|Equivalent to the native input name attribute||
|readonly|`boolean`|false|Native readonly attribute, whether it is read-only||
|autocomplete|`string`|'off'|Native autocomplete attribute||
|autofocus|`boolean`|false|Automatically get focus|[Basic Usage](#basic-usage)|
|show-count|`boolean`|false|Optional, whether the text box displays the character count|[Show Character Count](#show-character-count)|

### Input Slots

|Name|Description|
|:---|:---|
|prefix|Content at the head of the input box|
|suffix|Content at the tail of the input box|
|prepend|Content placed before the input box|
|append|Content placed after the input box|

### Input Events

|Event Name|Callback Parameter|Description|
|:---|:---|:---|
|focus|`Function(e: FocusEvent)`|Triggered when focus is gained|
|blur|`Function(e: FocusEvent)`|Triggered when focus is lost|
|input|`Function(value: string)`|Triggered when the input value changes|
|change|`Function(value: string)`|Triggered when the input box loses focus or Enter is pressed|
|keydown|`Function(e: KeyboardEvent)`|Triggered when a key is pressed|
|clear|-|Triggered when the clear button generated by the `clearable` property is clicked|
|copy|`Function(e: Event)`|Triggered when the input box content is copied|
|cut|`Function(e: Event)`|Triggered when the input box content is cut|

### Input Methods

|Method|Description|
|:---|:---|
|focus|Makes the input gain focus|
|blur|Makes the input lose focus|
|select|Selects the text in the input|

## Best Practices

- placeholder must be set
- Usually limit the maximum number of input characters
