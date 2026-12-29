# How to Use

Import it in your module:

```ts
import { PanelModule } from "@avenueui/ng-devui";
```

```html
<d-panel [type]="'primary'" [isCollapsed]="isCollapsed">
  <d-panel-header>Panel with Primary Type</d-panel-header>
  <d-panel-body>This is body</d-panel-body>
</d-panel>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  isCollapsed = true;
}
```

## d-panel

### d-panel Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|type|[`PanelType`](#paneltype)|'default'|Optional, panel type|[Basic Usage](demo#basic-usage)|
|cssClass|`string`|--|Optional, custom class name|
|isCollapsed|`boolean`|false|Optional, whether it is expanded|[Basic Usage](demo#basic-usage)|
|hasLeftPadding|`boolean`|true|Optional, whether to show left padding|[Basic Usage](demo#basic-usage)|
|showAnimation|`boolean`|true|Optional, whether to show animation|[Basic Usage](demo#basic-usage)|
|beforeToggle|`Function\|Promise\|Observable`|--|Optional, callback function before the panel collapse state changes; returns a boolean, and returning false can prevent the panel from changing its collapse state|[Preventing Collapse Based on Conditions](demo#condition-change)|

## d-panel Events

|Parameter|Type|Description|
|---|---|---|
|toggle|`EventEmitter<boolean>`|Optional, callback when the panel is clicked; returns the current expanded state of the panel|

## Interfaces & Type Definitions

### PanelType

```ts
export type PanelType =
  | "default"
  | "primary"
  | "success"
  | "danger"
  | "warning"
  | "info"
  | "ghost";
```
