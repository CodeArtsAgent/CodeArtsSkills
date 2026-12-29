# TagInput Tag Input

Tag input component.

#### How to Use



## Basic Usage



```vue
<template>
  <d-tags-input v-model="tags" :suggestionList="suggestionList" placeholder="Add a tag" @value-change="valueChange"></d-tags-input>
</template>
<script setup>
import { ref } from 'vue';

const tags = ref([
  { name: 'Tag 1', value: 'tag1' },
  { name: 'Tag 2', value: 'tag2' },
]);
const suggestionList = ref([
  { name: 'Tag 3', value: 'tag3' },
  { name: 'Tag 4', value: 'tag4' },
  { name: 'Tag 5', value: 'tag5' },
]);
const valueChange = event => {
  console.log(event);
  console.log(tags.value);
};
</script>
```



### TagsInput Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|[OptionObjectItem[]](#optionobjectitem)|[]|The two-way bound value|
|suggestionList|[OptionObjectItem[]](#optionobjectitem)|[]|Optional, the suggestion list for tag input|
|placeholder|`string`|''|Optional, the placeholder information displayed in the input|
|before-add|`(tag: OptionObjectItem) => boolean \|Promise<boolean>`|--|Optional, the custom validation function before adding a tag|
|tag-max-width|`string \|number`|'100%'|Optional, the maximum width of tags in the input|
|append-to-body|`boolean`|true|Optional, whether to render the popup layer under body|
|position|[Placement[]](#placement)|['bottom-start', 'top-start']|Optional, the expansion position of the dropdown|
|disabled `2.43.0`|`boolean`|false|Optional, whether to disable|

### TagsInput Events

|Event Name|Description|
|:---|:---|
|value-change|Event triggered when a tag changes, returns the tag that currently changed|

### OptionObjectItem

```ts
interface OptionObjectItem {
  name: string;
  value: string | number;
  [key: string]: unknown;
}
```

### Placement

```ts
type Placement =
  | 'top'
  | 'right'
  | 'bottom'
  | 'left'
  | 'top-start'
  | 'top-end'
  | 'right-start'
  | 'right-end'
  | 'bottom-start'
  | 'bottom-end'
  | 'left-start'
  | 'left-end';
```
