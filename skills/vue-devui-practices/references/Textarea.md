# Textarea Multi-line Text Box

A text input area.

## Basic Usage

```vue
<template>
  <d-textarea v-model="valueDefault" autofocus id="textArea"></d-textarea>
</template>

<script setup>
import { ref } from 'vue';

const valueDefault = ref('I am the default value');
const valueError = ref('');
</script>
```

### Textarea Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|`string`|-|Optional, the value bound to the text box|
|placeholder|`string`|-|Optional, the text box placeholder|
|disabled|`boolean`|false|Optional, whether the text box is disabled|
|autofocus|`boolean`|false|Optional, whether the text box automatically gets focus|
|error|`boolean`|false|Optional, whether the text box has an input error|
|resize|`'none' \|'vertical' \|'horizontal' \|'both' \|'inherit'`|'none'|Optional, whether the text box is resizable|
|show-count|`boolean`|false|Optional, whether the text box displays the character count|
|rows|`number / string`|2|Optional, text box height control|
|autosize|`boolean / object`|false|Whether the textarea height is adaptive. Accepts an object, e.g.: `{ minRows: 2, maxRows: 6 }`|
|clearable|`boolean`|false|Optional, clears the text box|

### Textarea Events

|Event Name|Callback Parameter|Description|
|:---|:---|:---|
|update|`Function(value: string)`|Text box content changes (triggered in real time)|
|focus|`Function(event: Event)`|Text box gains focus|
|blur|`Function(event: Event)`|Text box loses focus|
|change|`Function(value: string)`|Text box content changes (triggered on blur)|
|keydown|`Function(event: Event)`|A key is pressed in the text box|

### Textarea Methods

|Method Name|Type|Description|
|:---|:---|:---|
|focus|`() => void`|Gains focus|
|blur|`() => void`|Loses focus|

## Best Practices
- Usually limit the maximum number of input characters
