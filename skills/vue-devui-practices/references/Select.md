# Select Dropdown Select

Dropdown select box.

## Basic Usage

Set the `Select` size via `size`: `sm`, `md(default)`, `lg`, and set the underlined-only border style via `overview`: `underlined`

```vue
<template>
  <div>
    <d-select v-model="value2" :options="options">
      <template #customView>
        <div>Selected： {{ value2 }}</div>
      </template>
    </d-select>
    <br />
    Underlined
    <d-select v-model="value4" :options="options" :show-animation="false" size="lg" overview="underlined"></d-select>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue';

const value2 = ref('');
const value4 = ref('');
const items = new Array(6).fill(0).map((item, i) => `Option ${i + 1}`);
const options = reactive(items);
</script>
```

### Select Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|---|
|options|`array`|[]|Optional, mutually exclusive with using the option child component; there must be one and only one of the two.|
|multiple|`boolean`|false|Optional, whether multiple selection is supported|
|size|`string`|'md'|Optional, the dropdown size, there are three options: 'lg', 'md', 'sm'|
|position|[Position[]](#position)|['bottom', 'top']|Optional, the popup position of the dropdown, adapts according to the configured position|
|disabled|`boolean`|false|Optional, whether to disable the dropdown|
|placeholder|`string`|'Please select'|Optional, the placeholder of the input|
|overview|`string`|'border'|Optional, determines the display style of the select box, by default there is a border 'border', 'underlined'|
|option-disabled-key|`string`|''|Optional, disable a single option;<br>when the passed resource options type is Object, e.g. set to 'disabled',<br>then when the disabled property of the object is true, the option will be disabled;<br>when set to '', a single option is not disabled|
|clearable `2.38.0`|`boolean`|false|Optional, configures whether to allow clearing the selected value, only applicable to single selection|
|collapse-tags|`boolean`|false|Optional, configures whether to allow merging selected items into a count display|
|max-collapse-tags|`number`|1|Optional, the maximum number of Tags to display, only takes effect when collapse-tags is set to true.|
|collapse-tags-tooltip|`boolean`|false|Optional, configures whether to enable hovering over the collapsed text to show the specific selected values|
|tooltip-max-width|`number`|--|Optional, the maximum width of the hover tooltip, only takes effect when collapse-tags-tooltip is enabled|
|tooltip-class|`string`|--|Optional, the custom class name of the hover tooltip, only takes effect when collapse-tags-tooltip is enabled|
|filter|`boolean \|function`|false|Optional, configures whether to enable the filter feature; when configured as a function, it is a custom search filter method|
|remote|`boolean`|false|Optional, configures whether to enable remote search, used with the filter function|
|allow-create|`boolean`|false|Optional, configures whether to enable adding options, used when filter is true|
|search-delay|`number`|300|Optional, the search debounce delay|
|search-max-length|`number`|Infinity|Optional, the maximum search length of the input|
|no-data-text|`string`|'No data'|Optional, the text displayed when there are no options, which can also be customized via the empty slot|
|no-match-text|`string`|'No matching records found'|Optional, the text displayed when no records match the search criteria, which can also be customized via the empty slot|
|loading|`boolean`|false|Optional, configures whether the dropdown options are loaded remotely, used with loading-text|
|loading-text|`string`|'Loading'|Optional, the text displayed during remote search|
|multiple-limit|`number`|0|Optional, effective when the multiple property is set to true, indicating the maximum number of items the user can select; 0 means no limit|
|show-animation|`boolean`|true|Optional, whether to enable animation|
|validate-event|`boolean`|true|Optional, whether to trigger form validation on selection|
|menu-width|`number`|--|Optional, sets the width of the dropdown, by default the dropdown width is consistent with the input|
|tag-max-width|`string`|'100%'|Optional, when multiple selection, the maximum width of a single tag; overflow shows an ellipsis and hovering shows the full content|
|lazy|`boolean`|false|Optional, whether to trigger lazy loading when the dropdown scrolls to the bottom|
|lazy-loading|`boolean`|false|Optional, whether to show a loading animation when lazy loading is triggered, only takes effect when lazy is true|
|value-key|`string`|'value'|Optional, specifies the key representing value in options, 'value' by default|
|filter-key|`string`|'name'|Optional, specifies the key representing name in options, 'name' by default|
|append-to-body|`boolean`|true|Optional, whether to render the options popup layer under body|
|default-first-option|`boolean`|false|Optional, whether to select the first matched item when pressing Enter in the input. Must be used with filter|
|overlay-class|`string`|''|Optional, custom dropdown style|
|option-all|`boolean`|false|Optional, whether to display a select-all option in multiple selection scenarios|
|show-empty-when-unmatched|`boolean`|true|Optional, whether the input does not display content when the value bound to v-model has no matching option in options|
|option-all-config|[IOptionAllConfig](#ioptionallconfig)|{}|Optional, configures the select-all option, only takes effect when `option-all` is `true`|
|virtual-scroll|`boolean`|false|Optional, enables virtual scrolling|
|auto-reset-filter|`boolean`|false|Optional, automatically clears the search text after an option is selected|
|auto-open-menu|`boolean`|true|Optional, when `remote` is enabled, whether the dropdown automatically expands when the input is clicked; `false` means the dropdown automatically expands after content is entered|

### Select Events

|Event Name|Type|Description|
|:---|:---|:---|
|value-change|`Function(data)`|Optional, triggered when the selected value changes, the parameter is the currently selected value (an array for multiple selection)|
|toggle-change|`Function(boolean)`|Optional, the dropdown open/close toggle event|
|focus|`Function()`|Optional, triggered when focus is gained|
|blur|`Function()`|Optional, triggered when focus is lost|
|clear|`Function()`|Optional, triggered when all options are cleared via the right-side delete icon|
|remove-tag|`Function(value)`|Optional, triggered when a single tag is removed in multiple selection, the parameter is the value of the current tag|
|load-more|`Function()`|Optional, the event triggered when the dropdown lazy loads, only takes effect when lazy is true|
|list-scroll|`Function(e: Event)`|Optional, the event triggered when the option list in the dropdown scrolls|

### Select Slots

|Name|Description|
|:---|:---|
|default|Optional, customize the content of the Select dropdown panel (OptionGroup/ Option)|
|selected|Optional, customize the content of the selected area when selecting an item. slotProps: the selected item content|
|empty|Optional, customize the dropdown panel content when there are no options|
|customTopView|Optional, customize the top area of the dropdown|
|customView|Optional, customize the bottom area of the dropdown|
|prefix|Optional, the input prefix|

### Select Methods

|Name|Description|
|:---|:---|
|focus|Makes the input of the selector gain focus|
|blur|Makes the input of the selector lose focus|
|toggleChange|Shows/hides the dropdown list of the selector, the parameter is `true`/`false`|

### OptionGroup Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|label|`string`|''|Optional, the group name|
|disabled|`boolean`|false|Optional, whether to disable all options under the group|

### OptionGroup Slots

|Name|Description|
|:---|:---|
|default|Customize the display content of a single option (Option)|

### Option Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|value|`string \|number`|''|Required, the unique identifier of the option|
|name|`string`|''|Optional, the display content of the option|
|disabled|`boolean`|false|Optional, disable a single option|
|checkbox|`boolean`|false|Optional, customize the option to display a checkbox in multiple selection|

### Option Slots

|Name|Description|
|:---|:---|
|default|Customize the display content of a single option|

### Type Definitions

#### Position

```ts
type Position =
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

#### IOptionAllConfig

```ts
interface IOptionAllConfig {
  name: string; // Select-all text
}
```
