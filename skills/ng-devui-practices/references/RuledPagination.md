# How to Use

Import it in your module:

```typescript
import { RuledPaginationModule } from '@avenueui/ng-devui-plus/ruled-pagination';
```

Use it on the page:

```html
<dp-ruled-pagination
  *ngIf="total > 0"
  [total]="sPager.total"
  [(pageSize)]="sPager.pageSize"
  [(pageIndex)]="sPager.pageIndex"
  [canJumpPage]="true"
  [canViewTotal]="true"
  [canChangePageSize]="true"
  [maxItems]="5"></dp-ruled-pagination>
```

```ts
@Component({
})
export class YourTableContainerComponent {
  sPager = {
    total: 2,
    pageIndex: 1,
    pageSize: 10,
  };
}
```

## dp-ruled-pagination Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|pageSize|`number`|10|Optional, maximum number of items displayed per page|
|total|`number`|0|Optional, total number of items displayed|
|pageSizeOptions|`number[]`|10|Optional, data source of the drop-down for the maximum number of items per page; four options are provided by default: 5, 10, 20, 50|
|pageIndex|`number`|1|Optional, initializes the page number|
|maxItems|`number`|10|Optional, the maximum number of buttons displayed in pagination|
|size|`number`|''|Optional, pagination component size; three choices lg, ``, sm, representing large, medium, and small respectively|
|canJumpPage|`boolean`|false|Optional, whether to show the pagination input jump|
|canChangePageSize|`boolean`|false|Optional, whether to show the drop-down for selecting and changing the maximum number of items per page|
|canViewTotal|`boolean`|false|Optional, whether to show the total number of items|
|totalItemText|`string`|'All items'|Optional, total items text|
|goToText|`string`|'Go to'|Optional, jump text|
|showJumpButton|`boolean`|false|Optional, whether to show the jump button|
|showTruePageIndex|`boolean`|false|Optional, switch for also showing the current page number when it exceeds the pagination range|
|lite|`boolean`|false|Optional, whether to switch to minimalist mode|
|showPageSelector|`boolean`|true|Optional, whether to show the page number drop-down in `Minimalist Mode`|
|haveConfigMenu|`boolean`|false|Optional, whether to show configuration in `Minimalist Mode`|
|autoFixPageIndex|`boolean`|true|Optional, whether to automatically correct the page number when pageSize changes; if the `pageSizeChange` event handles `pageIndex`, it is recommended to set it to `false`|
|autoHide|`boolean`|false|Optional, whether to auto-hide; when autoHide is true and the minimum value of pageSizeOptions > total, pagination is not displayed|

## d-pagination Events

|Parameter|Type|Description|
|:---|:---|:---|
|pageIndexChange|`EventEmitter<number>`|Optional, callback when the page number changes; returns the current page number|
|pageSizeChange|`EventEmitter<number>`|Optional, callback when the maximum number of items per page changes; returns the current number of items displayed per page|

## Best Practices

- When the table data is empty, do not show the pagination component
