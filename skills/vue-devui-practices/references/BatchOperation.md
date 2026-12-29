# BatchOperation

A batch operation box used with tables and the like.

## Basic Usage

After multiple rows are selected in the table, the number of selected items and the available batch operation buttons are displayed below.

```vue
<template>
  <d-data-grid ref="dataGridRef" :data="tableData" :columns="columnData" @checkChange="onCheckChange" @checkAllChange="onCheckAllChange"></d-data-grid>
  <dp-batch-op
    :isShowBatchOp="checkedRowData.length > 0"
    :ops="ops"
    :key="attr.includes('sticky')"
    :selectNumber="checkedRowData.length"
    :show-ops-limit="showOpsLimit || undefined"
    :type="attr.includes('compact') ? 'compact' : 'normal'"
    :is-sticky="attr.includes('sticky')"
    @close="uncheckAll"
    @batch-op="batchOp"
  ></dp-batch-op>
</template>

<script>
import { defineComponent, ref, h } from 'vue';

export default defineComponent({
  setup() {
    const columnData = ref([
      { type: 'checkable', width: 200 },
      { field: 'firstName', header: 'First Name', width: 200 },
      { field: 'lastName', header: 'Last Name', width: 200 },
      { field: 'gender', header: 'Gender', width: 200 },
      { field: 'date', header: 'Date of birth', width: 200 },
    ]);
    const tableData = ref([
      { firstName: 'Mark', lastName: 'Otto', date: '1990/01/11', gender: 'Male' },
      { firstName: 'Jacob', lastName: 'Thornton', gender: 'Female', date: '1990/01/12', checked: true },
      { firstName: 'Danni', lastName: 'Chen', gender: 'Male', date: '1990/01/13', checked: true },
      { firstName: 'green', lastName: 'gerong', gender: 'Male', date: '1990/01/14', disableCheck: true },
    ]);

    const dataGridRef = ref(null);

    const onCheckChange = (checkStatus, rowData) => {
      if (checkStatus) {
        checkedRowData.value.push(rowData);
      } else {
        checkedRowData.value = checkedRowData.value.filter(item => item.firstName !== rowData.firstName);
      }
    };

    const onCheckAllChange = checkStatus => {
      if (checkStatus) {
        checkedRowData.value = [...tableData.value];
      } else {
        checkedRowData.value = [];
      }
    };

    const checkedRowData = ref(tableData.value.filter(item => item.checked));
    const ops = [
      { name: 'Copy', styleClassName: 'icon-copy-new', type: 'copy' },
      { name: 'Edit', styleClassName: 'icon-edit-3', type: 'edit' },
      { name: 'Export', styleClassName: 'icon-export-o', type: 'export', disabled: true, disabledTip: () => h('span', 'The selected items include items that do not support export') },
      { name: 'Baseline', styleClassName: 'icon-baseline', type: 'baseline' },
      { name: 'Change', styleClassName: 'icon-switch', type: 'change' },
      { name: 'Collaborative Release', styleClassName: 'icon-app-download', type: 'issue' },
      { name: 'Delete', styleClassName: 'icon-codehub-delete-op', type: 'delete' },
    ];

    const uncheckAll = () => {
      dataGridRef.value?.toggleAllRowChecked(false);
    };

    const batchOp = ({ type, data }) => {
      console.log(type, data);
    };

    const attrOptions = ref(['compact', 'sticky']);
    const attr = ref([]);
    const showOpsLimit = ref(4);

    return {
      tableData,
      columnData,
      onCheckChange,
      onCheckAllChange,
      ops,
      checkedRowData,
      dataGridRef,
      uncheckAll,
      batchOp,
      attr,
      attrOptions,
      showOpsLimit,
    };
  },
});
</script>
```



### BatchOperation Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|isShowBatchOp|`boolean`|false|Required. Whether to show the batch operation box.|
|movable|`boolean`|true|Optional. Whether the batch operation box can be dragged.|
|zIndex|`number`|1000|Optional. The z-index value of the batch operation box.|
|selectNumber|`number`|--|Optional. The number of batch operation data items.|
|opDataItems|`any[]`|[]|Optional. The data items to be operated on, returned in the `batch-op` event.|
|ops|[`IOpTypeInterface`](#ioptypeinterface)`[]`|[]|Optional. The operation buttons in the batch operation box.|
|showOpsLimit|`number`|--|Optional. The maximum number of operation buttons displayed; the excess is collapsed into a More button. For the default display, see Rules.|
|isSticky|`boolean`|false|Optional. Whether to fix at the bottom of the page.|
|type|`'normal' \|'compact'`|'normal'|Optional. Normal type or compact type.|
|showSelectedModal|`boolean`|false|Optional. Whether the batch edit dialog drills down.|
|selectedTableData|`Record<string, any>[]`|[]|Optional. The drill-down table data for the batch edit dialog.|

### BatchOperation Events

|Event|Callback Parameters|Description|
|:---|:---|:---|
|close|`Function()`|Fired when the close button on the right is clicked.|
|batch-op|`Function(e: { type: string, data: any })`|Fired when an operation button is clicked.|
|popover-toggle-change|`Function(type: IOpTypeInterface['type'], status: boolean)`|Fired when the popup menu's expanded/collapsed state changes.|
|popover-confirm|`Function(type: IOpTypeInterface['type'])`|Fired when OK is clicked in the popup menu.|
|modalBack|`Function()`|Fired when the back button at the title is clicked after drilling down in the batch edit dialog.|
|deleteSelectTableRow|`Function(e: { row: Record<string, any>; type: IOpTypeInterface['type'] })`|Fired when a table row's data is deleted after drilling down in the batch edit dialog.|
|modalToggleChange|`Function(type: IOpTypeInterface['type'], status: boolean)`|Fired when the open state of the batch edit dialog changes.|
|modalConfirm|`Function(type: IOpTypeInterface['type'])`|Fired when OK is clicked in the batch edit dialog.|

### BatchOperation Slots

|Slot|Parameters|Description|
|:---|:---|:---|
|custom|`--`|Custom operation area.|
|[type]|`--`|Custom content of the popover menu; the value of `type` is a value of the `IOpTypeInterface['type']` type.|

### BatchOperationAlertPanel Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|selectedCount|`number`|0|Optional. The number of selected items.|
|notEligibleCount|`number`|0|Optional. The count box for items that do not meet the conditions.|
|dataList|[AlertDataRow[]](#alertdatarow)|[]|Optional. The list of data in the warning state.|

### BatchOperationAlertPanel Events

|Event|Callback Parameters|Description|
|:---|:---|:---|
|view|`Function()`|Fired when View is clicked.|
|refresh|`Function()`|Fired when Refresh is clicked.|
|deleteRow|`Function(e: { row: AlertDataRow })`|Fired when a table row's data is deleted.|

### BatchOperationAlertPanel Slots

|Slot|Parameters|Description|
|:---|:---|:---|
|title|`{ rowData: AlertDataRow; cellData: string }`|Custom content of the title column.|
|notEditableField|`{ rowData: AlertDataRow; cellData: string }`|Custom content of the non-editable field column.|
|notEditableReason|`{ rowData: AlertDataRow; cellData: string }`|Custom content of the non-editable reason column.|

### Interfaces & Type Definitions

#### IOpTypeInterface

```ts
export interface IOpTypeInterface {
  name: string;
  styleClassName: string;
  type: string | 'delete'; // 'delete' is a built-in type that represents delete and is displayed in the delete color
  disabled?: boolean;
  disabledTip?: string | (() => VNode);
  popoverConfig?: OpPopoverConfig; // When this parameter is configured, clicking the option pops up a menu
  modalConfig?: OpModalConfig; // When this parameter is configured, clicking the option pops up the batch edit dialog
}
```

#### OpPopoverConfig

```ts
interface OpPopoverConfig {
  title: string;
  class?: string;
}
```

#### OpModalConfig

```ts
interface OpModalConfig {
  selectedTableColumns: SelectedTableColumn[]; // Column configuration of the drill-down table in the batch edit dialog
  class?: string;
}
```

#### SelectedTableColumn

```ts
interface SelectedTableColumn {
  field: string; // Column field, used to take data from the row data to display in the cell
  header: string; // Display content of the column header
  cellRender?: (rowData: Record<string, any>) => VNode; // Custom cell
  width?: string | number; // Column width
}
```

#### AlertDataRow

```ts
interface AlertDataRow {
  title: string; // Title
  notEditableField: string; // Non-editable field
  notEditableReason: string; // Non-editable reason
  [key: string]: any; // Other business data
}
```
