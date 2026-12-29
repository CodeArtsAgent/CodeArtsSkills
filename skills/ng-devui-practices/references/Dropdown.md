# How to Use

Import it in the module:

```typescript
import { DropDownModule } from "@avenueui/ng-devui/dropdown";
```

```html
<div dDropDown (toggleEvent)="onToggle($event)">
  <d-icon
    dDropDownToggle
    [icon]="'icon-chevron-down-2'"
    [operable]="true"
    [rotate]="rotateDegrees"
  >
    <span iconPrefix>more</span>
  </d-icon>
  <ul dDropDownMenu>
    <li>
      <input
        type="text"
        placeholder="input box"
      />
      <div class="icon-in-search">
        <i class="icon icon-search"></i>
      </div>
    </li>
    <li>
      <a
        dDropDownMenuItem
        [disabled]="true"
        (click)="showClickEvent($event)"
        >Disabled Option</a
      >
    </li>
    <li>
      <a dDropDownMenuItem>New</a>
    </li>
    <li>
      <a dDropDownMenuItem>Delete</a>
    </li>
    <li>
      <a dDropDownMenuItem>Item 1</a>
    </li>
    <li>
      <a dDropDownMenuItem (click)="showClickEvent($event)">Item 2</a>
    </li>
    <li>
      <a dDropDownMenuItem>Item 3</a>
    </li>
    <li>
      <a dDropDownMenuItem>Item 4</a>
    </li>
  </ul>
</div>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-demo-dropdown-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  rotateDegrees = 0;

  onToggle(event) {
    console.log(event);
    this.rotateDegrees = event ? 180 : 0;
  }

  showClickEvent(event) {
    console.log(event);
  }
}
```

## dDropDown

Use the specified local variable #dropdown="d-dropdown"

### dDropDown Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|isOpen|`boolean`|false|Optional. Can explicitly specify whether the dropdown is open|
|disabled|`boolean`|false|Optional. Set to true to disable the dropdown|
|trigger|`'click' \|'hover'\|'manually'`|<span style="white-space:nowrap">'click'</span>|Optional. The dropdown trigger method: click for clicking, hover for hovering (also includes clicking), manually for fully manual control|
|closeScope|`'all' \|'blank'\|'none'`|'all'|Optional. The click area for closing. blank means close only when clicking blank space outside the menu, all means close when clicking both inside and outside the menu, none means never close inside or outside the menu and only the dropdown button can close it|
|closeOnMouseLeaveMenu|`boolean`|false|Optional. Whether to close the menu when leaving it after entering|
|showAnimation|`boolean`|true|Optional. Whether to enable animation|

### dDropDown Events

|Event|Type|Description|
|---|---|---|
|toggleEvent|`EventEmitter<boolean>`|A boolean of whether the dropdown menu is expanded or collapsed; true means it is about to expand, false means it is about to close|

## appendToBody (Auxiliary Directive Component, Used Together with dDropDown)

When this directive is used together with dDropDown, dDropDownMenu is appended to body, which prevents the dropdown from being obscured within a scroll bar.

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|alignOrigin|`ElementRef`|--|Optional. Specifies the target used for alignment|[Set Expand Position Handling](demo#when-using-appendtobody)|
|appendToBodyDirections|`Array<`[`AppendToBodyDirection`](#appendtobodydirection)<br>`\|`[`ConnectedPosition`](#connectedposition)`>`|['rightDown', 'leftDown', 'rightUp', 'leftUp']|Optional. The direction array prefers the positions nearer the front of the array|[Set Expand Position Handling](demo#when-using-appendtobody)|
|appendToBodyScrollStrategy|`AppendToBodyScrollStrategyType`|'reposition'|Optional. The policy for handling the popup during scrolling. See [AppendToBodyScrollStrategyType Description](#appendtobodyscrollstrategytype)|[Set Expand Position Handling](demo#when-using-appendtobody)|

Note: After using appendToBody, `cdkScrollable` must be used in places with scroll bars

```terminal
npm install @angular/cdk --save
```

```TypeScript
import { ScrollingModule } from '@angular/cdk/scrolling';

@NgModule({
  imports: [
    // ...
    ScrollingModule,
    // ...
  ]
})
```

```html
<div cdkScrollable>
  <!--Other content of the scroll bar container-->
</div>
```

Type definitions:

### ConnectedPosition

Referenced from `@angular/cdk/overlay`

```typescript
export interface ConnectedPosition {
  originX: "start" | "center" | "end";
  originY: "top" | "center" | "bottom";
  overlayX: "start" | "center" | "end";
  overlayY: "top" | "center" | "bottom";
  weight?: number;
  offsetX?: number;
  offsetY?: number;
  panelClass?: string | string[];
}
```

### AppendToBodyDirection

```typescript
export type AppendToBodyDirection =
  | "rightDown"
  | "rightUp"
  | "leftUp"
  | "leftDown"
  | "centerDown"
  | "centerUp";
```

### AppendToBodyScrollStrategyType

```typescript
export type AppendToBodyScrollStrategyType = "close" | "noop" | "reposition";
```

## dDropDownToggle

### dDropDownToggle Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|toggleOnFocus|`boolean`|false|Optional. Automatically expands when focused via Tab|[Auto Expand and Auto Focus](demo#auto-expand-and-auto-focus)|
|autoFocus|`boolean`|false|Optional. Automatically focuses after instantiation|[Auto Expand and Auto Focus](demo#auto-expand-and-auto-focus)|

## dDropDownMenu

Used on the menu content that needs to be expanded and closed; refer to the demo.

## dDropDownMenuItem

Used on dropdown options. If the class contains disabled, the dropdown menu is not closed on click; when the disabled property is set, the click event is not triggered

|Parameter|Type|Default|Description|
|---|---|---|---|
|disabled|`boolean`|false|Optional. When set to true, prevents the click event of this item from being triggered|
