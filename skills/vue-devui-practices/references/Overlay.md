# Overlay Overlay Layer

The overlay layer is a base component used to build components independent of the current page layout.

## Fixed Overlay

```vue
<template>
  <d-button @click="visible = !visible">Show fixed overlay</d-button>
  <d-fixed-overlay v-model="visible">
    <div>Hello DevUI!</div>
  </d-fixed-overlay>
</template>
<script setup>
import { ref } from 'vue';
const visible = ref(false);
</script>
```

### Flexible Overlay

  Follows the origin element as it moves, and automatically adjusts according to the candidate positions specified by the `position` parameter when it encounters a boundary.

```vue
<template>
  <div>
    <div ref="origin">origin</div>
    <br />
    <d-button @click="visible = !visible">{{ title }}</d-button>
    <d-flexible-overlay v-model="visible" :origin="origin" :position="position" show-arrow>Hello DevUI!</d-flexible-overlay>
  </div>
</template>
<script setup>
import { ref, computed } from 'vue';

const origin = ref();
const visible = ref(false);
const position = ref(['top', 'right']);
const title = computed(() => (visible.value ? 'Hide' : 'Show'));
</script>
```

### FixedOverlay Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|`boolean`|false|Optional. Whether the overlay layer is visible|
|lock-scroll|`boolean`|true|Optional. Whether to lock background scrolling|
|close-on-click-overlay|`boolean`|true|Optional. Whether clicking the overlay layer closes it|

### FlexibleOverlay Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|`boolean`|false|Optional. Controls whether it is displayed|
|origin|`HTMLElement`|--|Required. You must specify the origin element for the overlay layer to be connected to it|
|position|[Placement[]](#placement)|['bottom']|Optional. Specifies the display position|
|align|`start \|end \|center`|center|Optional. Specifies the alignment. Center-aligned by default|
|offset|`number`|8|Optional. Specifies the spacing from the origin element|
|show-arrow|`boolean`|false|Optional. Whether to show the arrow|
|append-to-body-scroll-strategy|[AppendToBodyScrollStrategy](#appendtobodyscrollstrategy)|'reposition'|Optional. Strategy for handling the popup panel on scroll. The default strategy moves along with the host; the `close` strategy closes the panel on scroll|
|fit-origin-width|`boolean`|false|Optional. Whether the width matches the host element|
|auto-update-position|`boolean`|false|Optional. Whether to automatically update the position when the width or height of the FlexibleOverlay changes|
|place-strategy|`'most-space' \|'no-space'`|'most-space'|Optional. Rendering strategy of the FlexibleOverlay. When `no-space` is used, if there is not enough space, it automatically selects according to the positions configured by the `position` parameter, with the first item in the array having the highest priority|

### FlexibleOverlay Methods

|Method Name|Type|Description|
|:---|:---|:---|
|updatePosition|`() => void`|Updates the position of the FlexibleOverlay so that it follows alongside the trigger element|

### Type Definitions

#### Placement

```ts
type Placement =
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
