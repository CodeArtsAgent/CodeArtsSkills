# Pagination Pagination

Pagination component.

#### How to Use



## Basic Usage



```vue
<template>
  <template v-for="size in sizes" :key="size">
    <h5>size = '{{ size }}'</h5>
    <d-pagination
      :size="size"
      :total="pager.total"
      v-model:pageSize="pager.pageSize"
      v-model:pageIndex="pager.pageIndex"
      :can-view-total="true"
      :can-change-page-size="true"
      :can-jump-page="true"
      :max-items="5"
    />
  </template>
</template>

<script setup>
import { shallowReactive } from 'vue';

const sizes = ['sm', 'md', 'lg'];
const pager = shallowReactive({
  total: 306,
  pageIndex: 5,
  pageSize: 10,
  pageSizeOptions: [10, 20, 30, 40, 50],
});
</script>
```



### Pagination Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|page-size|`number`|10|Optional. Maximum number of items displayed per page|
|total|`number`|0|Optional. Total number of items displayed|
|page-size-options|`number[] `|10|Optional. Data source for the dropdown of maximum items per page,<br>four choices by default: 5, 10, 20, 50|
|page-size-direction|[PageSizeDirection](#pagesizedirection)|['bottom','top']|Optional. Sets the display direction of the items-per-page dropdown|
|page-index|`number`|1|Optional. Initial page number|
|max-items|`number`|10|Optional. Maximum number of buttons displayed in pagination|
|~~pre-link~~|`string`|--|`Deprecated since version 2.36.0. Use the preLink slot instead`|
|~~next-link~~|`string`|--|`Deprecated since version 2.36.0. Use the nextLink slot instead`|
|size|`'lg' \|'md' \|'sm'`|''|Optional. Size of the pagination component|
|can-jump-page|`boolean`|false|Optional. Whether to show the pagination input jump|
|can-change-page-size|`boolean`|false|Optional. Whether to show the dropdown for maximum items per page|
|can-view-total|`boolean`|false|Optional. Whether to show the total item count|
|total-item-text|`string`|'All items'|Optional. Text for the total items|
|go-to-text|`string`|'Go to'|Optional. Text for the total items|
|per-page-text `2.38.0`|`string`|'items/page, '|Optional. Text for the number of items per page|
|show-jump-button|`boolean`|false|Optional. Whether to show the jump button|
|show-true-page-index|`boolean`|false|Optional. Switch for displaying the current page number even when the page number exceeds the pagination range|
|lite|`boolean`|false|Optional. Whether to switch to lite mode|
|show-page-selector|`boolean`|true|Optional. Whether to show the page number dropdown in `lite mode`|
|have-config-menu|`boolean`|false|Optional. Whether to show the configuration in `lite mode`|
|auto-fix-page-index|`boolean`|true|Optional. Whether to automatically fix the page number when pageSize changes.<br>If `pageIndex` is handled in<br>the `pageSizeChange` event,<br>setting it to `false` is recommended|
|auto-hide|`boolean`|false|Optional. Whether to hide automatically.<br>When auto-hide is true,<br>and the minimum value of pageSizeOptions is greater than total,<br>pagination is not displayed|
|append-to-body|`boolean`|true|Optional. Whether to render the popup layer under body|

### Pagination Events

|Event Name|Type|Description|
|:---|:---|:---|
|page-index-change|`(pageIndex: number) => void`|Optional. Callback for page number change. Returns the current page number value|
|page-size-change|`(pageSize: number) => void`|Optional. Callback when the maximum number of items per page changes. Returns the current number of items displayed per page|

### Pagination Slots

|Event Name|Type|Description|
|:---|:---|:---|
|preLink|--|Icon displayed for the previous page button. Set to the left arrow icon by default|
|nextLink|--|Icon displayed for the next page button. Set to the right arrow icon by default|
|totalText `2.38.0`|--|Customize the content of the total items|

### Pagination Type Definitions

#### PageSizeDirection

```ts
type PageSizeDirection = 'bottom' | 'top' | 'left' | 'right';
```
