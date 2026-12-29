# How to Use

Import it in the module:

```ts
import { DashboardModule } from "@avenueui/ng-devui/dashboard";
```

```html
<d-dashboard #dashboard="dDashboard">
  <d-dashboard-widget
    *ngFor="let widget of widgets; let index = index"
    [(x)]="widget.x"
    [(y)]="widget.y"
    [(width)]="widget.width"
    [(height)]="widget.height"
    [minWidth]="widget.minWidth"
    [minHeight]="widget.minHeight"
    [maxWidth]="widget.maxWidth"
    [maxHeight]="widget.maxHeight"
    [locked]="widget.locked"
    [noMove]="widget.noMove || widget.locked"
    [noResize]="widget.noResize || widget.locked"
    [autoPosition]="widget.autoPosition"
  >
    <div>{{ index + 1 }}</div>
    <div>
      <div>
        <div>
          <span>Coordinates</span>
          <span>{{ widget.x }} , {{ widget.y }}</span>
        </div>
        <div>
          <span>Width & Height</span>
          <span>{{ widget.width }} x {{ widget.height }}</span>
        </div>
        <div *ngIf="widget.locked"><span>Lock position</span></div>
        <div *ngIf="widget.noMove"><span>Lock drag move</span></div>
        <div *ngIf="widget.noResize"><span>Lock drag size</span></div>
      </div>
    </div>
  </d-dashboard-widget>
  <d-dashboard-widget [minWidth]="2" [maxWidth]="5">
    <div><div>Independent use</div></div>
  </d-dashboard-widget>
</d-dashboard>
```

```typescript
import { Component } from "@angular/core";
import { DashboardWidget } from "@avenueui/ng-devui/dashboard";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  widgets: Array<DashboardWidget> = [
    {
      x: 0,
      y: 0,
      width: 3,
      height: 2,
    },
    {
      x: 3,
      y: 0,
      width: 3,
      height: 1,
    },
    {
      x: 6,
      y: 0,
      width: 3,
      height: 1,
      locked: true,
    },
    {
      x: 3,
      y: 1,
      width: 2,
      height: 1,
    },
    {
      x: 5,
      y: 1,
      width: 3,
      height: 2,
    },
    {
      x: 8,
      y: 1,
      width: 1,
      height: 1,
      noMove: true,
    },
    {
      x: 9,
      y: 1,
      width: 2,
      height: 1,
    },
    {
      x: 2,
      y: 2,
      width: 3,
      height: 1,
    },
    {
      x: 8,
      y: 2,
      width: 3,
      height: 1,
      noResize: true,
    },
    {
      x: 0,
      y: 3,
      width: 3,
      height: 1,
    },
    {
      x: 11,
      y: 0,
      width: 1,
      height: 3,
    },
    {
      x: 10,
      y: 100,
      width: 2,
      height: 1,
      autoPosition: true,
    },
    {
      x: 3,
      y: 3,
      width: 9,
      height: 1,
    },
  ];
  log = console.log;

  addWidget() {
    this.widgets.push({ width: 2, height: 1 });
  }

  deleteWidget(i) {
    if (i < 0 || i >= this.widgets.length) {
      return;
    }
    this.widgets.splice(i, 1);
  }
}
```

Dependencies required by the component

```json
"gridstack": "4.2.6"
```

## d-dashboard Component

This component defines a dashboard.

### d-dashboard Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|initOptions|`GridstackOptions`|--|Optional. Configuration is built in by default and users generally do not need to override it; this option is provided for extensibility|
|static|`boolean`|false|Optional. Whether to allow read-only. true means read-only, false means editable; the default configuration is false (editable)|
|float|`boolean`|true|Optional. Whether a widget is allowed to be placed below when there is empty space above it; the default configuration is true|
|animate|`boolean`|true|Optional. Whether to enable animation when adjusting the width and height or moving a card; the default configuration is true|
|widgetMoveable|`boolean`|true|Optional. Whether the internal widgets can be moved; only effective when static is false|
|widgetResizable|`boolean`|true|Optional. Whether the internal widgets can be resized|
|showGridBlock|`boolean`|false|Optional. Whether to display the grid|
|column|`number`|12|Optional. Defaults to 12. When the value is greater than 12, gridstack.extra.scss needs to be used to extend the CSS|
|minRow|`number`|--|Optional. The minimum number of rows; 0 means unlimited|
|maxRow|`number`|--|Optional. The maximum number of rows; 0 means unlimited|
|cellHeight|`number\|string`|--|Optional. The row height (including margins\*2); when of type `number`, the unit is px|
|margin|`number\|string`|--|Optional. The gap between the card and the inside of the cell; when of type `number`, the unit is px|

### d-dashboard Events

|Event|Type|Description|
|---|---|---|
|widgetAdded|`EventEmitter<DashboardWidgetEvent>`|The event triggered when a widget is added on the UI through dragging, etc. A single data node in the array is the added node, containing widgetData information; willItFit information indicates whether there is enough space, and origNode is the original node|
|widgetChanged|`EventEmitter<DashboardWidgetEvent>`|The event triggered when a widget is changed on the UI through dragging, etc. A single data node in the array is the changed node, and widget is the dragged DashboardWidgetComponent|
|widgetRemoved|`EventEmitter<DashboardWidgetEvent>`|The event triggered when a widget is removed on the UI through dragging, etc. A single data node in the array is the removed node, containing trashData information, and widget is the dragged DashboardWidgetComponent|
|dashboardInit|`EventEmitter<DashboardWidgetEvent>`|The dashboard initialization is complete|

```typescript
export type DashboardWidgetEvent = Array<{
  widget?: DashboardWidgetComponent; // change, remove
  node?: GridStackNode & {
    widgetData?: any; // add
    willItFit?: boolean;
    trashData?: any; // remove
  };
  origNode?: GridStackNode; // add(optional)
}>;
```

### d-dashboard Functions

Exports dDashboard

```html
<d-dashboard #dashboard="dDashboard"> </d-dashboard>
```

`public getCurrentColumn():number` Queries the current column value, i.e. how many columns

`public getCurrentRow():number` Queries the current row value, i.e. how many rows

`public getCurrentColumnWidth():number` Queries the current columnWidth, i.e. how wide a single column is, in px

`public getCurrentCellHeight():number` Queries the current cellHeight, i.e. how tall a single row is, in px

`public getCurrentMargin():number` Queries the current margin, in px

`public compact():void` Compactly arranges the widgets in the current dashboard

`public willItFit(x: number, y: number, width: number, height: number, autoPosition = false):boolean` Checks whether a newly placed component with width width and height height can fit at x, y

## d-dashboard-widget Component

This component defines a dashboard widget.

### d-dashboard-widget Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|x|`number`|0|Optional. The x coordinate (row x); the first row is row 0|
|y|`number`|0|Optional. The y coordinate (column y); the first column is column 0|
|width|`number`|1|Optional. The widget width (in columns)|
|height|`number`|1|Optional. The widget height (in rows)|
|id|`number`|--|Optional. The widget node id, corresponding to the id of the generated GridStackNode|
|maxWidth|`number`|0|Optional. The maximum width for resizing the widget; 0 means unlimited|
|maxHeight|`number`|0|Optional. The maximum height for resizing the widget; 0 means unlimited|
|minWidth|`number`|0|Optional. The minimum width for resizing the widget; 0 means unlimited|
|minHeight|`number`|0|Optional. The minimum height for resizing the widget; 0 means unlimited|
|noResize|`boolean`|false|Optional. Whether resizing the widget is allowed|
|noMove|`boolean`|false|Optional. Whether moving the widget is allowed|
|autoPosition|`boolean`|false|Optional. Whether to ignore x, y and automatically find an empty slot; only effective during initialization|
|locked|`boolean`|false|Optional. Whether the widget position is locked so that it is not squeezed out of position by other widgets|
|widgetData|`any`|--|Optional. User-defined data, which can be used for differentiation, passing, etc.|

### d-dashboard-widget Events

|Event|Type|Description|
|---|---|---|---|
|xChange|`EventEmitter<number>`|The x value has changed. Two-way binding to the corresponding x value is recommended. If the value is not bound back to x, the internal x value is forcibly modified (see notes)|
|yChange|`EventEmitter<number>`|The y value has changed. Two-way binding to the corresponding y value is recommended. If the value is not bound back to y, the internal y value is forcibly modified (see notes)|
|widthChange|`EventEmitter<number>`|The width value has changed. Two-way binding to the corresponding width value is recommended. If the value is not bound back to width, the internal width value is forcibly modified (see notes)|
|heightChange|`EventEmitter<number>`|The height value has changed. Two-way binding to the corresponding height value is recommended. If the value is not bound back to height, the internal height value is forcibly modified (see notes)||
|widgetInit|`EventEmitter`|Optional. Emitted when the widget initialization is complete|
|widgetResize|`EventEmitter`|Optional. Triggered when the widget is resized. In single-column mode, triggered when the column changes. During resizing, width is the widget width (unit: columns) and height is the widget height (unit: rows)|
|widgetDestroy|`EventEmitter`|Optional. Emitted when the widget is destroyed|

- Note: If the value is not bound back to the original data value, the internal value is forcibly refreshed to suit the UI. Users can handle this uniformly in the widgetChange event of dashboard.

## dDashboardLibraryWidget Directive

This component defines an external widget that can be dragged into the dashboard.

### dDashboardLibraryWidget Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|targetDashboard|`DashboardComponent`|--|Required. The target dashboard it can be dragged into|
|width|`number`|1|Optional. The width of the widget to be dragged in (in columns)|
|height|`number`|1|Optional. The height of the widget to be dragged in (in rows)|
|dragMode|`'copy' \|'move'`|'copy'|Optional. Move or copy|
|dragTemplate|`TemplateRef<any>`|--|Optional. The template displaying the dragged content during dragging. For available template variables, refer to the following section|
|dragCopyStyle|`boolean`|--|Optional. Whether to fully copy styles during dragging|
|dragDisabled|`boolean`|false|Optional. Whether to prohibit dragging, used to temporarily disable dragging into the dashboard|

### Outlet Parameters of dragTemplate

|Parameter|Type|Description|
|---|---|---|
|\$implicit|`any`|The widgetData passed in by the user|
|width|`number`|The width of the widget after being dragged in (unit: columns)|
|height|`number`|The height of the widget after being dragged in (unit: rows)|

## dDashboardLibraryPanel Directive

This component defines a container for external widgets that can be dragged into the dashboard, used to obtain the drag information of the widgets.

### dDashboardLibraryPanel Events

|Event|Type|Description|
|---|---|---|
|widgetDragStart|`EventEmitter`|Optional. Emitted when a widget starts being dragged|
|widgetDragStop|`EventEmitter`|Optional. Emitted when a widget finishes being dragged|

## dDashboardLibraryTrash Directive

This component defines a trash can that accepts widgets dragged in from the dashboard.

### dDashboardLibraryTrash Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|targetDashboard|`DashboardComponent`|--|Required. The target dashboard associated with the delete operation|
|trashData|`any`|--|Optional. User-defined trash can information, which can be used to distinguish different trash cans|
|dropDisabled|`boolean`|false|Optional. Whether dropping is prohibited, used to temporarily disable accepting dashboard widgets dragged in|
