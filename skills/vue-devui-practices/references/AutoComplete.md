# AutoComplete

Suggests possible input results the user may want.

## Basic Usage

Set the data source for autocompletion via source.

```vue
<template>
  <d-auto-complete
    :delay="1000"
    :source="source"
    v-model="value"
    :allow-empty-value-search="allowEmptyValueSearch"
    :select-value="selectValue"
    :trans-input-focus-emit="transInputFocusEmit"
    :position="position"
    :width="420"
    :append-to-body="false"
  ></d-auto-complete>
</template>

<script setup>
import { ref } from 'vue';

const value = ref('');
const allowEmptyValueSearch = ref(true);
const source = ref([
  'C#',
  'C++',
  'Python',
  'Java',
  'JavaScript',
]);
const position = ref(['bottom']);

const selectValue = e => {
  console.log('selectValue', e);
};

const transInputFocusEmit = () => {
  console.log('transInputFocusEmit');
};
</script>
```

### AutoComplete Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|size|`'sm' \| 'md' \| 'lg'`|'md'|Optional. Input box size; there are three options: `'lg'`, `'md'`, and `'sm'`.|
|placeholder|`string`|'Search'|Optional. Placeholder.|--|
|source|[`SourceType`](#sourcetype)|--|Required. Not required if searchFn is provided.|
|allow-empty-value-search|`boolean`|false|Optional. Whether to perform search suggestions when the bound input value is empty.|
|append-to-body|`boolean`|false|Optional. Whether the dropdown popup is appended to body.|
|position|[`Placement`](#placement)|`['bottom']`|Optional. Specifies the relative position of the dropdown to the input box.|
|disabled|`boolean`|false|Optional. Whether to disable the directive.|
|delay|`number`|300|Optional. Searches only after the delay has elapsed and no new value has been entered (`ms`).|
|disabled-key|`string`|--|Optional. Disables a single option.|
|formatter|`(item: any) => string`|[`defaultFormatter`](#defaultFormatter)|Optional. Formatter function.|
|highlight-matched-text|`boolean`|false|Optional. Whether to highlight the matched keyword.|
|is-searching|`boolean`|false|Optional. Whether searching is in progress; controls whether searchingTemplate is displayed.|
|scene-type|`string`|--|Optional. Values are 'select' and 'suggest'.|
|search-fn|`(term: string) => Array<any>`|[`defaultSearchFn`](#defaultSearchFn)|Optional. Custom search filtering.|
|tips-text|`string`|'Most Recent Input'|Optional. Tip text.|
|latest-source|`Array<any>`|--|Optional. Most recent input.|
|value-parser|`(item: any) => any`|[`defaultValueParse`](#defaultValueParse)|Optional. Processes the data after selection.|
|enable-lazy-load|`boolean`|false|Optional. Whether to allow lazy loading.|
|width|`number`|400|Optional. Adjusts the width (`px`).|
|show-animation|`boolean`|true|Optional. Whether to enable animation.|
|prefix|`string`|--|Optional. Custom prefix icon.|
|suffix|`string`|--|Optional. Custom suffix icon.|
|clearable|`boolean`|false|Optional. Whether the input can be cleared.|
|load-more|`function`|--|Lazy-load trigger event; used with `enable-lazy-load`.<br>Use `$event.loadFinish()` to turn off the loading state.<br>$event is the instance of AutoCompleteComponent.|
|select-value|`function(value)`|--|Optional. Callback function after an option is selected.|
|trans-input-focus-emit|`function`|--|Optional. Callback function on Input focus.|
|maxlength|`number`|--|Optional. Native maxlength attribute of the input element.|
|minlength|`number`|--|Optional. Native minlength attribute of the input element.|
|enable-enter `2.42.0`|`boolean`|true|Optional. Whether to enable selection with the Enter key.|

### AutoComplete Events

|Event|Type|Description|
|:---|:---|:---|
|blur|`Function`|Event fired when the input loses focus.|
|clear|`Function`|Event fired when the input is cleared.|
|select|`() => SourceType`|Event fired when a suggestion item is clicked and selected.|

### AutoComplete Methods

|Method|Type|Description|
|:---|:---|:---|
|focus|`Function`|Focuses the input box.|

### AutoComplete Slots

|Slot|Description|
|:---|:---|
|item|Optional. Custom display template. slotProps: { index: index, item: current item content }.|
|nothing|Optional. Display result when there are no matching items. slotProps: input content.|
|searching|Optional. Custom template shown while searching. slotProps: input content.|
|prefix|Optional. Content at the start of the input box.|
|suffix|Optional. Content at the end of the input box.|
|prepend|Optional. Content prepended to the input box.|
|append|Optional. Content appended to the input box.|
|noResultItemTemplate|Optional.|

### Type Definitions

#### SourceType

```ts
interface SourceItemObj {
  label: string;
  disabled: boolean;
  [propName: string]: unknown;
}
type SourceType = Array<string> | Array<SourceItemObj>;
```

#### Placement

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

#### defaultSearchFn

```ts
defaultSearchFn = (term: string) => {
  type ItemType = (typeof source.value)[0];
  const arr: ItemType[] = [];
  source.value.forEach(item => {
    let cur = formatter.value(item as ItemType);
    cur = cur.toLowerCase();
    if (cur.startsWith(term)) {
      arr.push(item);
    }
  });
  return arr as SourceType;
};
```

term is the entered keyword.

#### defaultFormatter

```ts
defaultFormatter = (item: string | SourceItemObj) => {
  if (typeof item === 'string') {
    return item;
  }
  return item !== null ? item.label || item.toString() : '';
};
```

item is the data item.

#### defaultValueParse

```ts
defaultValueParse = item => item;
```
