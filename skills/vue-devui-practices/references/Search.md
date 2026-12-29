# Search Search Box

Search box.

## Basic Usage

Use `sm`, `''`, `lg` to define the basic types of `Search`

```vue
<template>
  <div>
    <d-search @search="onSearch" icon-position="left"></d-search>
  </div>
</template>
<script setup>
const onSearch = (val) => {
  console.log(val);
};
</script>
```

### Search Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|size|`'sm' \|'md' \|'lg'`|'md'|Optional, the search box size, there are three options: lg, 'md', sm|
|placeholder|`string`|--|Optional, the input placeholder|
|max-length|`number`|--|Optional, the max-length of the input|
|delay|`number`|300|Optional, the delay of debounceTime|
|disabled|`boolean`|false|Optional, whether the input is disabled|
|auto-focus|`boolean`|false|Optional, whether the input is auto-focused|
|is-keyup-search|`boolean`|false|Optional, whether to support triggering `search` immediately on input|
|icon-position|`string`|'right'|Optional, the position of the search icon, there are two options: 'left' / 'right'|
|no-border|`boolean`|false|Optional, whether to display the border|
|css-class|`string`|''|Optional, supports passing a class name to the input|
|validate-event|`boolean`|true|Optional, whether to trigger form validation on input|

### Search Events

|Event Name|Type|Description|
|---|---|---|
|search|`string`|Callback triggered by pressing Enter or clicking the search button, returns the value entered in the text box|
|clear|`Function()`|Triggered when the clear icon is clicked|


## Best Practices

- The search icon is on the left by default, configure icon-position="left"
