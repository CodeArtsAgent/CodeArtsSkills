# DataGrid

Displays row and column data.

## Basic Usage

 Pass the data to display via the `data` parameter, and the column data via the `columns` parameter; in the column data, the `field` parameter is the field name of the corresponding column content, and the `header` parameter is the title of the corresponding column.

```vue
<template>
  <d-data-grid :data="tableData" :columns="columnData" fix-header :header-bg="true" shadow-type="shadowed" border-type='normal'></d-data-grid>
</template>

<script setup>
import { ref } from 'vue';

const columnData = ref([
  { field: 'firstName', header: 'First Name', helpTipsConfig: { content: 'Given name' }, fixed: 'left' }, // Fix the first column
  { field: 'lastName', header: 'Last Name' },
  { field: 'gender', header: 'Gender', searchProps: { maxLength: 2 }, panelType: 'search', filterable: true },
  { field: 'date', header: 'Date of birth', fixed: 'right' }, // Fix the last column when the width is insufficient
]);
const tableData = ref([
  {
    firstName: 'Mark',
    lastName: 'Otto',
    date: '1990/01/11',
    gender: 'Male',
  },
  {
    firstName: 'Danni',
    lastName: 'Chen',
    gender: 'Male',
    date: '1990/01/13',
  },
]);
</script>
```

### DataGrid Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|---|
|data|[RowData[]](#rowdata)|[]|Table data|
|columns|[ColumnConfig[]](#columnconfig)|[]|Column configuration data|
|indent|`number`|16|Indentation of the tree table, in `px`|
|expand-tree-column-index|`number`|--|Column index of the expand/collapse button in the tree table|
|root-resize-debounce|`number`|--|Optional, debounce delay for recalculating column widths when the table container changes; no debounce by default|
|fix-header|`boolean`|false|Whether to fix the table header|
|row-hovered-highlight|`boolean`|true|Whether to highlight the row on mouse hover|
|header-bg|`boolean`|false|Whether to show the table header background color; not set by default|
|show-header|`boolean`|true|Whether to show the table header|
|lazy|`boolean`|false|Whether to enable lazy loading|
|virtual-scroll|`boolean`|false|Whether to enable virtual scrolling|
|column-virtual-scroll|`boolean`|--|Whether to enable virtual scrolling for columns; takes precedence over the `virtual-scroll` parameter; if not set, the value of `virtual-scroll` is used|
|reserve-check|`boolean`|false|Whether to preserve the checked state|
|resizable|`boolean`|--|Optional, whether all columns support drag-resizing; the column's resizable parameter takes precedence over this parameter|
|auto-fill|`boolean`|true|Optional, whether to automatically fill the entire container when the given column widths are insufficient; when filling, each column's width increases proportionally|
|row-class|string|''|Custom row style; can be set to a function to set different styles for different rows|
|row-key|`string \|((row: RowData) => RowKeyValue)`|--|Required in scenarios such as row checking and tree tables; used to look up data by the unique key defined by this field|
|cell-class|`string`|''|Custom cell style; can be set to a function to set different styles for different cells|
|border-type|`'' \|'bordered' \|'borderless'`|''|Border type|
|shadow-type|`'' \|'shadowed'`|''|Shadow type|
|size|[Size](#size)|'sm'|Table size, reflected in different row heights|
|checkable-relation|`'upward' \|'downward' \|'both' \|'none'`|'both'|Used to define the parent-child linkage relationship when row checking is combined with the tree table|
|span-method|[SpanMethod](#spanmethod)|--|Optional, calculation method for merged cells|
|formatter|`(rowData: RowData, field: string) => string \|VNode`|--|Optional, used to batch-format cell content; generally used to set the content displayed when cells have no data|
|key-map|[KeyMap](#keymap)|`{children: 'children'}`|Optional, sets the field name mapping of the RowData object|
|is-row-checkable|`(rowData: RowData) => boolean`|--|Optional, sets whether the current row can be checked|
|draggable|`boolean`|--|Optional, enables row dragging; not yet supported together with the tree table|
|row-expansion/v-model:row-expansion|`string \|number`|--|Optional, the expanded row|
|before-check-change|`(checked: boolean, rowData: RowData) => boolean \|Promise<boolean>`|--|Optional, callback function before the row checked state toggles; returning `false` prevents the toggle|
|before-check-all-change|`(checked: boolean) => boolean \|Promise<boolean>`|--|Optional, callback function before the table header select-all state toggles; returning `false` prevents the toggle|
|show-overflow-tooltip|`boolean \|TooltipConfig`|false|Optional, sets the tooltip display of content cells; takes lower precedence than column config|
|show-head-overflow-tooltip|`boolean \|TooltipConfig`|false|Optional, sets the tooltip display of header cells; takes lower precedence than column config|
|show-disabled-checkbox-tooltip|`boolean \|TooltipConfig`|false|Optional, whether to show tooltip content on hover when row checking is disabled|
|show-editable-box|[ShowEditableBox](#showeditablebox)|--|Optional, when `type='editable'` for editable cells, whether to hide the editable border of certain cells on mouse hover|
|allow-header-wrap|`boolean`|false|Whether to allow the header to wrap|
|filter-btn-config|[FilterBtnConfig](#filterbtnconfig)|[DefaultFilterBtnConfig](#defaultfilterbtnconfig)|Optional, configures the bottom buttons of all multi-select filters and searches; by default only `OK` and `Cancel` are shown; takes lower precedence than column config|
|row-height|`number`|--|Optional, custom row height; takes precedence over the built-in row height of `size`, in `px`|
|selected-row-key|`string \|number`|--|Optional, the `row-key` value of the selected row in single-select mode|
|is-row-selectable|`(row: RowData) => boolean`|--|Optional, sets whether the current row can be single-selected|
|show-disabled-radio-tooltip|`boolean \|TooltipConfig`|false|Optional, whether to show tooltip content on hover when row single-selection is disabled|
|fix-row-height|`boolean`|true|Optional, whether to fix the row height|
|hide-expand-row-detail|`(row: RowData) => boolean`|--|Optional, customizes which rows do not show the row detail button|

### DataGrid Events

|Event|Callback Parameters|Description|
|:---|:---|:---|
|row-click|`Function(e: RowClickArg)`|Event triggered when a row is clicked|
|row-db-click `2.42.0`|`Function(e: RowClickArg)`|Event triggered when a row is double-clicked|
|cell-click|`Function(e: CellClickArg)`|Event triggered when a cell is clicked|
|cell-db-click `2.42.0`|`Function(e: CellClickArg)`|Event triggered when a cell is double-clicked|
|check-change|`Function(status: boolean, rowData: RowData)`|Event triggered when the row checked state changes; parameters are the current checked state and the row data|
|check-all-change|`Function(status: boolean)`|Event triggered when the header checked state changes; the parameter is the current checked state|
|expand-change|`Function(status: boolean, rowData: RowData)`|For tree tables, event triggered when the row expanded state changes; parameters are the current expanded state and the row data|
|expand-all-change|`Function(status: boolean)`|For tree tables, triggered when the expanded state of all rows changes; the parameter is the current expanded state|
|sort-change|`Function(e: SortChangeArg)`|Event triggered when sorting changes|
|load-more|`Function()`|Event triggered by lazy loading|
|expand-load-more|`Function(node: RowData, callback: (result: IExpandLoadMoreResult) => void)`|Lazy loading event triggered when a tree table expands|
|resize-start|`Function(field: string)`|Triggered when dragging a column width; the parameter is the column's field|
|resizing|`Function({field:string, width:number})`|Triggered during column width dragging; parameters are the column's field and the current column width|
|resize-end|`Function({field:string, width:number, beforeWidth:number})`|Triggered after column width dragging ends; parameters are the column's field, the current column width and the column width before dragging|
|row-drag|`Function({row: RowData, newIndex: number, oldIndex: number})`|Row drag event|
|expand-row-change|`Function(status: boolean, rowData: RowData)`|Triggered when the row detail display state changes|
|search-filter-confirm|`Function(field: string, val: { searchKey: string; checked: FilterListItem[] })`|For a filter box with `panelType='search'`, triggered when the OK button in the filter box is clicked; the returned parameter is the `field` value in the column config|
|search-filter-cancel|`Function(field: string, val: { searchKey: string; checked: FilterListItem[] })`|For a filter box with `panelType='search'`, triggered when the Cancel button in the filter box is clicked; the returned parameter is the `field` value in the column config|
|filter-toggle-change|`Function(e: FilterToggleChangeArg)`|Event triggered when the expand/collapse state of the drop-down filter box toggles|
|search-filter-clear|`Function(field: string, val: { searchKey: string; checked: FilterListItem[] })`|For a filter box with `panelType='search'`, triggered when the Clear button in the filter box is clicked; the returned parameter is the `field` value in the column config|
|scroll|`Function(e: Event)`|Table content scroll event|
|select-change|`Function(rowData: RowData)`|Event triggered when a row is single-selected|

### DataGrid Methods

|Method|Type|Description|
|:---|:---|:---|
|sort|`(key: ColumnConfig['field'], direction: 'asc' \|'desc' \|'') => void`|Sorts a column in the specified manner|
|toggleRowChecked|`(node:  RowData, status?: boolean) => void`|Toggles the checked state of the specified row; the checked state can be specified via the `status` parameter|
|toggleAllRowChecked|`(status?: boolean) => void`|Toggles the header checked state; the checked state can be specified via the `status` parameter|
|getCheckedRows|`(includeReserveData = false) => RowData[]`|Gets the checked row data; `2.43.0` adds the `includeReserveData` parameter, indicating whether to include data retained by checking|
|toggleRowExpansion|`(node: RowData, status?: boolean) => void`|Toggles the expanded state of the specified row; the expanded state can be specified via the `status` parameter|
|toggleAllRowExpansion|`(status?: boolean) => void`|Toggles the expanded state of all rows; the expanded state can be specified via the `status` parameter|
|toggleRowsExpansionToLevel|`(nodes: RowData[], level = 1, status?: boolean) => void`|Toggles the expanded state of the specified rows to a certain level; by default only the first level is expanded; the expanded state can be specified via the `status` parameter|
|refreshRowsData|`() => void`|Recalculates the row data to be displayed according to the currently passed `data`|
|clearAllSortState|`() => void`|Clears the header sort state|
|clearAllFilterState|`() => void`|Clears the header filter state|
|scrollTo|`(node: RowData, activeRow: boolean = true) => void`|Scrolls the specified row into the visible area; if the row is collapsed and hidden, its parents are automatically expanded to show the row. The second parameter specifies whether to briefly highlight the row; defaults to true|
|updateChildren|`(result: IExpandLoadMoreResult) => void`|Updates the child nodes of the specified node|
|clearFilterState|`(field: string) => void`|Pass in a column field to clear the filter of that column|
|toggleExpandRowStatus|`(node: RowData, status?: boolean) => void`|Controller for the row detail display state; the display state can be specified via the `status` parameter|
|setCellMode|`(row: RowData, field: string, mode: 'edit' \|'readonly') => void`|Updates the editing state of a cell|
|setFilterActive|`(field: string) => void`|Pass in a column field to highlight the filter of that column|
|getParentRow|`(node: InnerRowData) => InnerRowData \|undefined`|Pass in row data to get the parent node of the current row|
|getSiblingRows|`(node: InnerRowData) => InnerRowData[]`|Pass in row data to get the sibling nodes of the current row|
|updateRowData|`(node: RowData, newData: RowData) => void`|Updates row data|
|updateFilterList|`(field: string, list: FilterListItem[]) => void`|Used to update the filter list|
|updateSearchKey|`(field: string, val: string) => void`|Used to echo the search content of the filter|
|selectRow|`(node: RowData) => void`|Single-selects a row|

### DataGrid Slots

|Slot|Parameters|Description|
|:---|:---|:---|
|[field]|`{ row, rowIndex, column, cellData, cellIndex }`|Customizes cell content; `field` is the `field` in `ColumnConfig`|
|[field]-head|`{ column }`|Customizes header content; `field` is the `field` in `ColumnConfig`|
|[field]-filterMenu|[FilterMenuScope](#filtermenuscope)|Customizes the filter; `field` is the `field` in `ColumnConfig`|
|empty|--|Customizes the content displayed when there is no data|
|cellTooltip|`{ rowData:RowData, columnData: ColumnConfig }`|Customizes the tooltip content when a cell is hovered; the slot exposes the current row and column data|
|rowDetail|`{ rowData:RowData }`|Customizes row detail content. (This feature does not take effect when virtual scrolling is enabled)|
|disabledCheckboxTooltip|`{ rowData:RowData, columnData: ColumnConfig }`|Customizes the tooltip content on hover when row checking is disabled and tooltip content is shown on hover; parameters are the current row and column data|
|disabledRadioTooltip|`{ rowData:RowData, columnData: ColumnConfig }`|Customizes the tooltip content on hover when row single-selection is disabled and tooltip content is shown on hover; parameters are the current row and column data|

### Type Definitions

#### RowData

```ts
interface RowData {
  checked?: boolean; // Whether checked
  disableCheck?: boolean; // Whether checking is disabled
  children?: RowData[]; // When this field exists, the tree table is displayed by default
  expand?: boolean; // Whether to expand the row by default
  isLeaf?: boolean; // Whether it is a leaf node; when child nodes need to be loaded asynchronously in a tree table, set this parameter to false
  [k: string]: any; // Other business data
}
```

#### ColumnConfig

```ts
interface ColumnConfig {
  header: string; // Content displayed in the column header
  field: string; // Column field, used to get data from RowData to display in the cell
  width?: number | string; // Column width; a percentage can be set, and the actual cell width is calculated based on the total container width; if not set, the width is allocated automatically
  minWidth?: number | string; // Minimum column width; a percentage can be set, and the actual minimum column width is calculated based on the total container width
  maxWidth?: number | string; // Maximum column width; a percentage can be set, and the actual maximum column width is calculated based on the total container width
  type?: 'checkable' | 'index' | 'drag' | 'expandRow' | 'editable' | 'selectable'; // Column type, checkbox, index, etc.
  resizable?: boolean; // Whether drag-resizing of the column width is supported
  sortable?: boolean; // Whether sorting is enabled
  showSortIcon?: boolean; // Whether to show the inactive sort icon, shown by default
  sortMethod?: SortMethod; // Custom sort method
  filterable?: boolean; // Whether filtering is enabled
  panelType?: 'search'; // The filter box supports input-box search
  searchProps?: SearchProps; // Header filter, passes through the parameters of the Search component
  showFilterIcon?: boolean; // Whether to show the inactive filter icon, shown by default
  filterMultiple?: boolean; // The component has built-in multi-select and single-select filters, multi-select by default; configure as false to use the single-select filter
  filterList?: FilterListItem[]; // Filter list
  filterChange?: (val: { searchKey: string; checked: FilterListItem } | FilterListItem | FilterListItem[], field: string) => void; // Triggered when the filter content changes,
  filterMenu?: (scope: FilterMenuScope) => VNode; // Custom filter
  filterPosition?: Array<Placement>; // Position of the filter panel
  filterMenuClass?: string; // Pass in a style class name to customize the style of the filter panel
  filterMenuAppendToBody?: boolean; // Whether the filter panel is appended to body, defaults to true
  filterMenuAnimation?: boolean; // Whether the filter panel shows expand/collapse animations, defaults to true
  filterBtnConfig?: FilterBtnConfig; // Bottom buttons of multi-select filters and searches, showing [OK] and [Cancel] by default
  fixed?: 'left' | 'right'; // Direction to fix the column, fixed on the left or right
  showOverflowTooltip?: boolean | TooltipConfig; // Whether to display the full content of an overly long cell via Tooltip; the Tooltip can be configured; for supported configuration items, refer to TooltipConfig
  showHeadOverflowTooltip?: boolean | TooltipConfig; // Whether to display the full content of an overly long header via Tooltip; the Tooltip can be configured; for supported configuration items, refer to TooltipConfig
  headRender?: (columnConfig: ColumnConfig) => VNode; // Custom header
  cellRender?: (rowData: RowData, rowIndex: number, cellData: string, cellIndex: number, isEdit?: boolean) => VNode; // Custom cell
  helpTipsConfig?: { content?: (() => VNode) | string; popoverConfig: PopoverProps }; // Header tooltip content; PopoverProps covers all parameters of the popover component
  subColumns?: ColumnConfig[]; // Header grouping / multi-level headers
  handle?: string; // Drag handle class name
  showHeadExpandIcon?: boolean; // Whether to show the column header expand icon
  allowCellWrap?: boolean; // When adaptive row height is enabled, whether the cell content wraps automatically; wraps by default,
}
```

#### FilterListItem

Filter list item.

```ts
interface FilterListItem {
  name: string; // Displayed content
  value: any; // Corresponding value
  checked?: boolean; // Whether selected by default
}
```

#### FilterMenuScope

Parameters returned by the component for a custom filter.

```ts
interface FilterMenuScope {
  toggleFilterMenu: (status?: boolean) => void; // Expand/collapse the filter menu
  setFilterStatus: (status: boolean) => void; // Set whether the header is highlighted
}
```

#### TooltipConfig

Configuration items for displaying Tooltips for overly long content.

```ts
interface TooltipConfig {
  content?: string; // Tooltip content, defaults to the cell content
  position?: Placement[]; // Expand direction, default expand order is top, right, bottom, left
  mouseEnterDelay?: number; // Delay before showing the tooltip after mouse hover, defaults to 150ms
  enterable?: boolean; // Whether the mouse can move into the tooltip, defaults to true
  class?: string; // Custom style of the tooltip
}
```

#### ShowEditableBox

```ts
type ShowEditableBox = (e: { row: RowData; renderRowIndex: number; flattenRowIndex: number; column: ColumnConfig; columnIndex: number }) => boolean | undefined;
```

#### FilterBtnConfig

```ts
interface FilterBtnConfig {
  confirm: FilterBtnConfigItem; // OK button
  cancel: FilterBtnConfigItem; // Cancel button
  clear: FilterBtnConfigItem; // Clear button
}

interface FilterBtnConfigItem {
  show?: boolean; // Whether to show
}
```

#### DefaultFilterBtnConfig

```ts
const DefaultFilterBtnConfig = {
  confirm: { show: true },
  cancel: { show: true },
  clear: { show: false },
};
```

#### RowClickArg

Callback parameters of the row click event.

```ts
interface RowClickArg {
  row: RowData; // Row data
  renderRowIndex: number; // Index of the current row in the rendered list
  flattenRowIndex: number; // Index of the current row in all data; differs from renderRowIndex for large data sets
}
```

#### CellClickArg

Callback parameters of the cell click event.

```ts
interface CellClickArg {
  row: RowData; // Row data
  renderRowIndex: number; // Index of the current row in the rendered list
  flattenRowIndex: number; // Index of the current row in all data; differs from renderRowIndex for large data sets
  column: ColumnConfig; // Column configuration data
  columnIndex: number; // Index of the column in all data
}
```

#### SortChangeArg

Callback parameters of the sort event.

```ts
interface SortChangeArg {
  field: ColumnConfig['field']; // Column field
  direction: 'asc' | 'desc' | ''; // Current sort direction
}
```

#### FilterToggleChangeArg

Parameters of the event triggered when the expand/collapse state of the filter box toggles.

```ts
interface FilterToggleChangeArg {
  status: boolean; // Expanded or collapsed state
  field: string; // Field value of the column it belongs to
}
```

## Best Practices

- Tables are usually used together with RulePagination (a built-in-rule pagination component), unless in-table scrolling pagination is used; for usage, refer to `reference/RulePagination-rule-based pagination.md`
- When the table data is empty, use the nodata component as a placeholder `<dp-nodata message="No data found" size="sm"></dp-nodata>`
- **The table container height is expanded by the table content, and the pagination component follows immediately at the bottom right. The vertical spacing between pagination and the table is 20px.**
- Display -- when a cell has no data
- border-type is set to normal by default, and header-bg is set to true by default
- The first column and the last operation column are fixed with fix, and the header and its cell content are uniformly left-aligned
- When the table is the main body of the page, usually use shadow-type="shadowed"; only when it is inside a card/dialog should it not be set
