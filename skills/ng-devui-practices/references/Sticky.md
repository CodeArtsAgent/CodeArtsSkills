# How to Use

Import in your module:

```ts
import { StickyModule } from "@avenueui/ng-devui/sticky";
```

```html
<div>
  <div>
    <d-sticky
      [view]="stickyView"
      [container]="demoDocViewerMain"
      [zIndex]="1000"
      (statusChange)="log($event)"
    >
      <div>
        This is the content of sticky. You can set content here.
      </div>
    </d-sticky>
  </div>
  <div>
    <div>
      <h3>Basic Info</h3>
      Display basic info here
      <div>
        <d-sticky [view]="stickyView">
          <div>
            <h4>Tips:</h4>
            Sticky will follow the scroll of screen.
          </div>
        </d-sticky>
      </div>
    </div>
    <div>
      <h3>Issue List</h3>
      Display issue list here
      <div>
        <d-sticky [view]="stickyView">
          <div>
            <h4>Tips:</h4>
            Sticky will follow the scroll of screen.
          </div>
        </d-sticky>
      </div>
    </div>
  </div>
</div>
```

```typescript
import { DOCUMENT } from "@angular/common";
import { Component, Inject, OnInit } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent implements OnInit {
  stickyView = {
    top: 160,
    bottom: 0,
  };
  demoDocViewerMain;

  constructor(@Inject(DOCUMENT) private doc: any) {}

  ngOnInit() {
    this.demoDocViewerMain = this.doc.querySelector(
      ".doc-viewer-container .main"
    );
  }

  log(...v) {
    console.log(...v);
  }
}
```

## d-sticky

This component allows its content to move with the visible area when the parent container or the specified container appears in the visible area, and to move out of the visible area following the parent container when the parent container or the specified container disappears from the visible area. If the parent container equals the viewport, the component will not disappear.

The content of the sticky component must have its own width and height; otherwise, the width and height may be incorrect when floating.

Currently only vertical following is supported.

**Note**: The parent container must have a height and must not collapse in height due to the component floating; otherwise, the component cannot follow the float.

**Note**: Because page scrolling is listened to, there should not be too many sticky elements on a single page, as this affects performance.

### d-sticky Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|zIndex|`number`|--|Optional. Specifies the z-index of the wrapper layer, used to control z-axis stacking when floating|[Basic Usage](demo#basic-usage)|
|container|`HTMLElement`|Parent container|Optional. The trigger container, which can differ from the parent container|[Basic Usage](demo#basic-usage)|
|view|`{top?:number,bottom?:number}`|{top:0,bottom:0}|Optional. Used to adjust the visible area, for example when there is a fixed header at the top. The value corresponds to the height of the obscured top or bottom area|[Basic Usage](demo#basic-usage)|
|scrollTarget|`HTMLElement`|document.documentElement|Optional. Sets the container in which scrolling occurs, usually the scrollbar container. It can be omitted when it is the scrollbar of the main page|[Change Scroll Container](demo#scroll-target)|

**Note**: If the container range is larger than scrollTarget, only the scrollTarget range takes effect.

### d-sticky Events

|Event|Type|Description|
|---|---|---|---|
|statusChange|[`EventEmitter<StickyStatus>`](#stickystatus)|Optional. Triggered when the status changes, with the changed status value as the value|[Basic Usage](demo#basic-usage)|

## Interfaces & Type Definitions

### StickyStatus

```ts
/**
 * normal: Indicates the normal state
 * follow: Indicates the state of being fixed to follow page scrolling
 * stay: Indicates the fixed following state during horizontal scrolling
 * remain: Indicates the state of being held up by the container and following it at the container bottom
 */
export type StickyStatus = "normal" | "follow" | "stay" | "remain";
```
