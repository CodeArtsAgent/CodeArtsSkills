# Button

A button is used to start an instant operation.

Set the button variant via `variant`. Currently three variants are supported: `solid`, `outline`, and `text`. The default is `outline`.

```vue
<template>
  <div>
    <d-button variant="solid">Solid Button</d-button>
    <d-button variant="text">Text Button</d-button>
  </div>
</template>
```

## Button Group

Place multiple buttons as a group into a button group container, mixed with dropdown menus.

```vue
<template>
  <div>
    <d-button-group>
      <d-dropdown fit-origin-width :position="position" place-strategy="no-space">
        <d-button variant="solid">Button Name</d-button>
        <template #menu>
          <d-list>
            <d-list-item>Item 1</d-list-item>
            <d-list-item>Item 2</d-list-item>
          </d-list>
        </template>
      </d-dropdown>
      <d-button icon="icon-select-arrow" variant="solid"></d-button>
    </d-button-group>
  </div>
</template>
<script setup>
import { ref } from 'vue';

const position = ref(['bottom', 'top']);
</script>
```

### Button Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|variant|`'solid' \|'outline' \|'text'`|'outline'|Optional. Button variant.|
|color|`'primary' \|'secondary' \|'danger'`|'secondary'|Optional. Button theme.|
|size|`'lg' \|'md' \|'sm' \|'xs'`|'md'|Optional. Button size.|
|icon|`string`|--|Optional. Custom button icon.|
|shape|`'circle' \|'round'`|--|Optional. Button shape (circle/rounded).|
|disabled|`boolean`|false|Optional. Whether to disable the button.|
|loading|`boolean`|false|Optional. Sets the loading state.|

### Button Events

|Event|Type|Description|
|:---|:---|:---|
|click|`(e: MouseEvent) => void`|Event fired on click.|

### Button Slots

|Slot|Type|Description|
|:---|:---|:---|
|default|--|Content displayed in the button.|

### Button Methods

|Method|Type|Description|
|:---|:---|:---|
|blur|`() => void`|Removes focus from the button.|

### ButtonGroup Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|size|`'lg' \|'md' \|'sm' \|'xs'`|'md'|Optional. Button group size.|

## Best Practices

- When there are multiple buttons in a row, there is only one primary button.
- Buttons usually use the default size.
- Distinguish "icon buttons" from "buttons"; "icon buttons" use the Icon component.
- When using the Button component, if an icon is needed you must use the icon property, e.g. the create button `<d-button icon="add"></d-button>`.
