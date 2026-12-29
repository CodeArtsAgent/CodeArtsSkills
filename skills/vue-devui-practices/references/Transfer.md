# Transfer-Pro Transfer

A two-column transfer selection box, supported in versions `2.38.0` and later.

#### How to Use



## Basic Usage

Basic usage of the transfer box: use `options` to set the options, `v-model` to set the value, and the `change` event to trigger value changes.


```vue
<template>
  <d-transfer-pro v-model="modelValue" :options="options" @change="onChange" />
</template>
<script setup>
import { ref } from 'vue';

function getOptions(num) {
  return new Array(num).fill('').map((_, index) => ({ value: index, name: `item${index}` }));
}
const options = ref(getOptions(20));
const modelValue = ref([]);
const onChange = console.log;
</script>
```



### Parameters

|**Parameter**|**Type**|**Default**|**Description**|
|---|---|---|---|
|model-value/v-model|`(string \|number)[]`|-|Optional, the value bound to the selected items, corresponding to the right transfer box options|
|options/v-model:options|[TransferOption[]](#transeroption)|`[]`|Optional, the transfer box source data|
|source-title|`string`|`'source-title'`|Optional, the title of the left transfer box|
|target-title|`string`|`'target-title'`|Optional, the title of the right transfer box|
|source-check-value/v-model:source-check-value|`(string \|number)[]`|`[]`|Optional, the selected value of the left transfer box|
|target-check-value/v-model:target-check-value|`(string \|number)[]`|`[]`|Optional, the selected value of the right transfer box|
|filter|`boolean \|` [FilterFn](#filterfn)|`false`|Optional, whether searching is enabled; when a function, it is a custom filter method|
|searchProps|[SearchProps](../search/#search-parameters)|`{placeholder: 'Please enter', isKeyupSearch: true}`|Optional, the search component parameters|
|source-search/v-model:source-search|`string`|--|Optional, the left transfer box search text|
|target-search/v-model:target-search|`string`|--|Optional, the right transfer box search text|
|unit|`string`|--|Optional, the unit of the count|

### Events

In addition to the two-way binding event, the following events are available

|**Parameter**|**Type**|**Description**|
|---|---|---|
|change|`(value: (string \|number)[]) => void`|Optional, the transfer box value changes|
|check-value-change|`(checkValue:(string \|number)[] ,type: PanelType) => void`|Optional, the selected value changes|
|check-all-change|`(checked: boolean, type: PanelType) => void`|Optional, the select-all state changes|
|option-check|`(checked: boolean, option: TransferOption, type: PanelType) => void`|Optional, an option's checked state changes|
|search|`(search: string, type: PanelType) => void`|Optional, the filter event|
|options-change|`(options: TransferOption[]) => void`|Optional, the data source changes|
|option-drag|`(e: TransferDragEvent )=> void`|Optional, option drag|

### Slots

|**Parameter**|**Type**|**Description**|
|---|---|---|
|header|`{type: PanelType, options: TransferOption[]}`|Optional, the panel title|
|option|`{type: PanelType, option: TransferOption, search?: string}`|Optional, the option|
|operate|-|Optional, the operation component|
|empty|`{type: PanelType, search?: string}`|Optional, the empty state|
|panel|`{type: PanelType, search?: string, options: TransferOption[] }`|Optional, the panel|

### Types

#### PanelType

Panel type

```ts
export type PanelType = 'source' | 'target';
```

#### TranserOption

Option type

```ts
export interface TransferOption {
  value: string | number;
  name: string;
  disabled?: boolean;
}
```

#### FilterFn

Filter function

```ts
export type FilterFn = (search: string, options: TransferOption[], type: PanelType) => TransferOption[];
```

#### TransferDragEvent

Drag event

```ts
export interface TransferDragEvent {
  option: TransferOption;
  from: { index: number; type: PanelType };
  to: { index: number; type: PanelType };
}
```
