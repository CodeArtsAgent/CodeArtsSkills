# Dropdown Dropdown Menu

A component that pops up a list when pressed.

## Basic Usage

Define the trigger element in the component's default slot, and define the menu in the `menu` slot. By default, the menu is expanded by clicking the trigger element.

```vue
<template>
  <d-dropdown :position="position" place-strategy="no-space">
    <d-button>Click Me</d-button>
    <template #menu>
      <ul>
        <li>Item 1</li>
        <li>Item 2</li>
        <li>Item 3</li>
        <li>Item 4</li>
      </ul>
    </template>
  </d-dropdown>
</template>

<script setup>
import { ref } from 'vue';
const position = ref(['bottom-start', 'top-start'])
</script>
```

### Dropdown Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|visible|`boolean`|false|Optional. Explicitly specifies whether the dropdown is open|
|trigger|`'click' \|'hover' \|'manually'`|click|Optional. The dropdown trigger mode; click means click, hover means hover, manually means fully manual control|
|close-scope|`'all' \|'blank' \|'none'`|all|Optional. The click-to-close area; blank closes when clicking a blank area outside the menu, all closes when clicking inside or outside the menu, none closes only through the trigger element|
|position|[Placement[]](#placement)|['bottom']|Optional. Expand position. If the position contains `start` or `end`, the alignment must be set via the `align` parameter|
|align|`start \|end \|null`|null|Optional. Alignment; defaults to center alignment. If `start` alignment is specified and the `start` position cannot fit, it is automatically adjusted to `end` alignment|
|offset|`number` \|[OffsetOptions](#offsetoptions)|8|Optional. Specifies the spacing from the trigger element|
|shift-offset|`number`|--|Optional. When this parameter is set, the edge-snapping feature is enabled; when the specified position cannot fit, the nearest view boundary is chosen for alignment, and this parameter sets the offset relative to the view boundary|
|close-on-mouse-leave-menu|`boolean`|false|Optional. Whether to close the menu when the mouse leaves the menu after entering it|
|show-animation|`boolean`|true|Optional. Controls whether to show the animation|
|overlay-class|`string`|--|Optional. Customize the overlay style|
|destroy-on-hide|`boolean`|true|Optional. Whether to destroy the dropdown when it is closed|
|append-to-body|`boolean`|true|Optional. Whether to render the popup layer under body|
|append-to-body-scroll-strategy|`'close' \|'reposition'`|'reposition'|Optional. The strategy for handling the popup panel when scrolling; the default strategy follows the host to move; the `close` strategy closes the panel when scrolling|
|place-strategy|`'most-space' \|'no-space'`|'most-space'|Optional. The popup layer rendering strategy. If the `no-space` strategy is chosen, when the position cannot fit, the position is automatically chosen according to the positions configured in the `position` parameter, with the first item in the array having the highest priority|
|before-close|`(done: () => void) => void`|--|Optional. Callback before the menu closes; calling the done function closes the menu|
|mouse-enter-delay|`number`|0|Optional. Only when `trigger` is `hover`, the delay before showing the dropdown panel after the mouse enters, in ms|

### Dropdown Events

|Event Name|Callback Parameter|Description|
|:---|:---|:---|
|toggle|`Function(status: boolean)`|The boolean value of the component collapsing and expanding; true means it is about to expand, false means it is about to close|

### Dropdown Methods

|Method Name|Type|Description|
|:---|:---|:---|
|updatePosition|`() => void`|Update the dropdown position so that it follows the trigger element|
|toggleVisible|`(status?: boolean) => void`|Toggle the dropdown's expanded state; the expanded state can be specified via the status parameter|

### Dropdown Slots

|Slot Name|Description|
|:---|:---|
|default|The trigger element when the menu is open|
|menu|The content of the dropdown menu|

### DropdownMenu Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|origin|`HTMLElement`|--|Required. The associated element of the DropdownMenu must be specified|
|v-model|`boolean`|false|Required. Specifies whether the DropdownMenu is open|
|position|[Placement[]](#placement)|['bottom']|Optional. Expand position. If the position contains `start` or `end`, the alignment must be set via the `align` parameter|
|align|`start \|end \|null`|null|Optional. Alignment; defaults to center alignment. If `start` alignment is specified and the `start` position cannot fit, it is automatically adjusted to `end` alignment|
|offset|`number` \|[OffsetOptions](#offsetoptions)|4|Optional. Specifies the spacing from the trigger element|
|close-outside|`() => boolean`|() => true|Optional. Callback function for clicking the outside area; defaults to returning true, and the DropdownMenu closes when the outside area is clicked|
|show-animation|`boolean`|true|Optional. Controls whether to show the animation|
|overlay-class|`string`|--|Optional. Customize the overlay style|

### Dropdown Type Definitions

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

#### OffsetOptions

```ts
type OffsetOptions = { mainAxis?: number; crossAxis?: number };
```
