# RuledPagination Pagination with Built-in Rules

Through the component's built-in rules, the modules that the pager needs to display are flexibly adjusted according to the total number of items, reducing useless operations and irrelevant information

```vue
<template>
  <dp-ruled-pagination
    v-model:pageIndex="pageIndex"
    v-model:pageSize="pageSize"
    :total="2"
    :total-item-text="'Total Items'"
    can-jump-page
    can-view-total
    can-change-page-size
  ></dp-ruled-pagination>
</template>

<script>
import { defineComponent, ref } from 'vue';

export default defineComponent({
  setup() {
    const pageIndex = ref(1);
    const pageSize = ref(10);

    return { pageIndex, pageSize };
  },
});
</script>
```

### RuledPagination Parameters & Events

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|page-size|`number`|10|Optional, the maximum number of items displayed per page|
|total|`number`|0|Optional, the total number of items to display|
|page-size-options|`number[] `|10|Optional, the data source of the dropdown for the maximum number of items per page,<br>by default there are four options: 5, 10, 20, 50|
|page-size-direction|`'bottom' \|'top' \|'left' \|'right'`|['bottom','top']|Optional, sets the display direction of the dropdown for the number of items per page|
|page-index|`number`|1|Optional, the initial page number|
|max-items|`number`|10|Optional, the maximum number of buttons displayed by the pager|
|size|`'lg' \|'md' \|'sm'`|''|Optional, the size of the pagination component|
|can-jump-page|`boolean`|false|Optional, whether to display the page jump input|
|can-change-page-size|`boolean`|false|Optional, whether to display the dropdown for the maximum number of items per page|
|can-view-total|`boolean`|false|Optional, whether to display the total number of items|
|total-item-text|`string`|'All Items'|Optional, the total items text|
|go-to-text|`string`|'Go to'|Optional, the total items text|
|per-page-text `2.38.0`|`string`|'items/page, '|Optional, the items per page text|
|show-jump-button|`boolean`|false|Optional, whether to display the jump button|
|show-true-page-index|`boolean`|false|Optional, switch for also displaying the current page number when the page number exceeds the pagination range|
|lite|`boolean`|false|Optional, whether to switch to lite mode|
|show-page-selector|`boolean`|true|Optional, whether to display the page number dropdown in `lite mode`|
|have-config-menu|`boolean`|false|Optional, whether to display the configuration in `lite mode`|
|auto-fix-page-index|`boolean`|true|Optional, whether to automatically fix the page number when pageSize changes,<br>if the `pageIndex` is handled in the<br>`pageSizeChange` event, it is recommended to set this to `false`|
|auto-hide|`boolean`|false|Optional, whether to auto-hide,<br>when auto-hide is true,<br>and the minimum value of pageSizeOptions is greater than total,<br>the pagination is not displayed|
|append-to-body|`boolean`|true|Optional, whether to render the popup layer under body|

### Pagination Events

|Event Name|Type|Description|
|:---|:---|:---|
|page-index-change|`(pageIndex: number) => void`|Optional, callback when the page number changes, returns the current page number value|
|page-size-change|`(pageSize: number) => void`|Optional, callback when the maximum number of items per page changes, returns the current number of items displayed per page|

### Pagination Slots

|Event Name|Type|Description|
|:---|:---|:---|
|preLink|--|Icon displayed on the previous page button, set to the left arrow icon by default|
|nextLink|--|Icon displayed on the next page button, set to the right arrow icon by default|
|totalText|--|Custom content of the total items|
