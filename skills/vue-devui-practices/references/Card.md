# Card

A generic card container.

## Basic Usage

The `header` slot is used to set the card title, and the `default` slot is used to set the card content.

```vue
<template>
  <d-card>
    <d-card-header>
      <div>DEVUI Title</div>
    </d-card-header>
    <d-card-content>
      <span>This is the description</span>
    </d-card-content>
  </d-card>
</template>
```

### d-card Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|size|`String`|`'default'`|Optional. Size 'default' \|'smalll'|
|background|`String`|`'#fff'`|Optional. Background.|
|width|`String`|`'350px'`|Optional. Width.|
|hoverable|`Boolean`|`false`|Optional. Hover animation.|
|round|`Boolean`|`true`|Optional. Whether to use rounded corners.|

### d-card-header/d-card-content/d-card-actions Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|alignment|`String`|`'flex-start'`|Optional. Alignment.|

## Best Practices

- If the page contains complex placeholder images that require image slices, first use an img of the same size as a placeholder. For example, for a 24px placeholder image, use `https://dummyimage.com/24x24`.
