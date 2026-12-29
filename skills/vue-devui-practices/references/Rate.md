# Rate

Rating.

## Read-only Mode

```vue
<template>
  <d-rate :read="true" v-model="valueReadonly" />
</template>
<script setup>
import { ref } from 'vue';

const valueReadonly = ref(3.5);
</script>
```

## Rate Props

|Prop|Type|Default|Description|
|:---|:---|:---|:---|
|read|`boolean`|false|Optional, whether to enable read-only mode; the component cannot be interacted with in read-only mode|
|count|`number`|5|Optional, sets the total number of levels|
|type|`'success'\|'warning'\|'error'`|--|Optional, sets the type of the current rating; different types correspond to different colors|
|color|`string`|--|Optional, star color|
|icon|`string`|--|Optional, style of the rating icon; only icons in the devUI icon library are supported|
|character|`string`|--|Optional, style of the rating icon; only one of icon and character can be set|
|allow-half|`boolean`|false|Optional, whether to allow half selection in dynamic mode|

## Rate Events

|Prop|Type|Description|Callback Param|
|:---|:---|:---|:---|
|change|`EventEmitter<number>`|Triggered when the rating value changes|The changed rating value|
