# How to Use

Import in your module:

```ts
import { SplitterModule } from "@avenueui/ng-devui/splitter";
```



```html
<section>
  <d-splitter
    [orientation]="orientation"
    [splitBarSize]="splitBarSize"
  >
    <d-splitter-pane
      [size]="size"
      [minSize]="minSize"
      [maxSize]="maxSize"
      [collapsible]="true"
      (sizeChange)="sizeChange($event)"
      (collapsedChange)="collapsedChange($event)"
    >
      <div>
        <h2>Left</h2>
        <div>width: 30%, min-width: 20%</div>
      </div>
    </d-splitter-pane>
    <d-splitter-pane minSize="15%">
      <div>
        <h2>Right</h2>
        <div>Content</div>
      </div>
    </d-splitter-pane>
  </d-splitter>
</section>
```

```typescript
import { Component } from "@angular/core";
import { SplitterOrientation } from "@avenueui/ng-devui/splitter";

@Component({
  selector: "d-splitter-demo-basic",
  templateUrl: "./splitter-demo-basic.component.html",
})
export class SplitterDemoBasicComponent {
  // splitter input
  orientation: SplitterOrientation = "horizontal";
  splitBarSize = "2px";
  disabledBarSize = "1px";

  // splitter pane input
  size = "30%";
  minSize = "20%";
  maxSize = "60%";

  sizeChange(size) {
    console.log(size);
  }

  collapsedChange(event) {
    console.log(event);
  }
}
```

## d-splitter

### d-splitter Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|orientation|`'vertical'\|'horizontal'`|'horizontal'|Optional. Specifies the split direction. Options: 'vertical'\|'horizontal'|[Basic Usage](demo#basic-usage)|
|splitBarSize|`string`|'2px'|Optional. Size of the split bar. Default is 2px|[Basic Usage](demo#basic-usage)|
|disabledBarSize|`string`|'1px'|Optional. Takes effect when the pane is set to a non-resizable width|[Vertical Layout Usage](demo#vertical-layout)|
|showCollapseButton|`boolean`|true|Optional. Whether to display the collapse/expand button|[Collapse and Shrink to Show Menu](demo#shrink-show-menu)|

### d-splitter Instance Methods

Provides an active collapse/expand method toggleCollapsed(index: number), where index is the index of the expanded bar.

## d-splitter-pane

### d-splitter-pane Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|size|`string`|--|Optional. Specifies the pane width. Set a pixel value or a percentage|[Basic Usage](demo#basic-usage)|
|minSize|`string`|--|Optional. Specifies the minimum pane width. Set a pixel value or a percentage|[Basic Usage](demo#basic-usage)|
|maxSize|`string`|--|Optional. Specifies the maximum pane width. Set a pixel value or a percentage|[Basic Usage](demo#basic-usage)|
|resizable|`boolean`|true|Optional. Specifies whether the pane is resizable. Affects adjacent panes|[Vertical Layout Usage](demo#vertical-layout)|
|collapsible|`boolean`|false|Optional. Specifies whether the pane can be collapsed|[Basic Usage](demo#basic-usage)|
|collapsed|`boolean`|false|Optional. Specifies whether the pane is collapsed on initialization. Used with `collapsible`|[Vertical Layout Usage](demo#vertical-layout)|
|collapseDirection|`'before'\|'after'\|'both'`|'both'|Optional. Specifies the collapse direction of non-edge panes. Used with `collapsible`|[Specify Collapse Direction](demo#certain-unfold-direction)|
|shrink|`boolean`|false|Optional. Whether to shrink the pane width instead of collapsing it after the pane is collapsed|[Collapse and Shrink to Show Menu](demo#shrink-show-menu)|
|shrinkWidth|`number`|36|Optional. Width of the shrunk pane after collapsing (unit: px)|[Collapse and Shrink to Show Menu](demo#shrink-show-menu)|

## d-splitter-pane Events

|Event|Type|Description|
|---|---|---|---|
|sizeChange|`EventEmitter<string>`|On size change, returns the changed value, a pixel value or a percentage|[Basic Usage](demo#basic-usage)|
|collapsedChange|`EventEmitter<boolean>`|On collapse and expand, returns whether the current pane is collapsed|[Basic Usage](demo#basic-usage)|
|shrinkStatusChange|`EventEmitter<boolean>`|On shrink and expand, returns whether the current pane is shrunk|[Collapse and Shrink to Show Menu](demo#shrink-show-menu)|
