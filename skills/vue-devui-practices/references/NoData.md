# NoData Empty Data

Placeholder display for empty data.

### Small Size

```vue
<template>
  <dp-nodata message="No data found" size="sm"></dp-nodata>
</template>
```

### NoData Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|size|`'lg' \|'sm'`|'lg'|Optional. Size of the no-data image|
|message|`string`|''|Optional. Content of the message|
|vertical-center|`boolean`|false|Optional. Whether to center vertically based on the parent container|

### NoData Slots

|Slot Name|Description|Parameters|
|:---|:---|:---|
|default|Custom message content|`-`|
