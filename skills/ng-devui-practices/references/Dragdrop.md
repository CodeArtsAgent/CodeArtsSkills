# How to Use

Import it in the module:

```typescript
import { DragDropModule } from "@avenueui/ng-devui/dragdrop";
```

```html
<div>
  <div>
    <div>
      <div>Draggable Item</div>
      <div>
        <ul>
          <li
            dDraggable
            *ngFor="let item of list1"
            [dragScope]="'default-css'"
            [dragData]="{ item: item, parent: list1 }"
            [ngClass]="{ disabled: item.disabled }"
            [disabled]="item.disabled"
            (dragStartEvent)="log($event)"
            (dragEndEvent)="log($event)"
            (dropEndEvent)="log($event)"
          >
            {{ item.name }}
          </li>
        </ul>
      </div>
    </div>
  </div>
  <div>
    <div
      dDroppable
      [dropScope]="'default-css'"
      (dropEvent)="onDrop($event, list2)"
      (dragEnterEvent)="log($event)"
      (dragOverEvent)="log($event)"
      (dragLeaveEvent)="log($event)"
    >
      <div>Drop Area With Sortable Function</div>
      <div>
        <ul dSortable>
          <li
            dDraggable
            *ngFor="let item of list2"
            [dragScope]="'default-css'"
            [dragHandleClass]="'drag-handle'"
            [dragData]="{ item: item, parent: list2 }"
          >
            {{ item.name }}
          </li>
        </ul>
      </div>
    </div>
  </div>
  <div>
    <div
      dDroppable
      [dropScope]="'default-css'"
      (dropEvent)="onDrop($event, list3)"
      (dragEnterEvent)="log($event)"
      (dragOverEvent)="log($event)"
      (dragLeaveEvent)="log($event)"
    >
      <div>Drop Area Without Sortable Function</div>
      <div>
        <ul>
          <li
            dDraggable
            *ngFor="let item of list3"
            [dragScope]="'default-css'"
            [dragHandleClass]="'drag-handle'"
            [dragData]="{ item: item, parent: list3 }"
          >
            <div>{{ item.name }}</div>
          </li>
        </ul>
      </div>
    </div>
  </div>
</div>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
  styleUrls: ["./basic.component.scss"],
})
export class BasicComponent {
  list1 = [
    { name: "Visual Studio Code" },
    { name: "WebStorm" },
    { name: "Sublime" },
    { name: "Atom (disable dragging)", disabled: true },
  ];
  list2 = [];
  list3 = [];

  onDrop(e: any, targetArray) {
    console.log(e);
    let index = e.dropIndex;
    const fromIndex = e.dragFromIndex;
    const item = e.dragData.item;
    if (-1 !== index) {
      /* When reordering within the same container and dragging downward, the index is 1 position larger */
      if (-1 !== fromIndex && index > fromIndex) {
        index--;
      }
      targetArray.splice(
        index,
        0,
        fromIndex === -1 ? item : targetArray.splice(fromIndex, 1)[0]
      );
    } else {
      targetArray.push(item);
    }
    if (fromIndex === -1) {
      this.removeItem(item, e.dragData.parent);
    }
  }

  removeItem(item: any, list: Array<any>) {
    const index = list.map((e) => e.name).indexOf(item.name);
    list.splice(index, 1);
  }

  log(...v) {
    console.log(...v);
  }
}
```

## dragdrop

Provides the dDraggable and dDroppable (dSortable) directives

## dDraggable Directive

### dDraggable Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|dragData|`any`|--|Optional. The data passed to the `DropEvent` event.|[Basic Usage](demo#basic-usage)|
|dragScope|`string \|Array<string>`|'default'|Optional. Restricts the drop location; must match the corresponding `dropScope`|[Basic Usage](demo#basic-usage)|
|dragOverClass|`string`|--|Optional. The CSS of the dragged element during dragging|[Drag Entity Element Follow](demo#drag-entity-elements-to-follow)|
|dragHandle|`string`|--|Optional. A CSS selector for the draggable content. Only elements matching the CSS selector can respond to drag events. Note that this is a CSS selector, e.g. `'.title, .title > *'`,`'#header'`, `'.title *:not(input)'`|||
|dragHandleClass|`string`|'drag-handle'|Optional. The CSS class name added to the element that the CSS selector of the draggable content matches; the first element matching the CSS selector gets this CSS class|[Basic Usage](demo#basic-usage)|
|disabled|`boolean`|false|Optional. Controls whether the current element is draggable. false means yes, true means no|[Basic Usage](demo#basic-usage)|
|enableDragFollow|`boolean`|false|Optional. Whether to enable entity element follow (more effects such as shadows can be added)|[Drag Entity Element Follow](demo#drag-entity-elements-to-follow)|
|dragFollowOptions|`{appendToBody?: boolean}`|--|Optional. Configuration for controlling entity dragging|[Drag Entity Element Follow](demo#drag-entity-elements-to-follow)|
|dragFollowOptions.appendToBody|`boolean`|false|Optional. Controls where the cloned element of entity dragging is inserted. The default false inserts it at the end of all children of the source element's parent; setting it to true appends it to body. See Note 1|[Drag Entity Element Follow](demo#drag-entity-elements-to-follow)|
|originPlaceholder|`{show?: boolean; tag?: string; style?: {cssProperties: string]: string}; text?: string; removeDelay?: number;}`|--|Optional. Sets the source placeholder, used to occupy the original position of the dragged element|[Source Placeholder](demo#source-placeholder)|
|originPlaceholder.show|`boolean`|true|Optional. Whether to display. By default, it is displayed if originPlaceholder has an Input; it can be turned off in special cases|
|originPlaceholder.tag|`string`|'div'|Optional. The tag name to use. By default, originPlaceholder uses 'div'; it can be replaced in special cases|
|originPlaceholder.style|`Object`|--|Optional. Pass a style object, where the key is the style property and the value is the style value|[Source Placeholder](demo#source-placeholder)|
|originPlaceholder.text|`string`|--|Optional. The text in the placeholder|[Source Placeholder](demo#source-placeholder)|
|originPlaceholder.removeDelay|`number`|--|Optional. Used when the source placeholder should be removed after a delay following the drag, which is convenient for animations. The unit is ms|[Source Placeholder](demo#source-placeholder)|
|dragIdentity|`any`|--|Optional. Used for restoring during virtual scrolling. During virtual scrolling, elements are removed (when overflowing the viewport) and then regenerated to restore them (when returning to the viewport), so a unique identifier is needed to restore the original drag event listeners, source placeholders, etc.|
|dragItemParentName|`string`|--|Optional. A selector name used together with dragItemChildrenName to truncate invisible list elements during dragging to improve performance. Queries elements matching dragItemChildrenName within the selector matching dragItemParentName, usually looking up items in a list, and removes items beyond the visible range when cloning|None|
|dragItemChildrenName|`string`|--|Optional. A selector name used together with dragItemParentName to truncate invisible list elements during dragging to improve performance. For the function, see the description of dragItemParentName|None|

Note 1: Usage scenario of appendToBody in dragFollowOptions: when the parent object of the source position will be destroyed after the drag leaves, the clone needs to be attached to body to prevent it from being destroyed. By default, the style of the entity cloned to body is guaranteed to be correct by copying styles, but some styles and attributes that deeply depend on DOM node position may fail, and some styles need to be adjusted manually.

### dDraggable Events

|Event|Type|Description|
|---|---|---|---|
|dragStartEvent|`EventEmitter<DragEvent>`|The DragStart event when the drag begins|[Basic Usage](demo#basic-usage)|
|dragEndEvent|`EventEmitter<DragEvent>`|The DragEnd event when the drag ends|[Basic Usage](demo#basic-usage)|
|dropEndEvent|`EventEmitter<DragEvent>`|The Drop event when the drop ends|[Basic Usage](demo#basic-usage)|

For details of Drag DOM Events: [DragEvent](https://developer.mozilla.org/en-US/docs/Web/API/DragEvent)

### batchDrag Auxiliary Directive

Usage: dDraggable batchDrag

#### dDraggable batchDrag Properties

|Name|Type|Default|Description|
|---|---|---|---|---|
|batchDragGroup|`string`|'default'|Optional. The batch drag group name; different group names|
|batchDragActive|`boolean`|false|Optional. Whether to add the element to the batch drag group. See Note 1.|[Batch Drag](demo#batch-drag-and-drop)|
|batchDragLastOneAutoActiveEventKeys|`Array<key in DragEvent>`|['ctrlKey']|Optional. Determines, through dragging, whether to activate batch selection drag events. See Note 2.|
|batchDragStyle|`Array<badge\|stack>`|['badge', 'stack']|Optional. The effect of batch dragging. badge means a count number in the upper right corner, and stack means a stacking effect; it is effective if the string is in the array|[Batch Drag](demo#batch-drag-and-drop)|

Note 1: When `batchDragActive` is `true`, the element is added to the group. The addition order is the order in which it becomes true; the one added first comes before in the array. The first element determines the batch group name. If the group name of a later added element is inconsistent with that of the earlier one, the latter cannot join.
Note 2: The default value of `batchDragLastOneAutoActiveEventKeys` is ['ctrlKey'], meaning the last element can be automatically added to the batch drag group by holding down the ctrl key while dragging it. The condition is that the ctrlKey in the dragStart event is true. Currently only true/false is supported. This parameter is an array; it takes effect if any one property value is true, and can be used to declare keys for different operating systems.

#### dDraggable batchDrag Events

|Name|Type|Description|
|---|---|---|
|batchDragActiveEvent|`EventEmitter<{el: Element, data: any}>`|The element has been added to the batch drag group through dragging; notifies the outside to select the element|[Batch Drag](demo#batch-drag-and-drop)|

## dDroppable Directive

### dDroppable Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|dropScope|`string \|Array<string>`|'default'|Optional. Restricts the drop area; corresponds to dragScope|[Basic Usage](demo#basic-usage)|
|dragOverClass|`string`|--|Optional. The CSS applied to the drop element during dragover|
|placeholderStyle|`Object`|{backgroundColor: '#6A98E3', opacity: '.4'}|Optional. When sorting is allowed, used for placeholder display|[Source Placeholder](demo#source-placeholder)|
|placeholderText|`string`|''|Optional. When sorting is allowed, used for the text inside the placeholder display|
|allowDropOnItem|`boolean`|false|Optional. When sorting is allowed, allows dropping onto an element, so that dragging in a tree structure can make the item a child node of an element|[Multi-Level Tree Drag](demo#multi-level-tree-drag)|
|dragOverItemClass|`string`|--|Optional. Only effective when `allowDropOnItem` is `true`. Adds a style to the hit element after dropping onto it is allowed|[Multi-Level Tree Drag](demo#multi-level-tree-drag)|
|nestingTargetRect|`{height?: number, width?: number}`|--|Optional. Used to correct the parent item height being expanded when there are nested lists. Here height and width are the parent item's own height (for vertical dragging) and width (for horizontal dragging)|[Multi-Level Tree Drag](demo#multi-level-tree-drag)|
|defaultDropPosition|`'closest' \|'before' \|'after'`|'closest'|Optional. Sets the drop position when dropping in the droppable area but not in the list area. `'closest'` places it nearby, `'before'` adds it to the head of the list, and `'after'` adds it to the tail of the list|[External Drop Position](demo#external-location)|
|dropSortCountSelector|`string`|--|Optional. When sorting in a container with sortable, the selector name of the content to count; can be used to filter out elements that should not be counted|
|dropSortVirtualScrollOption|`{totalLength?: number; startIndex?: number;}`|--|Optional. Used to return the correct dropIndex in a virtual scrolling list. Accepts totalLength, the real total length of the list, and startIndex, the index within the list of the first dom displayed in the current sorting area|
|switchWhileCrossEdge|`boolean`|false|Optional. Whether to enable the algorithm of swapping positions immediately upon crossing. Cannot be used together with allowDropOnItem; when allowDropOnItem is true, this rule is invalid|
|placeholderTag|`string`|'div'|Optional. The element tag used for placeholder display|

### dDroppable Events

|Event|Type|Description|
|---|---|---|
|dragEnterEvent|`EventEmitter<DragEvent>`|The dragenter event when a drag element enters|[Basic Usage](demo#basic-usage)|
|dragOverEvent|`EventEmitter<DragEvent>`|The dragover event when a drag element is over the drop area|[Basic Usage](demo#basic-usage)|
|dragLeaveEvent|`EventEmitter<DragEvent>`|The dragleave event when a drag element leaves|[Basic Usage](demo#basic-usage)|
|dropEvent|`EventEmitter<`[`DropEvent`](#dropevent)`>`|The event received when an element is dropped, where nativeEvent is the native drop event and the rest are described in the definition comments|[Basic Usage](demo#basic-usage)|

### DropEvent

```typescript
type DropEvent = {
  nativeEvent: any; // The native drop event
  dragData: any; // The dragData data of the drag element
  dropSubject: Subject<any>; //The Subject of the drop event
  dropIndex?: number; // The index of the drop position in the list
  dragFromIndex?: number; // The index of the drag element in the original list; note that it is invalid with virtual scrolling data
  dropOnItem?: boolean; // Whether it was dropped onto an element, used with allowDropOnItem
};
```

## dSortable Directive

Specifies the DOM parent container that needs to participate in sorting (because drop only limits the draggable area, and the actual rendering is controlled by the user)

### dSortable Parameters

|Name|Type|Default|Description|
|---|---|---|---|
|dSortDirection|`'v' \|'h'`|'v'|'v' vertical sorting, 'h' horizontal sorting|
|dSortableZMode|`boolean`|false|Whether it is z-mode wrap-around sorting; see Note 1|

Note 1: z-mode self sorting ultimately goes by the main direction. If sorting left to right wraps at the end of a row, vertical sorting + z mode must be used, because the final data goes top to bottom while only local data goes left to right.

### dDropScrollEnhanced Parameters

|Name|Type|Default|Description|
|---|---|---|---|
|direction|[`DropScrollDirection`](#dropscrolldirection), i.e. `'v'\|'h'`|'v'|The scroll direction: vertical scroll `'v'`, horizontal scroll `'h'`|[Drag Scroll Container Enhancement](demo#drag-and-roll-container-enhancement)|
|responseEdgeWidth|`string \|((total: number) => string)`|'100px'|The width of the edge that responds to auto scrolling. For a function, the passed-in value is the relative width of the list container in the same direction|[Drag Scroll Container Enhancement](demo#drag-and-roll-container-enhancement)|
|speedFn|[`DropScrollSpeedFunction`](#dropscrolldirection)|Built-in function|The speed function; see remarks|
|minSpeed|`DropScrollSpeed`, i.e. `number`|50|The minimum response speed. When the function calculates a speed lower than this, the minimum speed is used|
|maxSpeed|`DropScrollSpeed`, i.e. `number`|1000|The maximum response speed. When the function calculates a speed higher than this, the maximum speed is used|
|viewOffset|{forward?: [`DropScrollAreaOffset`](#dropScrollAreaOffset); backward?: `DropScrollAreaOffset`;}|--|Sets the offset of the drag area, used for certain position corrections|
|dropScrollScope|`string\|Array<string>`|--|The scope allowed to trigger scrolling. If not configured, all scopes are accepted by default; if configured, scrolling is only triggered when the draggable's `dragScope` and `dropScrollScope` match|[Drag Scroll Container Enhancement](demo#drag-and-roll-container-enhancement)|
|backSpaceDroppable|`boolean`|true|Whether to also allow dropping onto the specific droppable elements below the scroll panel while scrolling the panel. Defaults to true; when set to false, dropping cannot happen while scrolling|

Remarks: The default speedFn function is `(x: number) => Math.ceil((1 - x) * 18) * 100`, where the passed number `x` is the percentage of the mouse position's distance from the edge relative to the full response width.
The final speed is speedFn(x), but not less than the minimum speed `minSpeed` or greater than the maximum speed `maxSpeed`.

Related type definitions:

#### DropScrollDirection

```typescript
export type DropScrollDirection = "h" | "v";
```

#### DropScrollSpeed

```typescript
export type DropScrollEdgeDistancePercent = number; // unit: 1
export type DropScrollSpeed = number; // Unit: px/s
export type DropScrollSpeedFunction = (
  x: DropScrollEdgeDistancePercent
) => DropScrollSpeed;
```

#### DropScrollAreaOffset

```typescript
export type DropScrollAreaOffset = {
  left?: number;
  right?: number;
  top?: number;
  bottom?: number;
  widthOffset?: number;
  heightOffset?: number;
};

export enum DropScrollOrientation {
  forward, // Forward, right/bottom
  backward, // Backward, left/up
}

export type DropScrollTriggerEdge = "left" | "right" | "top" | "bottom";
```

`DropScrollAreaOffset` is only effective for the primary and secondary positioning edges; forward means scrolling toward the right or down, backward means scrolling toward the left or up

|direction|`v` vertical scroll|`h` horizontal scroll|
|---|---|---|
|forward down or right|`left` ,`bottom`|`top` ,`right`|
|backward left or up|`left`,`top`|`top`,`left`|

### dDropScrollEnhancedSide Auxiliary Directive

If scroll bars are needed in both directions at the same time, use dDropScrollEnhancedSide together with dDropScrollEnhanced. The parameter list is the same as the dDropScrollEnhanced directive; the only difference is direction: if it is `'v'`, the actual direction of the side auxiliary directive is `'h'`.

|Name|Type|Default|Description|
|---|---|---|---|
|direction|`DropScrollSpeed`, i.e. `'v'\|'h'`|'v'|The scroll direction: vertical scroll `'v'`, horizontal scroll `'h'`|
|responseEdgeWidth|`string \|((total: number) => string)`|'100px'|The width of the edge that responds to auto scrolling. For a function, the passed-in value is the relative width of the list container in the same direction|
|speedFn|`DropScrollSpeedFunction`|Built-in function|The speed function; see remarks|
|minSpeed|`DropScrollSpeed`, i.e. `number`|50|The minimum response speed. When the function calculates a speed lower than this, the minimum speed is used|
|maxSpeed|`DropScrollSpeed`, i.e. `number`|1000|The maximum response speed. When the function calculates a speed higher than this, the maximum speed is used|
|viewOffset|{forward?: `DropScrollAreaOffset`; backward?: `DropScrollAreaOffset`;}|--|Sets the offset of the drag area, used for certain position corrections|
|dropScrollScope|`string\|Array<string>`|--|The scope allowed to trigger scrolling. If not configured, all scopes are accepted by default; if configured, scrolling is only triggered when the draggable's `dragScope` and `dropScrollScope` match|
|backSpaceDroppable|`boolean`|true|Whether to also allow dropping onto the specific droppable elements below the scroll panel while scrolling the panel. Defaults to true; when set to false, dropping cannot happen while scrolling|

## Using the `dDraggable` & `dDroppable` Directives

```html
<ul>
  <li dDraggable>Coffee</li>
  <li dDraggable>Tea</li>
  <li dDraggable>Milk</li>
</ul>
```

```html
<div dDroppable>
  <p>Drop items here</p>
</div>
```

## CSS

Both the `dDraggable` & `dDroppable` directives take `[dragOverClass]` as input.
Provides the hover style during drag and drop. Note that it is a `string`

```html
<div dDroppable [dragOverClass]="'drag-target-border'">
  <p>Drop items here</p>
</div>
```

## Restricting the Drop Area

Use [dragScope] and [dropScope] to restrict the drag area; both can be a string or an array. Items can only be dropped where the drag and drop areas match

```html
<ul>
  <li dDraggable [dragScope]="'drink'">Coffee</li>
  <li dDraggable [dragScope]="'drink'">Tea</li>
  <li dDraggable [dragScope]="'meal'">Biryani</li>
  <li dDraggable [dragScope]="'meal'">Kebab</li>
  ...
</ul>
```

```html
<div dDroppable [dropScope]="'drink'" [dragOverClass]="'drag-target-border'">
  <p>Only Drinks can be placed in this container</p>
</div>

<div
  dDroppable
  [dropScope]="['drink', 'meal']"
  [dragOverClass]="'drag-target-border'"
>
  <p>Meals and Drinks can be placed in this container</p>
</div>
```

## Passing Data

`dDraggable` can pass data to `droppable` with [dragData]
`dDroppable` receives data with the `(dropEvent)` event

```html
<ul>
  <li
    dDraggable
    *ngFor="let item of items"
    [dragData]="item"
  >
    {{item.name}}
  </li>
</ul>

<div dDroppable (dropEvent)="onItemDrop($event)">
  <div>Drop Items here</div>
  <div>
    <li *ngFor="let item of droppedItems">
      {{item.name}}
    </li>
  </div>
</div>
```

```typescript
export class Component {
  items = [
    { name: "Apple", type: "fruit" },
    { name: "Carrot", type: "vegetable" },
    { name: "Orange", type: "fruit" },
  ];

  onItemDrop(e: any) {
    // Get the dropped data here
    this.droppedItems.push(e.dragData);
  }
  constructor() {}
}
```

## Drag Handle

A drag handle can specify the element that actually responds to draggable events instead of the draggable itself
This parameter must be a string; it is actually a CSS selector

```html
<li dDraggable [dragHandle]="'.drag-handle'">
  Only .drag-handle can respond to drag events to drag the li
  <div>
    <i aria-hidden="true"></i>
  </div>
</li>
```

## Asynchronous DropEnd, Notifying the Drag Element

`dDraggable` has a `dropEndEvent` event. This event is not a browser default event but a custom event and is not triggered automatically by the component. To trigger it, use the dropSubject in the parameters of the `dDroppable` `dropEvent` event. When the dropEndEvent event on the drag element needs to be triggered, call dropSubject.next(params), usually after the API returns, for example:

```html
<ul>
  <li
    dDraggable
    *ngFor="let item of items;let i=index;"
    (dropEndEvent)="dropEnd($event, i)"
    [dragData]="item"
  >
    {{item.name}}
  </li>
</ul>

<div dDroppable (dropEvent)="onItemDrop($event)">
  <div>Drop Items here</div>
  <div>
    <li *ngFor="let item of droppedItems">
      {{item.name}}
    </li>
  </div>
</div>
```

```js
export class Component {
  onItemDrop(e: any) {
    ajax.onSuccess(() => {
      e.dropSubject.next(params); // Only now is dropEnd of dragComponent triggered, and params corresponds to $event of onDropEnd;
    });
  }
  constructor() {}
}
export class dragComponent {
  onDropEnd($event, i) {}
}
```

## Coordinated Dragging, Used for 2D Dragging and Cross-Dimension Dragging Scenarios

### Coordinated Drag dDragSync

Used for dDraggle objects and objects that will be dragged away at the same time.

### dDragSync Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|dDragSync|`string`|''|Required. The group name of the drag sync. It is invalid when empty or an empty string, and does not sync with other content|[2D Drag and Drag Preview](demo#2D-drag-and-drop-preview)|

### Coordinated Drop dDropSortSync

Used for dDroppable objects and sortable areas with the same sortable structure as inside the droppable. Note that for the dDroppable object, dDropSortSync is registered on the same object as the dDroppable object; others without dDroppable are placed in the sorting area.

### dDropSortSync Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|dDropSortSync|`string`|''|Required. The group name of the drop sync. It is invalid when empty or an empty string, and does not sync with other content|[2D Drag and Drag Preview](demo#2D-drag-and-drop-preview)|
|dDropSyncDirection|`'v'\|'h'`|'v'|Optional. Orthogonal to the direction of dSortable|

## Coordinated Listening Box dDragDropSyncBox

Used to count the common ancestor of dDragSync and dDropSortSync.
It has no parameters; simply place it in the common counting area.

## Drag Preview, Used for Scenarios Where the Drag Preview Needs to Be Replaced

## Drag Preview dDragPreview

Needs to be used with dDraggable; it is the template of the dragged object when dragging

### dDragPreview Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|dDragPreview|`TemplateRef<any>`|--|Required. The template reference of the preview|[2D Drag and Drag Preview](demo#2D-drag-and-drop-preview)|
|dragPreviewData|`any`|--|Optional. Custom data, which will be obtained via template variables|
|dragPreviewOptions|`{ skipBatchPreview : boolean}`|--|Optional. Preview options|
|dragPreviewOptions.skipBatchPreview|`boolean`|false|Optional. Preview option: whether to skip the style processing of batch preview. Recommended for those who handle the batch drag preview template themselves|

### Variables Available in the dDragPreview Template

|Variable|Type|Description of Meaning|
|---|---|---|
|data|`any`|The dragPreviewData data passed in from the drag preview|
|draggedEl|`HTMLElement`|The dragged DOM element|
|dragData|`any`|The dragData data carried by the dragged element|
|batchDragData|`Array<any>`|The array of dragData data of the objects dragged in a batch, including the dragData of the dragged element, with dragData at the first position|
|dragSyncDOMElements|`Array<HTMLElement>`|The DOM elements dragged in coordination, excluding the DOM element pointed to by draggedEl|

## Drag Preview Auxiliary Clone Node d-drag-preview-clone-dom-ref

Can restore a cloned DOM object from a node reference as the preview

|Parameter|Type|Default|Description|
|---|---|---|---|
|domRef|`HTMLElement`|--|Required, otherwise meaningless. The DOM reference of the cloned node|
|copyStyle|`boolean`|true|Optional. Whether to clone styles of the node one by one when cloning|
