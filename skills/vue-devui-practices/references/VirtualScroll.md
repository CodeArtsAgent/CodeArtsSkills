# VirtualScroll Virtual Scrolling

Infinite scrolling of a virtual list

## Basic Usage

The `data` parameter is the data to be rendered, and the `item-height` parameter is the height occupied by each option. The container height can be specified on the component via `class` or `style`. Each option's DOM structure can be customized via the default slot. The height set by `item-height` must match the actual height of each option; otherwise, calculation errors may occur. The `scope` exposed by the slot is the data defined in the `data` parameter. **Virtual scrolling with non-fixed heights is not yet supported**.

```vue
<template>
  <d-input-number v-model="num" :min="0" :max="data.length - 1" />
  <d-button @click="onScrollTo">Scroll to</d-button>
  <d-virtual-scroll ref="virtualScrollRef" :data="data" :item-height="34">
    <template #default="scope">
      <div>Item {{ scope.value }}</div>
    </template>
  </d-virtual-scroll>
</template>

<script setup>
import { ref } from 'vue';

const virtualScrollRef = ref();
const num = ref(0);
const data = ref(Array.from({ length: 10000 }).map((_, index) => ({ value: index })));

const onScrollTo = () => {
  virtualScrollRef.value.scrollTo(num.value);
};
</script>
```

### VirtualScroll Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|data|`Array<Record<string, any>>`|[]|The data to be rendered|
|item-height|`number`|30|The actual height of each option|
|draggable `2.37.0`|`boolean \|DraggableOpt`|`false`|List dragging|

### VirtualScroll Events

|Event Name|Type|Description|
|:---|:---|:---|
|scroll|`Function(e: Event)`|Scroll event|
|load-more `2.37.0`|`Function()`|Lazy-load event|
|item-drag `2.37.0`|`(e: {element: any; newIndex: number; oldIndex: number}) => void`|Drag event|

### VirtualScroll Methods

|Method Name|Type|Description|
|:---|:---|:---|
|scrollTo|`(index: number) => void`|Scroll to the specified position; the parameter is the index|

### VirtualScroll Slots

|Slot Name|Type|Description|
|:---|:---|:---|
|default|`Record<string, any>`|Customize the structure of each option; exposes the data of the current option|

### DraggableOpt Drag Parameters

```ts
export interface DraggableOpt {
  /**
   * Animation duration, defaults to 200
   */
  animation?: number;
  /**
   * The class name of the chosen item, defaults to .dv-virtual-scroll__draggable-item--chosen
   */
  chosenClass?: string;
  /**
   * The class name of the ghost (dragged item), defaults to .dv-virtual-scroll__draggable-item--ghost
   */
  ghostClass?: string;
  /**
   * The class name of the handle; enabling the handle when set
   */
  handle?: string;
}
```
