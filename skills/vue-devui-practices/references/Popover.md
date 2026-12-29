# Popover Tooltip

A simple text tooltip bubble.

#### How to Use

## Basic Usage

When the Popover pops up, it positions itself based on the content of the `default` slot.

```vue
<template>
  <div>
    <d-popover content="default">
      <d-button>default</d-button>
    </d-popover>
    <d-popover content="info!" pop-type="info" :position="['top']">
      <d-button variant="solid">info</d-button>
    </d-popover>
    <d-popover content="error!" pop-type="error" :position="['left']">
      <d-button variant="solid" color="danger">error</d-button>
    </d-popover>
    <d-popover content="success!" pop-type="success" :position="['right']">
      <d-button>success</d-button>
    </d-popover>
    <d-popover content="warning!" pop-type="warning">
      <d-button>warning</d-button>
    </d-popover>
    <d-popover content="no-animation!" :show-animation="false">
      <d-button>no-animation</d-button>
    </d-popover>
    <d-popover content="disabled" disabled>
      <d-button>disabled</d-button>
    </d-popover>
  </div>
</template>
```



### Popover Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|content|`string`|-|Optional. Content displayed in the popup|
|is-open|`boolean`|false|Optional. Manually controls the popup state|
|trigger|[TriggerType](#triggertype)|click|Optional. Popup trigger method|
|pop-type|[PopType](#poptype)|default|Optional. Popup type. Styles differ|
|position|[Placement[]](#placement)|['bottom']|Optional. Controls the direction in which the popup appears|
|align|`start \|end \|null`|null|Optional. Alignment. Center-aligned by default. If `start` alignment is specified and there is not enough space at the `start` position, it automatically switches to `end` alignment|
|offset|`number` \|[OffsetOptions](#offsetoptions)|8|Optional. Specifies the offset distance relative to the trigger element|
|show-animation|`boolean`|true|Optional. Whether to show the animation|
|mouse-enter-delay|`number`|150|Optional. Only when trigger is hover. Sets how long after the mouse enters before the Popover is shown, in `ms`|
|mouse-leave-delay|`number`|100|Optional. Only when trigger is hover. Sets how long after the mouse leaves before the popover is hidden, in `ms`|
|disabled|`boolean`|false|Optional. Whether the Popover is available|
|auto-update-position|`boolean`|false|Optional. Whether to automatically update the position of the tooltip when its width or height changes|
|place-strategy|`'most-space' \|'no-space'`|'no-space'|Optional. Popup layer rendering strategy. When `no-space` is used, if there is not enough space, it automatically selects according to the positions configured by the `position` parameter, with the first item in the array having the highest priority|
|scroll-element|`HTMLElement \|'auto'`|auto|Optional. Actively passes in the scroll element to determine whether it exceeds the visible area. By default, it automatically looks upward for elements with overflow: auto \|overlay \|hidden as the scroll element|
|pop-max-width|`number`|--|Optional. Maximum width of the popup|
|append-to-body|`boolean`|true|Optional. Whether to render the popup layer under body|

### Popover Slots

|Name|Description|
|:---|:---|
|default|Content of the element that triggers the Popover display|
|content|Custom popup content|

### Popover Events

|Name|Type|Description|
|:---|:---|:---|
|show|-|Event triggered after the Popover is shown|
|hide|-|Event triggered after the Popover is hidden|

### Popover Type Definitions

#### TriggerType

```ts
type TriggerType = 'click' | 'hover' | 'manually';
```

#### PopType

```ts
type PopType = 'success' | 'error' | 'warning' | 'info' | 'default';
```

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
