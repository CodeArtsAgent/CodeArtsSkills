# TreeSelect Tree Select

#### How to Use



## Basic Usage



```vue
<template>
  <d-tree-select
    v-model="value"
    :tree-data="data"
    expand-tree
    placeholder="Please enter"
    @value-change="onValueChange"
    @node-toggle="onNodeToggle"
  ></d-tree-select>
</template>

<script setup>
import { ref } from 'vue';

const data = ref([
  {
    label: 'parent 1',
    id: 1,
  },
  {
    label: 'parent 2',
    children: [
      {
        label: 'parent 2-1',
        children: [
          {
            label: 'leaf 2-1-1',
            id: 3,
          },
          {
            label: 'leaf 2-1-2',
            id: 4,
          },
        ],
        id: 2,
      },
      {
        label: 'parent 2-2',
        children: [
          {
            label: 'leaf 2-2-1',
            id: 6,
          },
          {
            label: 'leaf 2-2-2',
            id: 7,
          },
        ],
        id: 5,
      },
    ],
    id: 18,
  },
  {
    label: 'parent 3',
    expanded: true,
    children: [
      {
        label: 'leaf 3-1',
        id: 9,
      },
      {
        label: 'leaf 3-2',
        disableSelect: true,
        disableCheck: true,
        id: 10,
      },
      {
        label: 'leaf 3-3',
        disableSelect: true,
        disableCheck: true,
        id: 11,
      },
    ],
    id: 8,
  },
  {
    label: 'parent 4',
    disableSelect: true,
    disableCheck: true,
    children: [
      {
        label: 'leaf 4-1',
        id: 13,
      },
      {
        label: 'leaf 4-2',
        id: 14,
      },
    ],
    id: 12,
  },
]);
const value = ref([
  {
    label: 'leaf 4-2',
    id: 14,
  },
  {
    label: 'leaf 4-1',
    id: 13,
  },
  {
    label: 'leaf 2-1-1',
    id: 3,
  },
]);

const onValueChange = val => {
  console.log(val);
};

const onNodeToggle = val => {
  console.log(val);
};
</script>
```



### TreeSelect Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|[ITreeNode[]](#itreenode)|[]|The currently selected value|
|tree-data|[ITreeNode[]](#itreenode)|[]|The data source to be displayed|
|placeholder|`string`|''|Placeholder string|
|search-placeholder|`string`|''|Placeholder string of the search input box|
|search-max-length `2.38.0`|`number`|Infinity|Optional. The maximum length of input box search|
|disabled|`boolean`|false|Disabled selection state|
|allow-clear|`boolean`|false|Whether to allow clicking the clear button on the input box to clear the selected items|
|append-to-body|`boolean`|true|Whether to render the popup layer under body|
|multiple|`boolean`|true|Whether to enable multiple selection|
|expand-tree|`boolean`|false|Whether to automatically expand the tree|
|searchable|`boolean`|false|Whether the tree is searchable|
|search-delay `2.37.0`|`number`|300|The debounce delay during search, in `ms`|
|leaf-only|`boolean`|false|Whether only leaf nodes are selectable|
|enable-labelization|`boolean`|true|Whether to enable the labelized display effect|
|position `2.37.0`|[Position[]](#position)|['bottom', 'top']|Optional. The dropdown popup position, adaptive to the configured positions|
|checkable-relation|`'upward' \|'downward' \|'both' \|'none' \|'mutuallyExclusive'`|'both'|Sets the check rule for parent-child nodes|
|custom-search-fn|`(treeData: ITreeNode[], keyword: string, done: (isEmpty: boolean) => void) => void`|--|Custom search function. For asynchronous search, after the search completes, the done function can be executed to sync the search result to the component; the parameter isEmpty indicates whether the search result is empty (`added in 2.37.0`)|
|collapse-tags|`boolean`\|`number`|false|Whether to collapse the selected values into a count when there are many selected values|
|collapse-tags-tooltip|`boolean`|false|When selected values are shown collapsed, whether to show the specific values when hovering over the collapsed count|
|tooltip-max-width|`number`|300|When selected items are shown collapsed, the maximum width of the pop-up showing the specific values, in `px`|
|tooltip-class `2.37.0`|`string`|--|When selected items are shown collapsed, the class name of the popup that shows the specific values|
|menu-width|`number`|--|The width of the dropdown; by default it stays consistent with the input box width|
|loading|`boolean`|false|Whether the dropdown is in the loading state; requires the `loading` slot to customize the loading content|
|key-map|[KeyMap](#keymap)|--|Optional. Custom key names|
|tree-node-height|`number`|30|Optional. The height of a single tree node|
|overlay-class|`string`|''|Optional. Adds a class name to the popup|
|tree-height|`number`|--|Optional. Sets the height of the tree in the dropdown and enables virtual scrolling|
|size|`'sm' \|'md' \|'lg'`|'md'|Optional. Sets the component size|
|indent `2.37.0`|`string`|'16px'|Optional. Sets the indentation between tree levels|
|tag-max-width `2.38.0`|`string`|--|Optional. The maximum width of a single tag|
|auto-locate-select-node `2.38.0`|`boolean`|false|Optional. Whether to automatically locate the currently selected node when the dropdown expands; effective only in single selection and when the node has already been loaded|
|option-all `2.44.0`|`boolean`|false|Optional. Whether to support select all; effective only in multiple selection mode|

### TreeSelect Events

|Event Name|Callback Parameter|Description|
|:---|:---|:---|
|value-change|`Function(data: ITreeNode[])`|Triggered when a node is selected; the parameter is the currently selected node|
|node-toggle|`Function(data: ITreeNode)`|Triggered when a node is expanded/collapsed; the parameter is the currently triggered node|
|lazy-load|`Function(node: ITreeNode, callback: Function)`|Node lazy-load event; returns the clicked node object and the callback function|
|check-change|`Function(node: ITreeNode)`|Node checking event; the parameter is the currently operated node|
|toggle-change|`Function(status: boolean)`|The expanded/collapsed state of the dropdown; the parameter is the current state|
|tag-delete|`Function(node: ITreeNode[])`|In multiple selection scenarios, triggered when the delete button of a selected value in the input box is clicked; the parameter is the deleted node|
|check-all-change `2.44.0`|`Function()`|Event triggered when the select-all state changes|

### TreeSelect Properties/Methods

|Property/Method Name|Type|Description|
|:---|:---|:---|
|treeInstance|`Object`|Optional. The tree component instance|
|toggle|`(status?: boolean) => void`|Optional. Toggle the expanded state of the dropdown panel; the expanded state can be specified via status|
|toggleNode|`(node)=>void`|Optional. Expand/collapse a tree node; same as the toggleNode method of the tree component|
|clearSearch|`() => void`|Optional. Clears the content of the search box|

### TreeSelect Slots

|Slot Name|Description|Parameter|
|:---|:---|:---|
|content|Customize tree node content; returns the node data|`{ nodeData }`|
|icon|Customize the expand/collapse icon; returns the node data and the expand/collapse method|`{ nodeData, toggleNode }`|
|customTopView `2.41.0`|Customize the area above the tree structure|--|
|customBottomView `2.44.0`|Customize the area below the tree structure|--|
|noData|Customize the content displayed when the search result is empty|--|
|loading|Customize the content displayed during loading|--|
|selected `2.44.0`|Customize the content displayed for the selected item|`{ nodeData }`|

### Type Definitions

#### ITreeNode

```ts
interface ITreeNode {
  id?: number | string; // Node id
  label?: string; // Display name of the node
  checked?: boolean; // Whether the node is checked
  expanded?: boolean; // Whether the node is expanded
  disableSelect?: boolean; // Whether the node cannot be selected
  disableCheck?: boolean; // Whether the node cannot be checked
  children?: ITreeNode[]; // Child nodes
  isLeaf?: false; // Whether it is a leaf node
}
```

#### KeyMap

```ts
interface KeyMap {
  id?: string;
  label?: string;
  children?: string;
}
```

#### Position

```ts
type Position =
  | 'top'
  | 'right'
  | 'bottom'
  | 'left'
  | 'top-start'
  | 'top-end'
  | 'right-start'
  | 'right-end'
  | 'bottom-start'
  | 'bottom-end'
  | 'left-start'
  | 'left-end';
```
