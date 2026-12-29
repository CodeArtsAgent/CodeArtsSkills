# Badge

The circular badge number in the top-right corner of an icon.

## Basic Badge

Basic badge demo. When there is a wrapped element, the badge and the number are displayed in the top-right corner.

```vue
<template>
  <d-badge :count="6" status="danger">Unread messages</d-badge>
  <d-badge :count="100" status="info">Unread messages</d-badge>
</template>
```

### Badge Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|count|`number`|--|Optional. Sets the number displayed in the basic badge and the count badge.|
|max-count|`number`|99|Optional. Sets the maximum number that can be displayed in the basic badge and the count badge. When count > `max-count`, `max-count+` is displayed.|
|show-dot|`boolean`|false|Optional. When true, it is a dot badge (with wrapper) or a status badge (without wrapper); when false, it is a basic badge (with wrapper) or a count badge (without wrapper).|
|status|`'danger' \| 'warning' \| 'waiting' \| 'success' \| 'info' \| 'common'`|'info'|Optional. Status color.|
|position|`'top-left' \| 'top-right' \| 'bottom-left' \| 'bottom-right'`|'top-right'|Optional. Badge position.|
|bg-color|`string`|--|Optional. Custom badge color. In this case, the badge status color set by the status parameter no longer takes effect.|
|text-color|`string`|--|Optional. Custom badge text color.|
|offset|`[number, number]`|--|Optional. Badge position offset when there is a wrapper, in the format [x,y], in px. x is the offset relative to right or left, and y is the offset relative to top or bottom.|
|hidden|`boolean`|false|Optional. Whether to display the badge.|
