# How to Use

Import in your module:

```ts
import { TreeModule } from '@avenueui/ng-devui/tree';
```

```html
<d-operable-tree
  [tree]="data"
  [draggable]="true"
  [canActivateMultipleNode]="true"
  [dropType]="dropType"
  [beforeNodeDrop]="beforeNodeDrop"
  (nodeDragStart)="dragStart($event)"
  (nodeOnDrop)="onDrop($event)"
  (nodeToggled)="showNode($event)"
>
</d-operable-tree>
```

```typescript
import { ChangeDetectorRef, Component } from '@angular/core';

@Component({
  selector: 'd-draggable',
  templateUrl: './draggable.component.html',
})
export class DraggableComponent {
  transferData: string;
  data = [
    {
      title: 'parent node 1',
    },
    {
      title: 'parent node 2',
      open: true,
      items: [
        {
          title: 'leaf node 2-1',
          open: true,
          items: [
            {
              title: 'leaf node 2-1-1',
            },
            {
              title: 'leaf node 2-1-2',
            },
          ],
        },
        {
          title: 'leaf node 2-2',
          items: [
            {
              title: 'leaf node 2-2-1',
            },
            {
              title: 'leaf node 2-2-2',
            },
          ],
        },
      ],
    },
    {
      title: 'parent node 3',
      open: true,
      items: [
        {
          title: 'leaf node 3-1',
        },
        {
          title: 'leaf node 3-2',
        },
      ],
    },
    {
      title: 'parent node 4',
      open: true,
      items: [
        {
          title: 'leaf node 4-1',
        },
        {
          title: 'leaf node 4-2',
        },
      ],
    },
    {
      title: 'parent node 5',
      open: true,
      items: [
        {
          title: 'leaf node 5-1',
        },
        {
          title: 'leaf node 5-2',
        },
      ],
    },
  ];
  dropType = {
    dropPrev: true,
    dropNext: true,
    dropInner: true,
  };

  constructor(private changeDetectorRef: ChangeDetectorRef) {}

  beforeNodeDrop = (dragNodeId, dropNodeId, dropType, dragNodeIds) => {
    console.log(dropType);
    return new Promise((resolve) => {
      console.log('dragNodeId: ' + dragNodeId);
      console.log('dropNodeId: ' + dropNodeId);
      /* if canActivateMultipleNode is true */
      console.log('dragNodeIds: ' + dragNodeIds);
      resolve(undefined);
    });
  };

  onDrop(data) {
    console.log('drop', data);
    this.transferData = data.event.dataTransfer.getData('Text');
  }

  dragStart(event) {
    console.log('dragStart', event);
  }

  showNode(node) {
    console.log('toggle', node);
  }
}
```

## d-tree

### d-tree Parameters

#### Basic tree without add, delete, or modify operations

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|tree|`Array<`[`ITreeItem`](#itreeitem)`>`|--|Required. Renders the tree based on the passed data|[Basic Usage](demo#basic-usage)|
|treeNodeIdKey|`string`|'id'|Optional. Id key name, used to identify the uniqueness of a node|[Custom Key Names](demo#custom-key)|
|treeNodeChildrenKey|`string`|'items'|Optional. Key name of the child node array|[Custom Key Names](demo#custom-key)|
|treeNodeTitleKey|`string`|'title'|Optional. Key name of the data displayed by the node|[Custom Key Names](demo#custom-key)|
|checkboxDisabledKey|`string`|'disabled'|Optional. Key name that disables node checkbox selection|[Custom Key Names](demo#custom-key)|
|selectDisabledKey|`string`|'disabled'|Optional. Key name that disables node selection|[Custom Key Names](demo#custom-key)|
|toggleDisabledKey|`string`|'disableToggle'|Optional. Key name that disables expanding and collapsing of a node|[Custom Key Names](demo#custom-key)|
|iconParentOpen|`string`|--|Optional. Custom icon when a parent node is expanded|[Custom Icon](demo#custom-icon)|
|iconParentClose|`string`|--|<font color="red"> Carries an XSS injection risk and will be deprecated soon. Consumers must protect themselves according to their own scenarios.</font> Optional. Custom icon when a parent node is collapsed|[Custom Icon](demo#custom-icon)|
|iconLeaf|`string`|--|<font color="red"> Carries an XSS injection risk and will be deprecated soon. Consumers must protect themselves according to their own scenarios.</font> Optional. Custom leaf node icon|[Custom Icon](demo#custom-icon)|
|treeNodesRef|`TemplateRef<any>`|--|Optional. Custom display template for nodes|
|loadingTemplateRef|`TemplateRef<any>`|--|Optional. Custom loading template|[Node Lazy Loading](demo#custom-loading)|
|virtualScroll|`boolean`|false|Optional. Whether to enable virtual scrolling, used to handle large data volumes|[Operable Tree with Large Data](demo#virtual-scroll)|
|itemSize|`number`|30|Optional. Base count after virtual scrolling is enabled|
|virtualScrollHeight|`string`|'800px'|Optional. Sets the tree height in virtual scrolling|[Operable Tree with Large Data](demo#virtual-scroll)|
|minBufferPx|`number`|600|Optional. Sets the minimum buffer size in virtual scrolling. See https://material.angular.io/cdk/scrolling/overview#scrolling-over-fixed-size-items|[Operable Tree with Large Data](demo#virtual-scroll)|
|maxBufferPx|`number`|900|Optional. Sets the maximum buffer size in virtual scrolling. See https://material.angular.io/cdk/scrolling/overview#scrolling-over-fixed-size-items|[Operable Tree with Large Data](demo#virtual-scroll)|
|showAnimation|`boolean`|true|Optional. Whether to display animation|[Without Animation](demo#without-animation)|✔|
|indent|`string`|'16px'|Optional. Sets the indentation between tree levels|[Basic Usage](demo#basic-usage)||
|operatorAlign|`'start'\|'end'`|'start'|Optional. Sets the alignment of tree node operation buttons|[Custom Icon](demo#custom-icon)||

## d-tree Events

|Parameter|Type|Description|
|---|---|---|
|nodeSelected|`EventEmitter<`[`TreeNode`](#treenode)`>`|Optional. Callback when a node is selected; returns the data of the currently selected node|[Basic Usage](demo#basic-usage)|
|nodeDblClicked|`EventEmitter<`[`TreeNode`](#treenode)`>`|Optional. Callback when a node is double-clicked; returns the data of the currently operated node|[Custom Key Names](demo#custom-key)|
|nodeRightClicked|`EventEmitter<{event:MouseEvent,node:`[`TreeNode`](#treenode)`}>`|Optional. Callback when a node is right-clicked; returns the data of the currently operated node and the mouse event|[Custom Key Names](demo#custom-key)|
|nodeToggled|`EventEmitter<`[`TreeNode`](#treenode)`>`|Optional. Callback when a node is expanded or collapsed; returns the data of the currently operated node|[Basic Usage](demo#basic-usage)|
|afterTreeInit|`EventEmitter<Dictionary<`[`TreeNode`](#treenode)`>>`|Optional. Callback event after tree nodes are generated; returns the information of all nodes in the current tree. Mostly used in large data scenarios to perform specific operations after rendering is complete|Same as [Operable Tree with Large Data](demo#virtual-scroll) of d-operable-tree|

## d-operable-tree

### d-operable-tree Parameters

#### Supports add, delete, and modify button operations on hover or selection

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|tree|`Array<`[`ITreeItem`](#itreeitem)`>`|--|Required. Renders the tree based on the passed data|[Custom Key Names](demo#custom-key)|
|treeNodeIdKey|`string`|'id'|Optional. Id key name, used to identify the uniqueness of a node|[Custom Key Names](demo#custom-key)|
|treeNodeChildrenKey|`string`|'items'|Optional. Key name of the child node array|[Custom Key Names](demo#custom-key)|
|treeNodeTitleKey|`string`|'title'|Optional. Key name of the data displayed by the node|[Custom Key Names](demo#custom-key)|
|checkboxDisabledKey|`string`|'disabled'|Optional. Key name that disables node selection by checkbox|[Custom Key Names](demo#custom-key)|
|selectDisabledKey|`string`|'disabled'|Optional. Key name that disables node selection|[Custom Key Names](demo#custom-key)|
|toggleDisabledKey|`string`|'disableToggle'|Optional. Key name that disables expanding and collapsing of a node|[Custom Key Names](demo#custom-key)|
|iconParentOpen|`string`|--|Optional. Custom icon when a parent node is expanded|[Custom Icon](demo#custom-icon)|
|iconParentClose|`string`|--|<font color="red"> Carries an XSS injection risk and will be deprecated soon. Consumers must protect themselves according to their own scenarios.</font> Optional. Custom icon when a parent node is collapsed|[Custom Icon](demo#custom-icon)|
|iconLeaf|`string`|--|<font color="red"> Carries an XSS injection risk and will be deprecated soon. Consumers must protect themselves according to their own scenarios.</font> Optional. Custom leaf node icon|[Custom Icon](demo#custom-icon)|
|checkable|`boolean`|true|Optional. Whether to display checkboxes, i.e. whether it is multiple-selection mode||
|addable|`boolean`|false|Optional. Whether to display the add-child-node button|[Operation Buttons](demo#operation-button)|
|editable|`boolean`|false|Optional. Whether to display the edit-child-node button|[Operation Buttons](demo#operation-button)|
|deletable|`boolean`|false|Optional. Whether to display the delete-child-node button|[Operation Buttons](demo#operation-button)|
|draggable|`boolean`|false|Optional. Whether tree nodes support drag and drop operations|[Draggable Tree](demo#drag-and-drop-tree)|
|checkboxInput|[`ICheckboxInput`](#icheckboxinput)|{}|Optional. Sets the related properties of checkboxes||
|canActivateNode|`boolean`|true|Optional. Whether nodes can be selected. When false, clicking a node triggers the nodeChecked event instead of the nodeSelected event||
|canActivateParentNode|`boolean`|true|Optional. Whether parent nodes can be selected. When false, clicking a node triggers the nodeToggled event instead of the nodeSelected event||
|canActivateMultipleNode|`boolean`|false|Optional. Whether multiple nodes can be selected while holding ctrl or shift. Used with canActivateNode and canActivateParentNode|[Draggable Tree](demo#drag-and-drop-tree)|
|iconTemplatePosition|`string`|--|Optional. Sets the icon position. Options: `'before-checkbox'` or `'after-checkbox'`|[Custom Icon](demo#custom-icon)|
|checkableRelation|`'upward' \|'downward' \|'both' \|'none'`|'both'|Optional. Sets the check rule between parent and child nodes|[Control Parent-Child Check Relation](demo#check-control-tree)|
|beforeAddNode|`Promise<any>`|--|Optional. Callback before adding a child node (parameter is the current node). The index of the added node can be specified in the return value|[Operation Buttons](demo#operation-button)|
|beforeDeleteNode|`Promise<any>`|--|Optional. Callback before deleting a node (parameter is the current node)|[Operation Buttons](demo#operation-button)|
|beforeNodeDrop|`Promise<any>`|--|Optional. Callback before an inner drop while dragging a child node (parameters are the currently dragged node, the node at the drop position, the drop type (`prev`, `inner`, `next`))|[Draggable Tree](demo#drag-and-drop-tree)|
|beforeEditNode|`Promise<any>`|--|Optional. Callback before editing a child node (parameter is the currently edited node)|[Operation Buttons](demo#operation-button)|
|beforeSelectNode|`Promise<any>`|--|Optional. Callback before selecting a node (parameter is the current node)|[Operation Buttons](demo#operation-button)|
|postAddNode|`Promise<any>`|--|Optional. Callback after adding a node (parameter is the added node)|[Operation Buttons](demo#operation-button)|
|dropType|[`IDropType`](#idroptype)|--|Optional. Sets the drop position during dragging. `dropPrev` places before the node, `dropNext` places after the node, `dropInner` places inside the node|[Draggable Tree](demo#drag-and-drop-tree)|
|virtualScroll|`boolean`|false|Optional. Whether to enable virtual scrolling, used to handle large data volumes|[Operable Tree with Large Data](demo#virtual-scroll)|
|itemSize|`number`|30|Optional. Base count after virtual scrolling is enabled|
|virtualScrollHeight|`string`|'800px'|Optional. Sets the tree height in virtual scrolling|[Operable Tree with Large Data](demo#virtual-scroll)|
|minBufferPx|`number`|600|Optional. Sets the minimum buffer size in virtual scrolling. See https://material.angular.io/cdk/scrolling/overview#scrolling-over-fixed-size-items|[Operable Tree with Large Data](demo#virtual-scroll)|
|maxBufferPx|`number`|900|Optional. Sets the maximum buffer size in virtual scrolling. See https://material.angular.io/cdk/scrolling/overview#scrolling-over-fixed-size-items|[Operable Tree with Large Data](demo#virtual-scroll)|
|disableMouseEvent|`boolean`|false|Optional. Sets whether to disable mouse enter and leave events. Mainly used to handle the case where hovering over the dropdown content fails when appendTobody is used|[Custom Icon](demo#custom-icon)|
|showAnimation|`boolean`|true|Optional. Whether to display animation|[Without Animation](demo#without-animation)|✔|
|loadingTemplateRef|`TemplateRef<any>`|--|Optional. Custom loading template|
|treeNodesRef|`TemplateRef<any>`|--|Optional. Custom display template for nodes|
|indent|`string`|'16px'|Optional. Sets the indentation between tree levels|[Basic Usage](demo#basic-usage)||

## d-operable-tree Events

|Parameter|Type|Description|
|---|---|---|
|nodeSelected|`EventEmitter<`[`TreeNode \|TreeNode[]`](#treenode)`>`|Optional. Callback for node click events; returns the data of the currently selected node|[Basic Usage](demo#basic)|
|nodeDblClicked|`EventEmitter<`[`TreeNode`](#treenode)`>`|Optional. Callback when a node is double-clicked; returns the data of the currently operated node||
|nodeRightClicked|`EventEmitter<{event:MouseEvent,node:`[`TreeNode`](#treenode)`}>`|Optional. Callback when a node is right-clicked; returns the data of the currently operated node and the mouse event||
|nodeDeleted|`EventEmitter<`[`TreeNode`](#treenode)`>`|Optional. Callback for node deletion events; returns the data of the currently deleted node||
|nodeToggled|`EventEmitter<`[`TreeNode`](#treenode)`>`|Optional. Callback for node expand/collapse events; returns the data of the currently operated node||
|nodeChecked|`EventEmitter<`[`TreeNode`](#treenode)`>`|Optional. Callback for node check events; returns the data of all checked nodes|
|currentNodeChecked|`EventEmitter<`[`TreeNode`](#treenode)`>`|Optional. Callback for node check events; returns the data of the currently checked node|
|nodeEdited|`EventEmitter<`[`TreeNode`](#treenode)`>`|Optional. Callback for node title editing events; returns the data of the currently edited node|[Operation Buttons](demo#operation-button)|
|editValueChange|`EventEmitter<{ value: string, callback: Function }>`|Optional. Callback for data changes while editing a node; returns the validated value. Validation error tips can be shown by calling the callback function in the returned value (callback takes two parameters: `errTips` is the error message and `errTipsPosition` is the popup position of the message)|[Operation Buttons](demo#operation-button)|
|nodeOnDrop|`EventEmitter<{ event: DragEvent, treeNode:`[`TreeNode`](#treenode)`, dropType:`[`IDropType`](#idroptype)`}>`|Optional. Callback for node onDrop events (drop of any draggable element); returns the drag event, the data of the node at the drop position, and the drop type (`prev`,`inner`,`next`)|[Draggable Tree](demo#drag-and-drop-tree)|
|nodeDragStart|`EventEmitter<{ event: DragEvent, treeNode:`[`TreeNode`](#treenode)`, treeNodes?:`[`TreeNode[]`](#treenode)`}>`|Optional. Callback for node dragStart events; returns the drag event and the currently dragged node; in multiple selection, returns an array of dragged nodes|[Draggable Tree](demo#drag-and-drop-tree)|
|afterTreeInit|`EventEmitter<Dictionary<`[`TreeNode`](#treenode)`>`|Optional. Callback event after tree nodes are generated; returns the information of all nodes in the current tree. Mostly used in large data scenarios to perform specific operations after rendering is complete|[Operable Tree with Large Data](demo#virtual-scroll)|

**Note**

- `treeNodeIdKey`: Used as the unique representation of a node. By default `id` is used. If nodes do not need to be loaded asynchronously, it can be omitted, and the component automatically assigns a unique identifier
- `treeNodeChildrenKey`: Used to represent the children name of the passed data's child nodes. Defaults to `items`
- `checkboxDisabledKey`: Used to identify whether a child node is selectable. Defaults to `disabled` as the identifier
- `treeNodeTitleKey`: Used to identify the key of the field displayed by the node. Defaults to `title`
- `checkboxInput`: Used to set related properties for checkboxes. Its default value is `{ color: 'F38826' }`, ~~the disableType property is used to uniformly set the disableType of all child nodes~~.

## Interfaces & Type Definitions

### TreeFactory API

The component provides a TreeFactory. You can obtain the following methods from a TreeFactory instance to perform operations:
Reference: [Common TreeFactory Functions](demo#tree-factory)

```ts

`treeRoot`: Gets the whole tree

`mapTreeItems({treeItems,parentId, treeNodeChildrenKey = 'items',treeNodeIdKey = 'id',checkboxDisabledKey = 'disabled',
 selectDisabledKey = 'disableSelect',toggleDisabledKey = 'disableToggle',treeNodeTitleKey = 'title'})`: Converts the original treeItems data into TreeNodes required by the component and adds them to the specified parent node. Commonly used for lazy loading and other functions

`getNodeById(id: number | string): TreeNode`: Gets the node information by id and returns it

`getCompleteNodeById(id: number | string): TreeNode`: Gets the node information by id, including the node's id and parentId

`addChildNode(parentNode:TreeNode,childNode:TreeNode,index?)`: Adds the specified child node to the specified parent node. The position of the child node can be controlled by index

`deleteNodeById(id: number | string)`:  Deletes the specified node by id

`toggleNodeById(id: number | string)`: Expands or collapses the specified node by id

`openNodesById(id: number | string) `: Expands the specified node by id

`closeNodesById(id: number | string, closeChildren = false)`: Collapses the specified node by id. The value of closeChildren determines whether child nodes need to be collapsed

`disabledNodesById(id: number | string)`: Makes the checkbox of a node unselectable by id

`checkNodesById(id: number | string, checked: boolean, checkableRelation: 'upward' | 'downward' | 'both' | 'none' = 'both'): Array<Object> `:
 Determines the check state of the specified node by id. checkableRelation can be passed to control the check relation between parent and child nodes. Returns all checked nodes

`getCheckedNodes()`: Returns all nodes whose check state is true

`getDisabledNodes()`: Returns all nodes that are prohibited from checking

`activeNodeById(id: number | string)`: Makes the state of the specified node active by id

`getChildrenById(id: number | string): Array<TreeNode> `: Gets the child nodes of the specified node by id and returns an array of child nodes

`startLoading(id: number | string)`: Makes the specified node display the loading state by id

`endLoading(id: number | string)`: Closes the loading state of the specified node by id

`searchTree(target: string, hideUnmatched = false, keyword='title', pattern?:RegExp)`:
 Searches the tree for nodes matching the target field. hideUnmatched controls whether to hide unmatched nodes; keyword controls which keyword to search in; pattern controls how target is matched

`hideNodeById(id: number | string, hide: boolean)`: Hides or shows a node by id

`deactivateAllNodes()`: Deactivates the active state of all nodes

`checkAllNodes(checked:boolean)`: Determines the check state of all nodes according to checked

`mergeTreeNodes(targetNode:TreeNode)`: Passes the node that needs to be merged for display; defaults to the whole tree. This operation merges parent nodes that have only one child node, used to optimize tree display. This method changes the parent-child relationships of tree nodes and can only be used when the tree is read-only. If nodes change dynamically, call this method again each time after modifying the source data

`getNodeIndex(node: TreeNode)`: Gets the position of the specified node within its parent node

`editNodeTitle(id: number | string)`: Edits the specified node by id

`disableAllNodesChecked(disable:boolean = true)`: Prohibits modification of the check state of all nodes

`disableAllNodesSelected(disable:boolean = true)`: Prohibits modification of the select state of all nodes

`disableAllNodesToggled(disable:boolean = true)`: Prohibits modification of the expand/collapse state of all nodes

`transferToTreeNode(originNode, parentId = undefined,
    treeNodeChildrenKey?,
    treeNodeIdKey?,
    checkboxDisabledKey?,
    selectDisabledKey?,
    toggleDisabledKey?,
    treeNodeTitleKey?)`: Converts the original node into a tree node

`toggleAllNodes(toggle:boolean = true)`: When toggle is true, expands all nodes; when false, collapses all nodes

```

### Instance Methods

```ts
`scrollToId(id: number | string)` Scrolls the tree to the specified id node position (centering the view)
```

### Custom Templates

Parameters related to custom additional icons are as follows

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|iconTemplatePosition|`'before-checkbox' \|'after-checkbox'`|'after-checkbox'|Optional. Sets the position where the icon is placed. `before-checkbox` places it before the checkbox, `after-checkbox` places it after the checkbox|[Custom Icon](demo#custom-icon)|
|iconTemplate|`TemplateRef<any>`|--|Optional. Custom icon display|[Custom Icon](demo#custom-icon)|
|nodeTemplate|`TemplateRef<any>`|--|Optional. Custom tree node display|[Custom Icon](demo#custom-icon)|
|operatorTemplate|`TemplateRef<any>`|--|Optional. Custom operation icon area|[Custom Icon](demo#custom-icon)|
|statusTemplate|`TemplateRef<any>`|--|Optional. Custom status and other information|[Custom Icon](demo#custom-icon)|

```xml
<ng-template #iconTemplate let-node="node" let-completeNode="completeNode">
</ng-template>
<ng-template #nodeTemplate let-node="node" let-completeNode="completeNode">
</ng-template>
<ng-template #operatorTemplate let-node="node">
</ng-template>
<ng-template #statusTemplate let-node="node">
</ng-template>
```

**Note**
The `node` parameter in `let-node="node"` in iconTemplate and nodeTemplate does not include id and parentId. Use `completeNode` in `let-completeNode="completeNode"`

### ITreeItem

```ts
export interface ITreeItem {
  title: string; // Node display name
  open?: boolean; // Whether the node is expanded
  loading?: boolean; // Whether the node displays loading
  isMatch?: boolean; // Whether the node matches in search scenarios
  items?: ITreeItem[]; // Child nodes of the node
  isParent?: boolean; // Whether the node is a parent node, controls whether the expand/collapse button appears
  data?: any; // Storage for additional node data
  id?: any; // Node id
  isHide?: boolean; // Whether the node is hidden
  isActive?: boolean; // Whether the node is in the selected state
  isChecked?: boolean; // Whether the node is in the checked state
  halfChecked?: boolean; // Whether the node is in the half-checked state
  showCheckbox?: boolean; // Whether to display the checkbox. Commonly used when parent nodes only serve as categories and are not operable
  disabled?: boolean; // Whether the node is prohibited from checking
  disableAdd?: boolean; // Whether the node is prohibited from adding
  disableEdit?: boolean; // Whether the node is prohibited from editing
  disableDelete?: boolean; // Whether the node is prohibited from deleting
  disableSelect?: boolean; // Whether the node is prohibited from selecting
  disableToggle?: boolean; // Whether the node is prohibited from expanding/collapsing
  [prop: string]: any;
}
```

### ICheckboxInput

```ts
export interface ICheckboxInput {
  color?: string;
}
```

### IDropType

```ts
export interface IDropType {
  dropPrev?: boolean; // Whether dropping before the node is allowed
  dropNext?: boolean; // Whether dropping after the node is allowed
  dropInner?: boolean; // Whether dropping inside the node to become its child node is allowed
}
```

### TreeNode

```ts
export class TreeNode implements ITreeNodeData {
  constructor(public id, public parentId, public data) {}
}

export interface ITreeNodeData {
  id?: number | string;
  parentId?: number | string;
  title?: string;
  isOpen?: boolean;
  data?: any;
  isParent?: boolean;
  loading?: boolean;
  isMatch?: boolean;
  isHide?: boolean;
  isActive?: boolean;
  isChecked?: boolean;
  disabled?: boolean;

  [prop: string]: any;

  children?: [];
}
```
