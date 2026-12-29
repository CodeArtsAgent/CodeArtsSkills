# How to Use

Import in your module:

```ts
import { TransferModule } from "@avenueui/ng-devui/transfer";
```

```html
<div>
  <d-transfer
    [disabled]="disabled"
    (transferToTarget)="transferToTarget($event)"
    (transferToSource)="transferToSource($event)"
    [sourceOption]="sourceOption"
    [targetOption]="targetOption"
    [beforeTransfer]="beforeTransfer"
    [titles]="{ source: 'Source', target: 'Target' }"
  >
  </d-transfer>
  <br />
  Disabled: <d-toggle (change)="onChange($event)"></d-toggle>
</div>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-transfer-demo-base",
  templateUrl: "./transfer-demo-base.component.html",
})
export class TransferDemoBaseComponent {
  disabled = false;
  sourceOption = [
    { name: "Option1(tranfer disabled)", value: 1, id: 1 },
    { name: "Option2", value: 2, id: 2 },
    { name: "Option3", value: 3, id: 3, disabled: true },
    { name: "Option4", value: 3, id: 4 },
    { name: "Option5", value: 3, id: 5 },
    { name: "Option6", value: 3, id: 6 },
    { name: "Option7", value: 3, id: 7 },
    { name: "Option8", value: 3, id: 8 },
    { name: "Option9", value: 3, id: 9 },
    { name: "Option10", value: 3, id: 10, disabled: true },
    { name: "Option11", value: 3, id: 11 },
    { name: "Option12", value: 3, id: 12 },
    { name: "Option13", value: 3, id: 13 },
    { name: "Option14", value: 3, id: 14 },
    { name: "Option15", value: 3, id: 15 },
    { name: "Option16", value: 3, id: 16 },
    { name: "Option17", value: 3, id: 17 },
    { name: "Option18", value: 3, id: 18 },
    { name: "Option19", value: 3, id: 19 },
  ];

  targetOption = [
    { name: "Option20", value: 5, id: 20 },
    { name: "Option21", value: 6, id: 21, disabled: true },
  ];

  transferToTarget(data: any) {
    console.log(data);
  }

  transferToSource(data: any) {
    console.log(data);
  }

  // Example: Transfer will be disabled when option1 is selected.
  beforeTransfer(source, target) {
    return !source.find((t) => t.id === 1).checked;
  }

  onChange(event: any) {
    this.disabled = event;
  }
}
```

## d-transfer

### d-transfer Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|sourceOption|`array`|[]|Optional parameter. Source data of the transfer box|[Basic Usage](demo#transfer-demo-base)|
|targetOption|`array`|[]|Optional parameter. Target data of the transfer box|[Basic Usage](demo#transfer-demo-base)|
|titles|`array`|[]|Optional parameter. Titles of the transfer box|[Basic Usage](demo#transfer-demo-base)|
|height|`string`|320px|Optional parameter. Height of the transfer box|
|isSearch|`boolean`|false|Optional parameter. Whether searching is allowed|[Searchable Transfer](demo#transfer-demo-search)|
|isSourceDroppable|`boolean`|false|Optional parameter. Whether the source is draggable|
|isTargetDroppable|`boolean`|false|Optional parameter. Whether the target is draggable|[Sortable Transfer](demo#transfer-demo-sort)|
|virtualScroll|`boolean`|false|Optional parameter. Whether to use virtual scrolling|[Virtual Scrolling](demo#transfer-demo-virtual-scroll)|
|disabled|`boolean`|false|Optional parameter. The transfer box is disabled|[Basic Usage](demo#transfer-demo-base)|
|showOptionTitle|`boolean`|false|Optional. Whether to display the title when the mouse hovers over data|[Searchable Transfer](demo#transfer-demo-search)|
|beforeTransfer|`(sourceOption, targetOption) => boolean \|Promise<boolean> \|Observable<boolean>`|-|Optional parameter. Determines before the transfer event whether the event is allowed to be triggered|[Basic Usage](demo#transfer-demo-base)|
|customSourceCheckedLen|`number`|0|Optional. Determines whether the source can be transferred when a template is used|[Custom Transfer](demo#transfer-demo-custom)|
|customTargetCheckedLen|`number`|0|Optional. Determines whether the target can be transferred when a template is used|[Custom Transfer](demo#transfer-demo-custom)|
|noResultTemplate|`TemplateRef<any>`|--|Optional. Custom no-data template|[Searchable Transfer](demo#transfer-demo-search)|

### d-transfer Events

|Event|Type|Description|
|---|---|---|
|transferToSource|`EventEmitter<{sourceOption, targetOption}>`|Returns the source and target data of the transfer box when the right transfer is clicked;|[Basic Usage](demo#transfer-demo-base)|
|transferToTarget|`EventEmitter<{sourceOption, targetOption}>`|Returns the source and target data of the transfer box when the left transfer is clicked;|[Basic Usage](demo#transfer-demo-base)|
|searching|`EventEmitter<{direction, keyword}>`|Triggered when searching; returns the target transfer box and the search text. If this event is not set, the default method is used;|[Searchable Transfer](demo#transfer-demo-search)|
|transferring|`EventEmitter<TransferDirection>`|Triggered when transferring; returns the target transfer box. If this event is not set, the default method is used;|[Searchable Transfer](demo#transfer-demo-search)|
|afterTransfer|`EventEmitter<TransferDirection>`|Triggered after the transfer is complete; returns the target transfer box. Triggered only when transferEvent is not set;|[Searchable Transfer](demo#transfer-demo-search)|

## Interfaces & Type Definitions

### TransferDirection Type

Import:

```ts
import { TransferDirection } from "@avenueui/ng-devui";
```

Structure:

```ts
enum TransferDirection {
  SOURCE,
  TARGET,
}
```
