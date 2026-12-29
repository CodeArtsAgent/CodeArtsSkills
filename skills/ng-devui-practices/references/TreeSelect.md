# How to Use

Import in your module:

```ts
import { TreeSelectModule } from "@avenueui/ng-devui/tree-select";
```

```html
<d-tree-select
  placeholder="Standard Input"
  [treeData]="data"
  [multiple]="true"
  [expandTree]="true"
  [(ngModel)]="value"
  (ngModelChange)="showSelected($event)"
  (valueChanged)="valueChanged($event)"
  (toggleChange)="toggleChange($event)"
  (nodeToggleEvent)="nodeToggleEvent($event)"
></d-tree-select>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-tree-select-basic",
  templateUrl: "./tree-select-basic.component.html",
})
export class TreeSelectBasicComponent {
  data = [
    {
      title: "parent 1",
      id: 1,
    },
    {
      title: "parent 2",
      children: [
        {
          title: "parent 2-1",
          children: [
            {
              title: "leaf 2-1-1",
              id: 3,
            },
            {
              title: "leaf 2-1-2",
              id: 4,
            },
          ],
          id: 2,
        },
        {
          title: "parent 2-2",
          children: [
            {
              title: "leaf 2-2-1",
              id: 6,
            },
            {
              title: "leaf 2-2-2",
              id: 7,
            },
          ],
          id: 5,
        },
      ],
      id: 18,
    },
    {
      title: "parent 3",
      open: true,
      children: [
        {
          title: "leaf 3-1",
          id: 9,
        },
        {
          title: "leaf 3-2",
          disabled: true,
          id: 10,
        },
        {
          title: "leaf 3-3",
          disabled: true,
          id: 11,
        },
      ],
      id: 8,
    },
    {
      title: "parent 4",
      disabled: true,
      children: [
        {
          title: "leaf 4-1",
          id: 13,
        },
        {
          title: "leaf 4-2",
          id: 14,
        },
      ],
      id: 12,
    },
    {
      title: "parent 5",
      children: [
        {
          title: "leaf 5-1",
          id: 16,
        },
        {
          title: "leaf 5-2",
          id: 17,
        },
      ],
      id: 15,
    },
    {
      title: "LazyLoad Parent",
      isParent: true,
      isOpen: false,
      id: 20,
    },
  ];
  value = [
    {
      title: "leaf 4-2",
      id: 14,
    },
    {
      title: "leaf 4-1",
      id: 13,
    },
    {
      title: "leaf 2-1-1",
      id: 3,
    },
  ];

  showSelected($event: Event) {
    console.log("event emitted: ", $event);
  }

  valueChanged($event) {
    console.log("value changed:", $event);
  }

  toggleChange(event) {
    console.log("isOpen:", event);
  }

  nodeToggleEvent(node) {
    if (node.id === 20 && node.data.isOpen) {
      this.data[5].children = [
        {
          title: "LazyLoad leaf-1",
          id: 21,
        },
        {
          title: "LazyLoad leaf-2",
          id: 22,
        },
        {
          title: "LazyLoad leaf-3",
          id: 23,
        },
      ];
      this.data = [...this.data];
    }
  }
}
```

## d-tree-select

### d-tree-select Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|treeData|`Array`|--|Required. Source data to be displayed|[Basic Usage](demo#basic-usage)|
|placeholder|`string`|--|Optional. Placeholder string|[Basic Usage](demo#basic-usage)|
|searchPlaceholder|`string`|''|Optional. Placeholder of the search input box|[Simple Search Tree](demo#simple-search)|
|disabled|`boolean`|false|Optional. Disabled state|[Basic Usage](demo#basic-usage)|
|expandTree|`boolean`|false|Optional. Whether to automatically expand the tree|[Basic Usage](demo#basic-usage)|
|multiple|`boolean`|false|Optional. Multiple selection switch|[Basic Usage](demo#basic-usage)|
|treeNodeIdKey|`string`|'id'|Optional. Id key name|[Set Key](demo#keys)|
|treeNodeChildrenKey|`string`|'children'|Optional. children child node key name|[Set Key](demo#keys)|
|treeNodeTitleKey|`string`|'title'|Optional. title key name|[Set Key](demo#keys)|
|disabledKey|`string`|'disabled'|Optional. Key name for disabling a node|[Basic Usage](demo#basic-usage)|
|leafOnly|`boolean`|false|Optional. Whether only leaf nodes can be selected|[Leaf Nodes Only](demo#leaf-only)|
|delimiter(Deprecated)|`string`|`,`|Optional. Delimiter for selected results (used for multiple selection)|
|iconParentOpen|`string`|DefaultIcons.iconParentOpen|Optional. Icon when a tree node is expanded|[Set Node Expand/Collapse Icons](demo#icon-parent)|
|iconParentClose|`string`|DefaultIcons.iconParentClose|Optional. Icon when a tree node is collapsed|[Set Node Expand/Collapse Icons](demo#icon-parent)|
|iconLeaf|`string`|DefaultIcons.iconLeaf|Optional. Node icon|[Set Key](demo#keys)|
|closeOnNodeSelected|`boolean`|true|Optional. Switch for closing the dropdown when a node is selected (single selection only)|[Set Key](demo#keys)|
|width|`'auto' \|'~px' \|'~%'`|--|Optional. Width of the dropdown box|[Basic Usage](demo#basic-usage)|
|searchable|`boolean`|false|Optional. Whether the tree is searchable|[Simple Search Tree](demo#simple-search)|
|readyEvent|`function`|(treeSelect: TreeSelectComponent) => {}|Optional. Hook function that can be called when component initialization is complete|[Hook Called on Initialization Completion](demo#init-hooks)|
|appendTo|`string`|--|Optional. Attaches the dropdown box to the DOM selector node of the input value. When the value is empty, the dropdown box stays inside this component|[Append To Element Capability](demo#append-to-element)|
|allowUnselect|`boolean`|true|Optional. Whether deselecting an already selected item is allowed in single selection mode|[Basic Usage](demo#basic-usage)|
|iconTemplatePosition|`'before-checkbox' \|'after-checkbox'`|'before-checkbox'|Optional. Position of the custom template|[Custom List Option Icon and Selected Options](demo#custom-icon)|
|allowClear|`boolean`|false|Optional. Whether clearing selected items by clicking the clear button on the input box is allowed in single selection mode. `allowUnselect` must be `true`, otherwise the experience consistency rule will be broken. Takes effect only when `enableLabelization` is `false`|[Basic Usage](demo#basic-usage)|
|enableLabelization|`boolean`|true|Optional. Whether to enable the labelized display effect. Enabled by default to match the public cloud visual design.|[Without Labelization](demo#labelization)|
|iconTemplateInput|`TemplateRef<any>`|--|Optional. Custom icon display|[Custom List Option Icon and Selected Options](demo#custom-icon)|
|nodeTemplateInput|`TemplateRef<any>`|--|Optional. Custom tree node display|[Custom List Option Icon and Selected Options](demo#custom-icon)|
|loadingTemplateRef|`TemplateRef<any>`|--|Optional. Custom loading template||
|customItemTemplate|`TemplateRef<any>`|--|Optional. Supports customization of the displayed content of selected options|[Custom List Option Icon and Selected Options](demo#custom-icon)|
|customNoDataTemplate|`TemplateRef<any>`|--|Optional. Supports customization of the no-data display content. The template parameter isSearchResult can be used to determine whether it is a search result|[Simple Search Tree](demo#simple-search)|
|customSearchFn|`(treeData: TreeNode[], keyword: string) => boolean \|TreeNode[]`|--|Optional. Custom search function. Displays no search results when it returns true or an empty array|[Simple Search Tree](demo#simple-search)|
|customViewTemplate|`TemplateRef<any>`|--|Optional. Supports customization of the content displayed in a custom area|[Custom Area](demo#custom-template)|
|customViewDirection|`'bottom' \|'right'\|'left'`|'bottom'|Optional. Position of customViewTemplate relative to the dropdown list|[Custom Area](demo#custom-template)|
|virtualScroll|`boolean`|false|Optional. Whether to enable virtual scrolling. Commonly used in large data scenarios|[Virtual Scrolling](demo#virtual-scroll)|
|virtualScrollHeightPx|`number`|300|Optional. Sets the height of the virtual scrolling content area in `px`|[Virtual Scrolling](demo#virtual-scroll)|
|virtualScrollMinBufferPx|`number`|300|Optional. Sets the minimum buffer size in virtual scrolling in `px`. See https://material.angular.io/cdk/scrolling/overview#scrolling-over-fixed-size-items|[Virtual Scrolling](demo#virtual-scroll)|
|virtualScrollMaxBufferPx|`number`|600|Optional. Sets the maximum buffer size in virtual scrolling in `px`. See https://material.angular.io/cdk/scrolling/overview#scrolling-over-fixed-size-items|[Virtual Scrolling](demo#virtual-scroll)|
|virtualScrollItemSize|`number`|30|Optional. Sets the size of elements in virtual scrolling in `px`. See https://material.angular.io/cdk/scrolling/overview#scrolling-over-fixed-size-items|[Virtual Scrolling](demo#virtual-scroll)|
|showAnimation|`boolean`|true|Optional. Whether to enable animation||✔|
|checkableRelation|`'upward' \|'downward' \|'both' \|'none'`|'both'|Optional. Sets the check rule between parent and child nodes|[Tree Component checkableRelation](/components/zh-cn/tree/demo#check-control-tree)|
|showGlowStyle|`boolean`|true|Optional. Whether to display the hover glow effect|
|beforeAddNode|`Promise<any>`|--|Optional. Callback before adding a child node (parameter is the current node). The index of the added node can be specified in the return value|See tree component demo [Operation Buttons](demo#operation-button)|
|beforeDeleteNode|`Promise<any>`|--|Optional. Callback before deleting a node (parameter is the current node)|See tree component demo [Operation Buttons](demo#operation-button)|
|beforeNodeDrop|`Promise<any>`|--|Optional. Callback before an inner drop while dragging a child node (parameters are the currently dragged node, the node at the drop position, the drop type (`prev`, `inner`, `next`))|See tree component demo [Draggable Tree](demo#drag-and-drop-tree)|
|beforeEditNode|`Promise<any>`|--|Optional. Callback before editing a child node (parameter is the currently edited node)|See tree component demo [Operation Buttons](demo#operation-button)|
|beforeSelectNode|`Promise<any>`|--|Optional. Callback before selecting a node (parameter is the current node)|See tree component demo [Operation Buttons](demo#operation-button)|

### d-tree-select Events

|Event|Type|Description|
|---|---|---|
|valueChanged|`EventEmitter<Array<`[`TreeNode`](#treenode)`>>`|Optional. Change triggered when a node is selected. The return value is the currently selected node|[Basic Usage](demo#basic-usage)|
|toggleChange|`EventEmitter<boolean>`|Optional. Returns the dropdown open/close state|[Basic Usage](demo#basic-usage)|
|nodeToggleEvent|`EventEmitter<`[`TreeNode`](#treenode)`>`|Optional. Triggered when a node is expanded or collapsed. The return value is the triggered node|[Basic Usage](demo#basic-usage)|

## Interfaces & Type Definitions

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
