# Statistic Statistic Numbers

Displays statistic values.

## Basic Usage

  Set the value to display via the `value` property.

```vue
<template>
  <d-statistic :value="1000000"></d-statistic>
</template>
```

### d-statistic Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|value|`Number`|`-`|Required, the value|
|prefix|`String`|`-`|Optional, the prefix|
|suffix|`String`|`-`|Optional, the suffix|
|hide|`Boolean`|`false`|Optional, hide the number|

### d-statistic Slots

|Name|Description|Parameter|
|---|---|---|
|prefix|Customize the display prefix of the value|`-`|
|suffix|Customize the display suffix of the value|`-`|
