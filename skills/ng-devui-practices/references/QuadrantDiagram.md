# How to Use

Import it in your module:

```ts
import { QuadrantDiagramModule } from "@avenueui/ng-devui/quadrant-diagram";
```

```html
<section>
  <div>
    <div>
      <div>
        <div>Draggable items</div>
        <div>
          <ul>
            <li
              dDraggable
              *ngFor="let item of list"
              [dragData]="{ item: item, parent: list }"
            >
              {{ item.title }}
            </li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</section>
<d-quadrant-diagram
  [labelData]="labelData"
  [diagramId]="'basic-quadrant-diagram'"
  (dropEvent)="dropEvent($event)"
></d-quadrant-diagram>
```

```typescript
import { Component } from "@angular/core";
import { ILabelDataConfigs } from "@avenueui/ng-devui/quadrant-diagram";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  labelData: Array<ILabelDataConfigs> = [];
  list = [
    {
      title: "First level",
      content:
        "<p>First level target</p><p>Value 3</p><p>Urgency 3</p><p>Priority 3</p>",
      progress: 40,
    },
    {
      title: "Feature target",
      content:
        "<p>Feature target</p><p>Value 3</p><p>Urgency 3</p><p>Priority 3</p>",
      progress: 30,
    },
    {
      title: "Secondary",
      content:
        "<p>Secondary target</p><p>Value: 3</p><p>Urgency 3</p><p>Priority 3</p>",
      progress: 20,
    },
    {
      title: "Three-level",
      content:
        "<p>Three-level target</p><p>Value: 3</p><p>Urgency 3</p><p>Priority 3</p>",
      progress: 10,
    },
  ];

  dropEvent(item) {
    const droppedItem = this.list
      .map((e) => e.title)
      .indexOf(item.dragData.item.title);
    if (droppedItem !== -1) {
      this.list.splice(droppedItem, 1);
    }
    const label = {
      title: item.dragData.item.title,
      content: item.dragData.item.content,
      x: item.xAxisValue,
      y: item.yAxisValue,
      progress: item.dragData.item.progress,
    };
    const labelIndex = this.labelData.map((e) => e.title).indexOf(label.title);
    if (labelIndex !== -1) {
      this.labelData.splice(labelIndex, 1);
    }
    this.labelData.push(label); // Place the dragged data on the quadrant graph to display
  }
}
```

## d-quadrant-diagram

### d-quadrant-diagram Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|view|`IViewConfigs`|{height:900,width:950}|Optional, specifies the width and height of the quadrant diagram. Because the coordinate axes and quadrant areas need to be calculated, the value must be a specific number. If it needs to change with the container size, it is recommended to use document-related methods to calculate the actual value and then pass it in|[Configuring a Custom Quadrant Diagram](demo#custom-quadrant)|
|axisConfigs|`IAxisConfigs`|See `DEFAULT_AXIS_CONFIGS` below|Optional, sets coordinate axis properties; for the meaning of specific configuration parameters, see `IAxisConfigs` below|[Configuring a Custom Quadrant Diagram](demo#custom-quadrant)|
|showQuadrants|`boolean`|true|Optional, whether to show the four quadrant areas|
|quadrantConfigs|`Array<IQuadrantConfigs>`|See `DEFAULT_QUADRANT_CONFIGS` below|Optional, sets properties of the four quadrant areas; the order of items in the array represents the first, second, third, and fourth quadrant respectively; for the meaning of specific configuration parameters, see `IQuadrantConfigs` below|[Configuring a Custom Quadrant Diagram](demo#custom-quadrant)|
|labelData|`Array<ILabelDataConfigs>`|[]|Optional, specifies the style of the warning hint|[Basic Usage](demo#basic-usage)|
|currentLabelSize|`labelSize`|'large'|Optional, sets the current label size; `'small'` appears as a dot, `'normal'` appears as a label with a title, and `'large'` appears as a label with a title and progress bar|
|smallLabelTemplate|`TemplateRef<any>`|--|Optional, customizes the label style when `currentLabelSize='small'`|
|normalLabelTemplate|`TemplateRef<any>`|--|Optional, customizes the label style when `currentLabelSize='normal'`|
|largeLabelTemplate|`TemplateRef<any>`|--|Optional, customizes the label style when `currentLabelSize='large'`|
|diagramId|`string`|'devui-quadrant-diagram-'+current component order|Optional, adds an id attribute to the quadrant diagram component to distinguish different instances|[Basic Usage](demo#basic-usage)|
|dropScope|`string`|'default'|Optional, restricts the drop position; it must match the corresponding dragScope. See `DragDropAPI` for details|[Configuring a Custom Quadrant Diagram](demo#custom-quadrant)|
|showToolbar|`boolean`|true|Optional, whether to show the toolbar|[Configuring a Custom Quadrant Diagram](demo#custom-quadrant)|

### d-quadrant-diagram Events

|Parameter|Type|Description|
|---|---|---|---|
|dropEvent|`EventEmitter<any>`|Optional, event triggered when dropping a dragged item; the return value `{ dragData: e.dragData, xAxisValue: xAxisValue, yAxisValue: yAxisValue }` corresponds respectively to the current label data, the x value where the label is placed, and the y value where the label is placed|[Basic Usage](demo#basic-usage)|
|zoomOutEvent|`EventEmitter<any>`|Optional, event triggered when the zoom-out button is clicked; the return value is the current label size||
|zoomInEvent|`EventEmitter<any>`|Optional, event triggered when the zoom-in button is clicked; the return value is the current label size||
|fullScreenEvent|`EventEmitter<any>`|Optional, event triggered when the full-screen button is clicked; the return value is whether it is currently in full-screen state||

### d-quadrant-diagram Related Type Definitions and Default Values

```typescript
export interface IAxisConfigs {
  tickWidth?: number; // Width (height) of ticks, defaults to 10
  spaceBetweenLabelsAxis?: number; // Distance between tick values and the axis, defaults to 20
  xAxisLabel?: string; // X-axis name, default 'Urgency'
  yAxisLabel?: string; // Y-axis name, default 'Importance'
  axisMargin?: number; // Blank area reserved on the right side
  xWeight?: number; // X-axis weight, default 1
  yWeight?: number; // Y-axis weight, default 1
  xAxisRange?: IRangeConfigs; // Coordinate value range and interval settings of the X-axis, default {min:0,max:100,step:10}
  yAxisRange?: IRangeConfigs; // Coordinate value range and interval settings of the Y-axis, default {min:0,max:100,step:10}
  originPosition?: {
    left: number;
    bottom: number;
  }; // Origin position setting, default {left:30,bottom:30}
}
export interface IQuadrantConfigs {
  backgroundColor?: any;
  color?: any;
  title?: string;
  top?: number;
  left?: number;
}
export interface ILabelDataConfigs {
  x: number; // X-axis coordinate value
  y: number; // Y-axis coordinate value
  title: string; // Name of the label
  content?: string; // Hint content when the mouse hovers over the label
  progress?: number; // Progress of the item corresponding to the label
  [propName: string]: any; // Other data
}

export interface IViewConfigs {
  height: number; // Quadrant diagram height
  width: number; // Quadrant diagram width
}

export interface IRangeConfigs {
  min: number; // Axis start value
  max: number; // Axis end value
  step: number; // Interval of axis tick values
}

export type labelSize = "small" | "normal" | "large";

export const DEFAULT_AXIS_CONFIGS = {
  tickWidth: 10,
  spaceBetweenLabelsAxis: 20,
  xAxisLabel: "Urgency",
  yAxisLabel: "Importance",
  xAxisRange: {
    min: 0,
    max: 100,
    step: 10,
  },
  yAxisRange: {
    min: 0,
    max: 50,
    step: 5,
  },
  originPosition: {
    left: 30,
    bottom: 30,
  },
  axisMargin: 50,
  xWeight: 1,
  yWeight: 1,
};
export const DEFAULT_QUADRANT_CONFIGS = [
  { title: "Important and urgent" },
  { title: "Important and not urgent" },
  { title: "Not important and not urgent" },
  { title: "Not important and urgent" },
];
```

```xml
<ng-template #defaultSmalllLabel let-labelData="labelData" let-labelInstance=""></ng-template>
<ng-template #defaultNormalLabel let-labelData="labelData" let-labelInstance=""></ng-template>
<ng-template #defaultLargeLabel let-labelData="labelData" let-labelInstance=""></ng-template>
```

labelData: the passed-in labelData data

Use `[style.top.px]="labelInstance.getLabelTopValue(yAxisValue,offsetY)"` to set the top position of the current label, where yAxisValue is the y-axis coordinate and offsetY is the offset, usually half the label height
Use `[style.left.px]="labelInstance.getLabelLeftValue(xAxisValue,offsetX)"` to set the left position of the current label, where yAxisValue is the x-axis coordinate and offsetX is the offset, usually half the label width

### d-quadrant-diagram Design Principles

#### Determining Coordinate Values

The coordinates of a label are derived from the position of the label's center point
