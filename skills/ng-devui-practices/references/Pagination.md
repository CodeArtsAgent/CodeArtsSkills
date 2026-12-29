# How to Use

Import it in your module:

```ts
import { PaginationModule } from "@avenueui/ng-devui/pagination";
```

```html
<d-pagination
  [total]="pager.total"
  [(pageSize)]="pager.pageSize"
  [(pageIndex)]="pager.pageIndex"
  [canViewTotal]="true"
  [canChangePageSize]="true"
  [maxItems]="5"
>
</d-pagination>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-pagination-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  pager = {
    total: 306,
    pageIndex: 5,
    pageSize: 10,
  };
}
```

## d-pagination

## d-pagination Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|pageSize|`number`|10|Optional, maximum number of items displayed per page|[Basic Usage](demo#basic-usage)|
|total|`number`|0|Optional, total number of items displayed|[Basic Usage](demo#basic-usage)|
|pageSizeOptions|`number[]`|10|Optional, data source of the drop-down for the maximum number of items per page; four options are provided by default: 5, 10, 20, 50|[Multiple Configurations](demo#multiple-configurations)|
|pageSizeDirection|`Array<`[`AppendToBodyDirection`](#appendtobodydirection)`\|`[`ConnectedPosition`](#connectedposition)`>`|['centerDown', 'centerUp']|Optional, sets the display direction of the drop-down for items per page|[Multiple Configurations](demo#multiple-configurations)|
|pageIndex|`number`|1|Optional, initializes the page number|[Basic Usage](demo#basic-usage)|
|maxItems|`number`|10|Optional, the maximum number of buttons displayed in pagination|[Basic Usage](demo#basic-usage)|
|preLink|`string`|--|<font color="red"> Risk of XXS injection; will be deprecated soon. Consumers should protect themselves according to their own scenarios.</font>Optional, the icon displayed on the previous page button; defaults to the left arrow icon|[Basic Usage](demo#basic-usage)|
|nextLink|`string`|--|<font color="red"> Risk of XXS injection; will be deprecated soon. Consumers should protect themselves according to their own scenarios.</font>Optional, the icon displayed on the next page button; defaults to the right arrow icon|[Basic Usage](demo#basic-usage)|
|size|`number`|''|Optional, pagination component size; three choices lg, ``, sm, representing large, medium, and small respectively|[Basic Usage](demo#basic-usage)|
|canJumpPage|`boolean`|false|Optional, whether to show the pagination input jump|[Basic Usage](demo#basic-usage)|
|canChangePageSize|`boolean`|false|Optional, whether to show the drop-down for selecting and changing the maximum number of items per page|[Basic Usage](demo#basic-usage)|
|canViewTotal|`boolean`|false|Optional, whether to show the total number of items|[Basic Usage](demo#basic-usage)|
|totalItemText|`string`|'All items'|Optional, total items text|[Minimalist Mode](demo#minimalist-model)|
|goToText|`string`|'Go to'|Optional, jump text|[Basic Usage](demo#basic-usage)|
|showJumpButton|`boolean`|false|Optional, whether to show the jump button|[Multiple Configurations](demo#multiple-configurations)|
|showTruePageIndex|`boolean`|false|Optional, switch for also showing the current page number when it exceeds the pagination range|[Multiple Configurations](demo#multiple-configurations)|
|lite|`boolean`|false|Optional, whether to switch to minimalist mode|[Minimalist Mode](demo#minimalist-model)|
|showPageSelector|`boolean`|true|Optional, whether to show the page number drop-down in `Minimalist Mode`|[Minimalist Mode](demo#minimalist-model)|
|haveConfigMenu|`boolean`|false|Optional, whether to show configuration in `Minimalist Mode`|[Minimalist Mode](demo#minimalist-model)|
|autoFixPageIndex|`boolean`|true|Optional, whether to automatically correct the page number when pageSize changes; if the `pageSizeChange` event handles `pageIndex`, it is recommended to set it to `false`|[Minimalist Mode](demo#minimalist-model)|
|autoHide|`boolean`|false|Optional, whether to auto-hide; when autoHide is true and the minimum value of pageSizeOptions > total, pagination is not displayed|[Minimalist Mode](demo#minimalist-model)|

## d-pagination Events

|Parameter|Type|Description|
|:---|:---|:---|---|
|pageIndexChange|`EventEmitter<number>`|Optional, callback when the page number changes; returns the current page number|[Multiple Configurations](demo#multiple-configurations)|
|pageSizeChange|`EventEmitter<number>`|Optional, callback when the maximum number of items per page changes; returns the current number of items displayed per page|[Multiple Configurations](demo#multiple-configurations)|

## Interfaces & Type Definitions

### AppendToBodyDirection

```ts
export type AppendToBodyDirection =
  | "rightDown"
  | "rightUp"
  | "leftUp"
  | "leftDown"
  | "centerDown"
  | "centerUp";
```

### ConnectedPosition

```ts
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
