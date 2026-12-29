# Splitter Splitter

Page splitter.

## Basic Usage

```vue
<template>
  <d-splitter orientation="horizontal" splitBarSize="2px">
    <template v-slot:DSplitterPane>
      <d-splitter-pane
        collapseDirection="before"
        size="30%"
        minSize="20%"
        :collapsible="true"
        @sizeChange="sizeChange"
        @resizeStart="onResizeStart"
        @resizing="onResizing"
        @resizeEnd="onResizeEnd"
        @collapsedChange="collapsedChange"
      >
        <div>
          <h2>Left</h2>
          <div>width: 30%, min-width: 20%</div>
        </div>
      </d-splitter-pane>
      <d-splitter-pane minSize="15%">
        <div>
          <h2>Right</h2>
        </div>
      </d-splitter-pane>
    </template>
  </d-splitter>
</template>
<script setup>
import { ref } from 'vue';

const onResizeStart = () => {
  console.log('resize start');
};
const onResizing = () => {
  console.log('resizing');
};
const onResizeEnd = () => {
  console.log('resize end');
};
const sizeChange = size => {
  console.log(size);
};
const collapsedChange = event => {
  console.log(event);
};
</script>
```

### Splitter Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|orientation|`'vertical' \| 'horizontal'`|'horizontal'|Optional, specifies the Splitter split direction|
|split-bar-size|`string`|'2px'|Optional, the size of the split bar, 2px by default|
|disabled-bar-size|`string`|'1px'|Optional, takes effect when the pane is set to a non-resizable width|
|show-collapse-button|`boolean`|true|Optional, whether to display the collapse/expand button|

### SplitterPane Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|size|`string`|--|Optional, specifies the pane width, set as a pixel value or percentage|
|min-size|`string`|--|Optional, specifies the minimum pane width, set as a pixel value or percentage|
|max-size|`string`|--|Optional, specifies the maximum pane width, set as a pixel value or percentage|
|resizable|`boolean`|true|Optional, specifies whether the pane can be resized, which affects the adjacent pane|
|collapsible|`boolean`|false|Optional, specifies whether the pane can be collapsed|
|collapsed|`boolean`|false|Optional, specifies whether the pane is collapsed initially, used with `collapsible`|
|collapse-direction|`'before' \| 'after' \| 'both'`|'both'|Optional, specifies the collapse direction of a non-edge pane, used with `collapsible`|

### SplitterPane Events

|Event|Type|Description|
|:---|:---|:---|
|resize-start|`() => void`|Event triggered when dragging starts|
|resizing|`() => void`|Event triggered during dragging|
|resize-end|`() => void`|Event triggered when dragging ends|
|size-change|`(size: string) => void`|When the size changes, returns the changed value, a pixel value or percentage|
|collapsed-change|`(collapsed: boolean>) => void`|When collapsing and expanding, returns whether the current pane is collapsed|

### SplitterPane Methods

|Method Name|Type|Description|
|:---|:---|:---|
|updateCollapsed|`(status?: boolean) => void`|Updates the collapse state of the panel; the expand/collapse state can be specified via the `status` parameter; `2.42.0` supports the `status` parameter|
