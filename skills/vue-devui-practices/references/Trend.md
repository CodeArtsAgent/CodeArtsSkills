# Trend

Displays the trend of data changes.

## Basic Usage

```vue
<template>
  <div>
    <d-trend trendValue="11%">123</d-trend>
    <d-trend trendValue="11%" trendSize="md" trendType="down">456</d-trend>
    <d-trend trendValue="0%" trendSize="md" trendType="equal">666</d-trend>
    <d-trend trendValue="11%" trendSize="lg">789</d-trend>
  </div>
</template>
```

### Trend Props

|Prop|Type|Default|Description|
|:---|:---|:---|:---|
|trendValue|`string`|--|Required, the trend value|
|showTrend|`boolean`|true|Optional, whether to show the trend|
|trendSize|`'sm' \| 'md' \| 'lg'`|'sm'|Optional, size of the trend number|
|trendType|`'up' \| 'down' \| 'equal'`|'up'|Optional, trend type; defaults to an upward trend arrow|
|trendPosition|`'right-top' \| 'right-bottom' \| 'bottom'`|'right-bottom'|Optional, position of the trend relative to the number; three positions are supported, defaulting to bottom-right|
|numberStyle|`Object`|--|Optional, pass-through for the number style|

### Trend Slots

|Slot|Description|
|:---|:---|
|default|Default slot, the displayed content|
|trendIcon|Custom popup content|
