# Tooltip

A text tooltip component.

## Basic Usage

  By default, the tooltip is displayed above the trigger element; use `position` to change the display position; `content` sets the tooltip text; `show-animation` controls whether animation is enabled; `disabled` controls whether the tooltip is available; `enterable` controls whether the mouse can enter the tooltip.

```vue
<template>
  <div>
    <d-tooltip content="I am a HTML Element!">
      <d-button>top</d-button>
    </d-tooltip>
    <d-tooltip content="very very very very very very very very very very very very very very very very long" :max-width="300">
      <d-button>Set max width</d-button>
    </d-tooltip>
  </div>
</template>

<script setup>
import { ref } from 'vue';
const message = ref('Upload a file in sh,js,ts,java,css,html,xml.aql,rb,py,php,c,cpp,txt format.');
</script>
```

### Tooltip Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|---|---|
|content|`string`|--|Optional, the Tooltip content|
|position|[BasePlacement \|BasePlacement[]](#baseplacement)|top|Optional, the Tooltip display position|
|show-animation|`boolean`|true|Optional, whether to show animation|
|mouse-enter-delay|`number`|150|Optional, how long to delay before showing the Tooltip after the mouse enters, in ms|
|mouse-leave-delay|`number`|100|Optional, how long to delay before hiding the Tooltip after the mouse leaves, in ms|
|disabled|`boolean`|false|Optional, whether the Tooltip is available|
|enterable|`boolean`|true|Optional, whether the mouse can enter the tooltip|
|hide-after|`number`|0|Optional, the delay before the tooltip automatically hides after appearing, in ms|
|place-strategy|`'most-space' \|'no-space'`|'most-space'|Optional, the popup layer rendering strategy; with the `no-space` strategy, when the position does not fit, the position is selected automatically according to the positions configured in the `position` parameter|
|scroll-element|`HTMLElement \|'auto'`|auto|Optional, explicitly pass the scroll element, used to determine whether the boundary of the visible area is exceeded; by default, it automatically searches upward for the element whose style sets overflow:auto \|overlay \|hidden as the scroll element|
|overlay-class|`string`|--|Optional, customizes the overlay style|
|append-to-body|`boolean`|true|Optional, whether to render the popup layer under the body|
|max-width|`string \|number`|-|Optional, the maximum width|

### Tooltip Slots

|Slot Name|Description|
|:---|:---|
|default|Default slot, sets the trigger element|
|content|Custom popup content|

### Tooltip Type Definitions

#### BasePlacement

```ts
type BasePlacement = 'top' | 'right' | 'bottom' | 'left';
```
