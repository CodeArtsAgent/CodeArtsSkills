# Drawer

A floating panel component that slides out from the edge of the screen.

## Basic Usage

Slides out from the right by default, with a width of `780`.

```vue
<template>
  <d-button variant="solid" color="primary" @click="showDrawer">Click Me</d-button>
  <d-drawer v-model="visible" width="780">
    <div class="drawer-title">
      <div class="drawer-name">{{ $t('rag.home.operationLog') }}</div>
      <d-icon name="icon-close" operable @click="visible = false" style="margin-left: auto" />
    </div>
    <div class="drawer-content"></div>
  </d-drawer>
</template>

<script setup>
import { ref } from 'vue';

const visible = ref(false);
const showDrawer = () => (visible.value = true);
</script>
<style>
.drawer-title {
  display: flex;
  align-items: center;
  height: 64px;
  padding: 20px;
  box-sizing: border-box;
}
.drawer-name {
  font-size: 16px;
  font-weight: bold;
}
</style>
```

### Drawer Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|v-model|`Boolean`|`false`|Optional, sets whether the drawer is visible|
|position|`String`|`right`|Optional, the position where the drawer appears, 'left' or 'right'|
|show-overlay|`Boolean`|`true`|Optional, whether to show the mask layer|
|lock-scroll|`Boolean`|`true`|Optional, whether to lock scrolling|
|z-index|`Number`|`1040`|Optional, sets the z-index value of the drawer|
|width|`Number \|String`|300|Optional, sets the drawer width; the numeric type defaults to pixels, and the string type is also supported|
|esc-key-closeable|`Boolean`|`true`|Optional, sets whether the drawer layer can be closed with the esc key|
|close-on-click-overlay|`Boolean`|`true`|Optional, sets whether the drawer layer can be closed by clicking the background|
|close-on-click-outside|`boolean`|true|Optional, whether to close the drawer by clicking the blank area outside the drawer|
|before-close|`(done) => void`|-|Optional, callback before closing the dialog; call done to close the drawer|
|append-to-body|`boolean`|true|Optional, whether to render the drawer in the body layer|
|resizable|`boolean`|false|Optional, whether the drawer width can be adjusted dynamically|

### Drawer Events

|Event|Type|Description|
|---|---|---|
|open|`-`|Triggered when the drawer opens|
|close|`-`|Triggered when the drawer closes|
|resize-start|`Function(e: MouseEvent)`|Event triggered when dragging starts while the width can be adjusted dynamically|
|resizing|`Function(e: MouseEvent)`|Event triggered during dragging while the width can be adjusted dynamically|
|resize-end|`Function(e: MouseEvent)`|Event triggered when dragging ends while the width can be adjusted dynamically|

### Drawer Slots

|Name|Type|Description|
|---|---|---|
|default|Default|Drawer content|

## Best Practices

- The default width should be set to 780
