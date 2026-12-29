# Tree

A component that presents a nested structure.

#### How to Use



## Basic Usage

Demonstrates the presentation of a nested tree structure, connecting lines, expand/collapse, click-to-select, and other features. The animation effect depends on the height of tree nodes; the default height is `30px`. When customizing tree nodes, it is recommended to explicitly set the tree node height to ensure the animation displays correctly.



```vue
<template>
  <d-tree :data="data"></d-tree>
</template>
<script setup>
import { ref } from 'vue';

const data = ref([
  {
    label: 'Parent node 1',
    children: [
      {
        label: 'Parent node 1-1',
        children: [{ label: 'Leaf node 1-1-1' }],
      },
      { label: 'Leaf node 1-2' },
    ],
  },
  { label: 'Leaf node 2' },
]);
</script>
```



### Tree Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|data|[ITreeNode\[\]](#itreenode)|[]|Optional. Tree structure data|
|check|[ICheck](#icheck)|false|Optional. Whether to enable the check feature|
|operate|`boolean`|false|Optional. Whether to enable the operation buttons|
|key-map|[KeyMap](#keymap)|--|Optional. Custom key names|
|click-unselected|`boolean`|true|Optional. After a node is selected, whether clicking again deselects it|
|indent|`string`|'16px'|Optional. Sets the indentation of leaf nodes|
|show-animation|`boolean`|true|Optional. Whether to show the expand/collapse animation|
|node-draggable|`boolean`|false|Optional. Whether nodes are draggable|
|drop-type|[IDropType](#idroptype)|`{ dropPrev: true, dropNext: true, dropInner: true }`|Optional. Configures the node drop positions|
|beforeDrop|`Function`|--|Optional. Determines whether to perform the corresponding operation before a drag-and-drop release|
|node-height|`number`|30|Optional. The height of a single tree node|
|height|`number`|-|Optional. Sets whether to enable virtual scrolling|
|before-add `2.41.0`|`(node: IInnerTreeNode) => IBeforeAddNode`|--|Optional. After the operation buttons are enabled, executes before a node is added; allows customizing the node to be added|
|hide-checkbox `2.41.0`|`(node: IInnerTreeNode) => boolean`|--|Optional. After the check feature is enabled, controls whether to hide the checkbox of a single node|
|multiple-limit `2.41.0`|`number`|--|Optional. Only effective when `check='none'`; limits the maximum number of selections|
|show-disable-check-tooltip `2.43.0`|[ITooltipConfig](#itooltipconfig)|--|Optional. Configures the tooltip content displayed when node checking is disabled|

### Tree Events

|Event Name|Callback Parameter|Description|
|:---|:---|:---|
|toggle-change|`Function(node)`|Callback event for node expand/collapse; returns the selected node object|
|check-change|`Function(node)`|Callback event for node checking; returns the selected node object|
|check-all-change|`Function(status)`|Callback event for select all/deselect all; returns the current selection status|
|select-change|`Function(node)`|Callback event for node selection; returns the selected node object|
|node-click|`Function(node)`|Node click event; returns the clicked node object|
|lazy-load|`Function(node, callback)`|Node lazy-load event; returns the clicked node object and the callback function|
|node-drag-start|`Function(node, callback)`|Callback for the node drag-start event; returns the drag event, the dragged node object, and the callback function|
|node-drop|`Function({node, type}, callback)`|Node drop event; returns the clicked node object, the drop event type `(prev \|next \|drop \|none)`<br>and the callback function|
|add-node `2.44.0`|`Function({node})`|Event triggered when the add icon is clicked; returns the hovered node|
|delete-node `2.44.0`|`Function({node})`|Event triggered when the delete icon is clicked; returns the deleted node|

### Tree Slots

|Slot Name|Description|
|:---|:---|
|default|Custom node|
|content|Custom node content|
|icon|Custom expand/collapse button|
|loading|Custom loading content displayed when a node is lazy-loading|
|empty|Custom content displayed when there is no data or no data after searching|
|disableCheckTooltip `2.43.0`|Custom tooltip content displayed when checking is disabled|

### Tree Type Definitions

#### ITreeNode

```ts
interface ITreeNode {
  label: string;
  id?: string;
  children?: ITreeNode[];

  selected?: boolean;
  checked?: boolean;
  expanded?: boolean;

  disableSelect?: boolean;
  disableCheck?: boolean;
  disableToggle?: boolean;
}
```

#### IDropType

```ts
interface IDropType {
  dropPrev?: boolean;
  dropNext?: boolean;
  dropInner?: boolean;
}
```

#### ICheck

```ts
type ICheck = boolean | 'upward' | 'downward' | 'both' | 'mutuallyExclusive' | 'none';
```

#### KeyMap

```ts
interface KeyMap {
  id?: string;
  label?: string;
  children?: string;
}
```

#### IBeforeAddNode

```ts
interface IBeforeAddNode {
  id?: string | number; // Unique id of the node; can be mapped to another field name via key-map
  label?: string; // The content displayed for the node; can be mapped to another field name via key-map
  selected?: boolean; // Whether the node is selected (single selection)
  checked?: boolean; // Whether the node is checked (checkbox selection)
  disableSelect?: boolean; // Whether node selection is disabled
  disableCheck?: boolean; // Whether node checking is disabled
  [k: string]: any;
}
```

#### ITooltipConfig

```ts
interface ITooltipConfig {
  content?: string; // Tooltip content
  position?: Placement[]; // Position of the tooltip
  class?: string; // Custom tooltip style
}
```

### treeFactory

`treeFactory` exposes some data and methods internally from the component; it is used when customizing the tree structure.

```ts
type TreeFactory = {
  // The flattened data; see IInnerTreeNode in the table below
  treeData: Ref<IInnerTreeNode[]>;

  // Get the node level
  getLevel: (node: IInnerTreeNode) => number;

  // Get the child nodes of a node
  getChildren: (
    node: IInnerTreeNode,
    config?: {
      expanded?: boolean; // Whether to get data only from expanded nodes
      recursive?: boolean; // Whether to get non-direct child nodes
    },
  ) => IInnerTreeNode[];

  // Get all descendant nodes of a node after flattening
  getFlattenChildren: (node: IInnerTreeNode) => IInnerTreeNode[];

  // Get the last of all descendant nodes of a node after flattening
  getLastChild: (node: IInnerTreeNode) => IInnerTreeNode | undefined;

  // Get the parent node of a node
  getParent: (node: IInnerTreeNode) => IInnerTreeNode;

  // Get the virtual root node; note that this node is only used to handle the node structure relationship and is not actually existing data
  getTreeRoot: () => IInnerTreeNode;

  // Get the nodes that are currently in the expanded state
  getExpendedTree: () => ComputedRef<IInnerTreeNode[]>;

  // Get the index of a node in the flattened data structure
  getIndex: (node: IInnerTreeNode) => number;

  // Set the property value of a node
  setNodeValue: (node: IInnerTreeNode, key: keyof IInnerTreeNode, value: valueof<IInnerTreeNode>) => void;

  // Expand a node and trigger the `toggle-change` event
  expandNode: (node: IInnerTreeNode) => void;

  // Collapse a node and trigger the `toggle-change` event
  collapseNode: (node: IInnerTreeNode) => void;

  // Expand/collapse a node
  toggleNode: (node: IInnerTreeNode) => void;

  // Expand all nodes
  expandAllNodes: () => void;

  // Toggle several nodes to the expanded state at a certain level; by default only the first level is expanded, and the expanded state can be specified via `status`. `2.43.0+`
  toggleNodesToLevel: (nodes: IInnerTreeNode[], level = 1, status?: boolean) => void;

  // Select (single selection) and trigger the `select-change` event
  selectNode: (node: IInnerTreeNode) => void;

  // Deselect (single selection) and trigger the `select-change` event
  deselectNode: (node: IInnerTreeNode) => void;

  // Select/deselect (single selection) and trigger the `select-change` event; when clickUnselected is true, deselection is allowed
  toggleSelectNode: (node: IInnerTreeNode, clickUnselected?: boolean) => void;

  // Get the selected node (single selection)
  getSelectedNode: () => IInnerTreeNode;

  // Check and trigger the `check-change` event
  checkNode: (node: IInnerTreeNode) => void;

  // Uncheck and trigger the `check-change` event
  uncheckNode: (node: IInnerTreeNode) => void;

  // Check/uncheck and trigger the `check-change` event; the check status can be specified via `status`, and the `status` parameter is supported in 2.41.0+
  toggleCheckNode: (node: IInnerTreeNode, status?: boolean) => void;

  // Select all/deselect all; the selection status can be specified via the status parameter, and the `check-all-change` event is triggered. Supported in 2.37.0 and later versions
  toggleAllNodeChecked: (status?: boolean) => void;

  // Get the checked nodes
  getCheckedNodes: () => Promise<IInnerTreeNode[]>;

  // Disable node selection
  disableSelectNode: (node: IInnerTreeNode) => void;

  // Disable node checking
  disableCheckNode: (node: IInnerTreeNode) => void;

  // Disable node expand/collapse
  disableToggleNode: (node: IInnerTreeNode) => void;

  // Enable node selection
  enableSelectNode: (node: IInnerTreeNode) => void;

  // Enable node checking
  enableCheckNode: (node: IInnerTreeNode) => void;

  // Enable node expand/collapse
  enableToggleNode: (node: IInnerTreeNode) => void;

  // Display merged when a node has only one child node
  mergeTreeNodes: () => void;

  // Lazy-load the child nodes of a node
  lazyLoadNodes: (node: IInnerTreeNode) => void;

  // Search nodes; the parameters are the search keyword and the search options; see SearchFilterOption in the table below
  searchTree: (target: string, option: SearchFilterOption) => void;

  // Get a node by id; can pass a node id or an object containing the node id property
  getNode: (node: IInnerTreeNode | string) => IInnerTreeNode | undefined;

  // Insert a node; if there is a reference node, insert before it; otherwise, insert at the end of the parent node's child content
  insertBefore: (parentNode: IInnerTreeNode, node: IInnerTreeNode, referenceNode?: IInnerTreeNode) => void;

  // Remove the selected node
  removeNode: (node: IInnerTreeNode) => void;

  // Automatically expand and scroll to a node; supported in 2.37.0 and later versions
  scrollTo: (node: IInnerTreeNode) => void;

  // Update child nodes; supported in 2.38.0 and later versions
  updateChildren: (result: LazyNodeResult) => void;

  // Get the nested data structure based on the current tree structure, 2.43.0+
  generateTree: () => ITreeNode[];
};
```

#### IInnerTreeNode

```ts
interface IInnerTreeNode extends ITreeNode {
  level: number;
  idType?: 'random';
  parentId?: string;
  isLeaf?: boolean;
  parentChildNodeCount?: number;
  currentIndex?: number;
  loading?: boolean; // Whether the node shows loading
  childNodeCount?: number; // The number of child nodes of this node
  isMatched?: boolean; // Whether this node matches during search filtering
  childrenMatched?: boolean; // Whether any child node matches during search filtering
  isHide?: boolean; // Whether this node is hidden after filtering
  matchedText?: string; // The matched text of the node (needs to be highlighted)
}
```

#### SearchFilterOption

```ts
interface SearchFilterOption {
  isFilter: boolean; // Whether it is a filtered node
  filterNodeMethod: (node: IInnerTreeNode) => boolean; // Customize whether to filter a node; supported in 2.37.0 and later versions
  matchKey?: string; // The field name in the node used for search filtering matching
  pattern?: RegExp; // The regular expression used for matching during search filtering
  filterChildren?: boolean; // Whether to filter child nodes; supported in 2.38.0 and later versions
  filterParent?: boolean; // Whether to filter parent nodes; supported in 2.43.0+
}
```

#### LazyNodeResult

```ts
interface LazyNodeResult {
  node: IInnerTreeNode; // The parent node, i.e. which node's child nodes need to be updated
  treeItems: ITreeNode[]; // Child nodes
}
```
