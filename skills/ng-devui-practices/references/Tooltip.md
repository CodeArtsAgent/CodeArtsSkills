# How to Use

Import in your module:

```ts
import { TooltipModule } from "@avenueui/ng-devui/tooltip";
```

```html
<d-button
  dTooltip
  bsStyle="common"
  [content]="'I am a HTML Element!'"
  [position]="'left'"
>
  left
</d-button>
<d-button dTooltip bsStyle="common" [content]="'I am a HTML Element!'">
  top
</d-button>
<d-button dTooltip bsStyle="common" [content]="message" [position]="'bottom'">
  bottom
</d-button>
<d-button dTooltip bsStyle="common" [content]="message" [position]="'right'">
  right
</d-button>
<d-button
  dTooltip
  bsStyle="common"
  [content]="'No Animation'"
  [showAnimation]="false"
>
  No Animation
</d-button>
```

```typescript
import { Component, OnInit } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  message =
    "Upload a file in sh,js,ts,java,css,html,xml.aql,rb,py,php,c,cpp,txt format.";
  position: "left";
}
```

## dTooltip

### dTooltip Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|content|`string\|DOMString`|--|<font color="red"> The DOMString type carries an XSS injection risk and will be deprecated soon. Consumers must protect themselves according to their own scenarios.</font> Required. Content displayed by the tooltip|[Basic Usage](demo#basic-usage)|
|position|[`PositionType`](#positiontype) `\|PositionType[]`|['top', 'right', 'bottom', 'left']|Optional. Position where the tooltip is displayed|[Basic Usage](demo#basic-usage)|
|showAnimation|`boolean`|true|Optional. Whether to display the slide-out animation|[Basic Usage](demo#basic-usage)|✔|
|~~showAnimate~~|`boolean`|true|Optional. Whether to display the animation (`Deprecated, please use showAnimation`)|[Basic Usage](demo#basic-usage)|
|mouseEnterDelay|`number`|150|Optional. Delay in `ms` before the Tooltip is displayed after the mouse enters|[Delayed Trigger](demo#delay-trigger)|
|mouseLeaveDelay|`number`|100|Optional. Delay in `ms` before the Tooltip is hidden after the mouse leaves|[Delayed Trigger](demo#delay-trigger)|

## Interfaces & Type Definitions

### PositionType

```ts
export type PositionType = "left" | "right" | "top" | "bottom";
```
