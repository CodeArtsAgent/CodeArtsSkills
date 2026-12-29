# How to Use

Import it in your module:

```ts
import { PopoverModule } from "@avenueui/ng-devui/popover";
```

```html
<d-icon
  dPopover
  [content]="'content'"
  [position]="['top', 'right', 'bottom', 'left']"
  [controlled]="true"
  trigger="hover"
>
</d-icon>
```

## dPopover

### dPopover Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|content|`string\|TemplateRef`|--|Required, the display content or template reference of the popover|
|visible|`boolean`|false|Optional, the initial popup state of the popover|
|trigger|`'hover'\|'click'`|'click'|Optional, popover trigger method|
|controlled|`boolean`|false|Optional, whether to trigger the popover via the `trigger` method|
|position|[`PositionType`](#positiontype) `\|PositionType[]`|['top', 'right', 'bottom', 'left']|Optional, the content popup direction. If an array is passed, a direction is adaptively selected according to the order of the array.|
|offsetX|`number`|0|Optional, a custom offset in the X direction on top of the position calculated by position|
|offsetY|`number`|0|Optional, a custom offset in the Y direction on top of the position calculated by position|
|popType|`'success' \|'error' \|'warning' \|'info' \|'default'`|'default'|Optional, popover type; styles differ|
|popMaxWidth|`number`|--|Optional, limits the maximum width of the popover (`px`)|
|showAnimation|`boolean`|true|Optional, whether to show animation|
|appendToBody|`boolean`|true|Optional, defaults to true. Only when the outer width/height of the element to which the popover is bound is insufficient and overflow is hidden, will the popover's popup not be hidden together with it.|
|zIndex|`number`|1060|Optional, z-index value, used to manually control the layer height|
|scrollElement|`Element`|window|Optional, defaults to `window` here. A value is needed only when the page scrolling is not on `window` and the `appendToBody` property is `true`|
|mouseEnterDelay|`number`|150|Optional, only needed when trigger is hover; sets the delay before showing the Popover after the mouse enters, in `ms`|
|mouseLeaveDelay|`number`|100|Optional, only needed when trigger is hover; sets the delay before hiding the popover after the mouse leaves, in `ms`|
|popoverStyle|`{[klass:string]:any;}`|--|Optional, set when the popup layer style needs to change; the arrow applies the same background color|
|autoHideCoefficient|`number`|0|Optional, indicates the percentage by which the popup exceeds the boundary of the set scrollELement container before it is automatically hidden; values less than 0 will not trigger auto-hide|

## Interfaces & Type Definitions

### PositionType

```ts
export type PositionType =
  | "left"
  | "right"
  | "top"
  | "bottom"
  | "bottom-left"
  | "bottom-right"
  | "top-left"
  | "top-right"
  | "left-top"
  | "left-bottom"
  | "right-top"
  | "right-bottom";
```

## Best Practices

- Usually used together with Icon and a disabled Button
- trigger is usually hover, and controlled is true
