# How to Use

Import it in the module:

```ts
import { DataTableModule } from "@avenueui/ng-devui/data-table";
```

```html
<d-data-table
  [dataSource]="basicDataSource"
  [scrollable]="true"
  [tableOverflowType]="'overlay'"
>
  <d-column field="$index" header="#" [width]="'50px'"></d-column>
  <d-column
    *ngFor="let colOption of dataTableOptions.columns"
    [field]="colOption.field"
    [header]="colOption.header"
    [fieldType]="colOption.fieldType"
    [width]="'150px'"
  >
  </d-column>
</d-data-table>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-data-table-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  basicDataSource = [
    {
      id: 1,
      firstName: "Mark",
      lastName: "Otto",
      dob: new Date(1990, 12, 1),
      gender: "Male",
      description: "handsome man",
    },
    {
      id: 3,
      firstName: "Danni",
      lastName: "Chen",
      gender: "Female",
      dob: new Date(1991, 3, 1),
      description: "pretty man",
      expandConfig: { description: "Danni is here" },
    },
  ];
}
```

## d-data-table

### d-data-table Parameters

|Parameter Name|Type|Default|Description|
|---|---|---|---|
|dataSource|`any[]`|--|Required. The data source used to render the table data|
|lazy|`boolean`|--|Optional. Whether to lazy-load data|
|scrollable|`boolean`|--|Optional. Whether the table content can be viewed by scrolling when the table exceeds the container|
|maxWidth|`string px`|--|Optional. Limits the maximum width of the table; it fills the parent container by default|
|maxHeight|`string px`|--|Optional. Limits the maximum height|
|minHeight|`string px`|--|Optional. Limits the minimum height|
|size|`'mini'\|'xs' \|'sm'\|'md'\|'lg'`|'sm'|Optional. Table size|
|rowHoveredHighlight|`boolean`|true|Optional. Whether to highlight a row when the mouse hovers over it; highlighted by default|
|generalRowHoveredData|`boolean`|false|Optional. When the table is implemented using the column configuration method, whether $hovered is recorded in rowItem when the mouse hovers over a row; not recorded by default|
|tableWidth|`string`|100%|Optional. Table width|
|tableHeight|`string`|--|Optional. Table height; when the value is '100%', it depends on the height of the table's parent container|
|containFixHeaderHeight|`boolean`|false|Optional. Whether the height specified by the fixed header includes the header height|
|fixHeader|`boolean`|false|Optional. Whether the header is fixed|
|loadChildrenTable|`(rowItem: any) => Promise<any>`|--|Optional. The callback for expanding a child table, used to load the child table asynchronously|
|loadAllChildrenTable|`() => Promise<any>`|--|Optional. The callback for expanding all child tables from the header, used to load all child tables asynchronously|
|colDraggable|`boolean`|false|Optional. Whether table columns can be dragged to reorder|
|colDropFreezeTo|`number`|0|Optional. When table columns can be dragged to reorder, configures the first n columns as non-draggable|
|virtualScroll|`boolean`|false|Optional. Whether to enable virtual scrolling. The virtual scrolling parameter does not take effect for tree tables; to use tree virtual scrolling, refer to the implementation of the large-data tree table demo|
|virtualItemSize|`number`|40|Optional. The height of each row during virtual scrolling; defaults to the default table row height of 40`px`|
|tableWidthConfig|[`TableWidthConfig[]`](#tablewidthconfig)|[]|Optional. Configures the column widths of the table; required when there are child tables such as tree tables|
|checkable|`boolean`|--|Optional. Whether Datatable provides the function of checking rows|
|checkOptions|[`TableCheckOptions[]`](#tablecheckoptions)|--|Optional. The dropdown items and operations for the header selection|
|checkOptionsIndex|`number`|1050|Optional. The z-index of the header selection dropdown|
|headerCheckDisabled|`boolean`|--|Optional. Whether the header checkbox is disabled|
|headerCheckVisible|`boolean`|true|Optional. Whether the header checkbox is visible|
|showExpandToggle|`boolean`|--|Optional. Whether to provide the function of displaying expanded rows; when true, an operation button is generated in front of rows configured with expanded rows|
|showSortIcon|`boolean`|fasle|Optional. Whether to display the inactive sort icon; not displayed by default|
|showFilterIcon|`boolean`|fasle|Optional. Whether to display the inactive filter icon; not displayed by default|
|showOperationArea|`boolean`|false|Optional. Whether to display the operation area when the header operation is not active; not displayed by default|
|hideColumn|`string[]`|--|Optional. Used to hide columns; pass in the corresponding field|
|pageAllChecked|`boolean`|--|Optional. Select all rows on the current page|
|onlyOneColumnSort|`boolean`|--|Optional. Whether to limit the output of multi-column sorting to one item|
|multiSort|[`SortEventArg[]`](#sorteventarg)|[]|Optional. The multi-column selection array, used to indicate which columns will be sorted; only effective in column mode|
|resizeable|`boolean`|--|Optional. Whether column widths can be adjusted by dragging|
|headerExpandConfig|[`TableExpandConfig`](#tableexpandconfig)|--|Optional. Configures additional content under the header|
|beforeCellEdit|`(rowItem: any, column: any) => Promise<any>`|--|Optional. The interception method before cell editing; resolve(extraOptions) updates the extraOptions of that column|
|beforeCellEditEnd|`(rowItem: any, column: any) => boolean`|--|Optional. The interception method when cell editing ends; returns true to end editing. Used to add edit validation rules; asynchronous validation is not currently supported|
|headerBg|`boolean`|false|Optional. Whether the header displays a background color|
|tableLayout|`'fixed'\|'auto'`|'fixed'|Optional. Table layout|
|borderType|`''\|'bordered'\|'borderless'`|''|Optional|
|shadowType|`'normal' \|'embed'`|'embed'|Optional. Whether the table is the shadow type or the embed type|
|tableOverflowType|`'overlay' \|'auto'`|'auto'|Optional. The table scroll bar type; in the overlay case, the scroll bar is only displayed on mouse hover|
|rowTrackByFn|`(index: number, item: any) => any`|--|Optional. The trackBy function for iterating row data|

### d-data-table Events

|Event|Type|Description|
|---|---|---|
|rowCheckChange|`EventEmitter<RowCheckChangeEventArg>`|The event when the check state of a row changes|
|checkAllChange|`EventEmitter<boolean>`|The event when the select-all state of the current page changes|
|resize|`EventEmitter<ColumnResizeEventArg>`|The column width change event; returns cell information|
|childrenTableClose|`EventEmitter<any>`|The child list close event; returns list row information|
|allChildrenTableClose|`EventEmitter<any>`|The event when all child lists are closed|
|multiSortChange|`EventEmitter<SortEventArg[]>`|The multi-column selection change event, used to update the multi-column selection array; returns cell information. Only effective in column mode|
|cellClick|`EventEmitter<CellSelectedEventArg>`|The table cell click event; returns cell information|
|cellDBClick|`EventEmitter<CellSelectedEventArg>`|The table cell double-click event; returns cell information|
|rowClick|`EventEmitter<RowSelectedEventArg>`|The table row click event; returns row information. Both left and right buttons trigger it. If a click element inside a cell needs to intercept the trigger, the mouseup event needs to be intercepted|
|rowDBClick|`EventEmitter<RowSelectedEventArg>`|The table row double-click event; returns row information|
|detialToggle|`EventEmitter<any>`|The event when an expanded row is expanded or collapsed when using the column configuration method; returns row state information|
|cellEditStart|`EventEmitter<CellSelectedEventArg>`|The event when table cell editing starts; returns cell information|
|cellEditEnd|`EventEmitter<CellSelectedEventArg>`|The event when table cell editing ends; returns cell information|
|tableScrollEvent|`EventEmitter<Event>`|The internal table scroll event|
|columnDragEnd|`EventEmitter<{form: index, to: index}>`|The column drag end event|
|loadMore|`EventEmitter<{any}>`|The delayed lazy load completion event|

### d-data-table Public Methods

|Method Name|Parameter|Default|Description|
|---|---|---|---|
|getCheckedRows|---|---|Gets the data of the currently selected rows|
|setRowCheckStatus|[`RowCheckChangeEventArg`](#rowcheckchangeeventarg)|--|Sets the selected state of a row; can handle the selection relationship between the header and parent/child tables|
|setTableCheckStatus|[`TableCheckStatusArg`](#tablecheckstatusarg)|--|Sets the select-all and half-checked states of the current table|
|setRowChildToggleStatus|[`RowToggleStatusEventArg`](#RowToggleStatusEventArg)|--|Sets the expand and collapse state of the child table of a row; called when handling the selected state of asynchronously loaded child tables|
|setTableChildrenToggleStatus|`open: boolean`|--|Sets the expand and collapse state of all child tables of the current table|
|cancelEditingStatus|---|---|Cancels the editing state of the cell currently being edited|

### rowItem Parameters (rowItem is an array element of dataSource; the following fields of row data can be initialized to configure table behavior)

|Parameter|Type|Default|Description|
|---|---|---|---|
|$checked|`boolean`|false|Optional. Whether the row is selected|
|$halfChecked|`boolean`|false|Optional. Whether the row is half-checked|
|$isChildTableOpen|`boolean`|false|Optional. Whether the child table under the row is expanded|
|children|`array`|--|Configures the child table data of the row|
|$checkDisabled|`boolean`|false|Optional. Whether the row is prevented from being selected|
|$checkBoxTips|`string`|--|Optional. Configures the tooltip of the row's checkbox|

## Common Cell Classes

|Parameter Name|Description|
|---|---|
|devui-operation-cell|Needs to be added when placing operation components such as input and d-icon in a cell; adjusts the padding to fit the row height|
|devui-table-link|Needs to be added when placing a link in a cell|
|devui-table-title|Needs to be added when placing header information in a cell; automatically bolded|

## TableWidthConfig

```ts
export interface TableWidthConfig {
  field: string; // Column name
  width: string; // Width, in px
}
```

## TableCheckOptions

```ts
export interface TableCheckOptions {
  label: string;
  onChecked: Function;
}
```

## SortEventArg

```ts
export interface SortEventArg {
  field?: string; // Column name
  direction: SortDirection; // Order
}
```

## TableExpandConfig

```ts
export interface TableExpandConfig {
  expand?: boolean; // Whether it is expanded
  expandTemplateRef?: ElementRef; //Custom template
  description?: string; // Simple description text
}
```

## RowCheckChangeEventArg

```ts
export interface RowCheckChangeEventArg {
  rowIndex: number; // Row index
  nestedIndex: string; // Row index under a tree table, generated by the component
  rowItem: any; // Row data
  checked: boolean; // Whether it is selected
}
```

## TableCheckStatusArg

```ts
export interface TableCheckStatusArg {
  pageAllChecked?: boolean; // Select all
  pageHalfChecked?: boolean; // Half-checked
}
```

## RowToggleStatusEventArg

```ts
export interface RowToggleStatusEventArg {
  rowItem: any; // Row data
  open: boolean; // Whether the child table is expanded
}
```

## FilterConfig

```ts
export interface FilterConfig {
  id: number | string;
  name: string;
  value: any;
  checked?: boolean; // Controls selection in multi-select
  selected?: boolean; // Controls selection in single-select
}
```

## SortDirection

```ts
export enum SortDirection {
  ASC = "ASC",
  DESC = "DESC",
  default = "",
}
```

## d-column Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|editable|`boolean`|false|Optional. Specifies on d-column whether the column is editable|
|maxWidth|`string px`|--|Optional. The maximum width when adjusting the width by dragging|
|minWidth|`string px`|--|Optional. The minimum width when adjusting the width by dragging|
|field|`string`|--|The field of the column|
|header|`string`|--|The header text of the column|
|sortable|`boolean`|--|Optional. Whether it is sortable|
|editable|`boolean`|--|Optional. Whether it is editable|
|width|`string px、%`|--|Width|
|nestedColumn|`Boolean`|false|Optional. Specifies the column as the operation column of a tree table, i.e. with expand\collapse buttons and content indentation indicating the hierarchy|
|extraOptions.editableTip|`'btn'、''`|--|Optional. Editable tip. 'btn' means an edit button appears when hovering over the cell; if not configured, the cell background color changes on hover|
|extraOptions.showHeadTableToggler|`boolean`|false|Optional. Whether the tree table displays expand\collapse icons in the header|
|order|`number`|Number. MAX_VALUE|Optional. Column order|
|filterable|`boolean`|--|Optional. Whether it is filterable|
|closeFilterWhenScroll|`boolean`|--|Optional. Whether to close the filter box when the table or body scrolls|
|filterList|`array`|--|The filter list to operate on; required when filterable is true|
|filterMultiple|`boolean`|true|Optional. Whether the filter list selection is multi-select or single-select; true is multi-select, false is single-select|
|filterIconActive|`boolean`|false|Optional. Actively sets whether the filter icon is active|
|customFilterTemplate|`TemplateRef`|--|Optional. Custom template for the table filter popup; refer to 'Custom Filter Popup' under DOC for usage|
|extraFilterTemplate|`TemplateRef`|--|Optional. Custom template for the extended area of the table filter popup|
|resizeDisable|`boolean`|false|Optional. When resizable is enabled for the table, disables the resize capability of certain columns|
|beforeFilter|`(value) => boolean \|Promise<boolean> \|Observable<boolean>`|--|Optional. The callback before the table filter popup opens; returning false prevents the popup from opening|
|cellClass|`string`|--|Custom class for the cells of the column|
|fixedLeft|`string`|--|The distance from the column to the left when fixed, e.g. '100px'|
|fixedRight|`string`|--|The distance from the column to the right when fixed, e.g. '100px'|
|filterBoxWidth|`any`|--|The width of the filter popup, e.g. '300px'|
|filterBoxHeight|`any`|--|The height of the filter popup, e.g. '400px'|
|nestedColumnIndent|`number`|16|The indentation distance of the child table in the cell, in px|
|advancedHeader|`advancedHeader`|--|Implements header cell merging in the column type table|
|headCellApplyAll|`boolean`|false|In the column type table, whether the head-cell template applies to every level of the header; when false, it only applies to the last level|

## d-column Events

|Event|Type|Description|
|---|---|---|
|filterChange|`FilterConfig[]`|The confirm filter callback event; returns the selected filter array|
|filterToggle|`EventEmitter<{isOpen: boolean;checklist: FilterConfig[];}>`|The expand and collapse event of the filter panel|

## rowItem Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|$editDeniedConfig|`array`|--|Optional. Works with column to configure the edit permission of certain cells of the row, for example: configured as ['age'], meaning cells with field age are not editable|
|$expandConfig|[`TableExpandConfig`](#tableexpandconfig)|--|Optional. Configures additional content under the row|
|$rowClass|`string`|--|Optional. Configures the custom class of the row|
|$hovered|`boolean`|false|This value is true when the mouse hovers over this row element and false when it leaves the row|

### Custom Cells

The cell data (cellItem, obtained via rowItem[column.field]) can be displayed directly by the component when it is of type string. When the cell data is of type object, or when you want to define special behavior for the cells of the column, a custom cell is needed for display;
For example: we want the data in the `Gender` column displayed in uppercase and a tooltip displayed when the mouse moves over it. The relevant excerpt is shown below

```html
<d-column field="gender" header="Gender" [sortable]="true" [width]="'100px'">
  <d-cell>
    <ng-template let-cellItem="cellItem">
      <span dTooltip [content]="cellItem" [position]="'bottom'">
        {{cellItem.toUpperCase()}}
      </span>
    </ng-template>
  </d-cell>
</d-column>
```

### Custom Cell Edit Template

Datatable supports customizing the cell editing function via templates

```html
<d-column
  field="lastName"
  header="Last Name"
  [fieldType]="'customized'"
  [editable]="true"
>
  <d-cell-edit>
    <ng-template let-rowItem="rowItem" let-column="column">
      <input [(ngModel)]="rowItem[column.field]" maxlength="5" />
    </ng-template>
  </d-cell-edit>
</d-column>
```

The complete template when customizing cells and configuring cell editing is as follows

```html
<ng-template
  let-rowIndex="rowIndex"
  let-colIndex="colIndex"
  let-rowItem="rowItem"
  let-column="column"
  let-cellItem="cellItem"
>
  <!--cell content-->
</ng-template>

// rowIndex: row index // colIndex: column index // rowItem: the data of the current row, the key-value pairs corresponding to filed and
cellItem // column: the meta information of the current column, corresponding to the DataTableColumnTmplComponent class
// cellItem: the value of the current cell, obtained via rowItem[column.field]
```

### Custom Header Cells

If a header cell is needed, for example to display `Gender is a head cell template` when the mouse moves over the table header.

```html
<d-column field="gender" header="Gender" [sortable]="true" [width]="'100px'">
  <d-head-cell>
    <ng-template let-column="column">
      <span
        dTooltip
        [content]="column.header + ' is a head cell template'"
        [position]="'bottom'"
      >
        {{column.header}}
      </span>
    </ng-template>
  </d-head-cell>
</d-column>
```

### Cell Merging

Cell merging can be set using attributes such as colspan and rowspan, which is only possible through custom head and body templates and the rows and cells within them.

```html
<d-data-table [dataSource]="basicDataSource" [tableOverflowType]="'overlay'">
  <thead dTableHead>
    <tr dTableRow>
      <th dHeadCell>First Name</th>
      <th dHeadCell>Last Name</th>
      <th dHeadCell>Gender</th>
      <th dHeadCell>Date of birth</th>
    </tr>
  </thead>
  <tbody dTableBody>
    <ng-template let-rowItem="rowItem" let-rowIndex="rowIndex">
      <tr dTableRow>
        <td dTableCell [attr.colspan]="rowIndex === 5 ? 4 : 1">{{ rowItem?.firstName }}</td>
        <td dTableCell *ngIf="rowIndex < 5">{{ rowItem?.lastName }}</td>
        <td dTableCell *ngIf="rowIndex === 0" rowspan="5">{{ rowItem?.gender }}</td>
        <td dTableCell *ngIf="rowIndex < 5">{{ rowItem?.dob | i18nDate: 'short':false }}</td>
      </tr>
    </ng-template>
  </tbody>
</d-data-table>
```

## Best Practices

- Tables are usually used together with the RulePagination - built-in rule pagination component, unless paging inside the table; for usage, refer to `reference/RulePagination - Built-in Rule Pagination.md`
- **The height of the table container is expanded by the table content, and the pagination component is right below the bottom right corner. The vertical spacing between pagination and table is 20px.**
- The header background headerBg is not set by default
- The first column and the last operation column are fixed with fix, and the header and its cell contents are uniformly left-aligned
- When the table is the main body of the page, shadowType="normal" is usually used
- When a cell has no data, display --
- Data loading is used together with the `Loading - Loading Indicator` component
- - When the table data is empty, use the nodata component as a placeholder `<dp-nodata message="No data found" size="sm"></dp-nodata>`
- When the table is the main body of the page, the default shadowType is usually sufficient; set embed only when it is inside a card/dialog
- borderType can use the default; do not set it
