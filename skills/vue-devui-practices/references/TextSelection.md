# TextSelection Text Selection Event

Triggers an event when text is selected with the mouse or when hovering over selected text. Supported in versions `2.37.0` and later.

## Basic Usage

```vue
<template>
  <div v-dTextSelection="{ callbackFunc }">
    <p>
      DevUI is an open-source front-end solution oriented to mid and back-end products of enterprises.
    </p>
    <p>
      DevUI is an open-source front-end solution oriented to mid and back-end products of enterprises.
    </p>
  </div>
</template>
<script setup>
import { ref } from 'vue';

const callbackFunc = (content, rectArr) => {
  console.log(content, rectArr);
};
</script>
```

### TextSelection Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|v-dTextSelection|`TextSelectionDirectiveProps`|--|Whether to enable text selection listening|

### TextSelection Type Definitions

```ts
export interface TextSelectionDirectiveProps {
  // Whether to call the method after text is selected
  emitAfterSelection?: boolean;
  // Trigger delay
  emitHoverSelection?: boolean;
  // Whether to call the method when hovering over selected text
  afterSelectionDelay?: number;
  // Trigger delay
  hoverSelectionDelay?: number;
  // Called after text is selected or when hovering again over the selected text; content is the currently selected text, rects is the array of coordinates of the selected range
  callbackFunc?: (content: string, rects: DOMRect[]) => void;
}
```
