# How to Use

Import it in the module:

```ts
import { GanttModule } from "@avenueui/ng-devui/gantt";
```

```html
<div #ganttContainer fullscreen-target>
  <div [style.width]="ganttScaleWidth">
    <d-gantt-scale
      [ganttBarContainerElement]="ganttBody"
      [scrollElement]="ganttContainer"
      [showDaySplitLine]="true"
    ></d-gantt-scale>
  </div>
  <d-gantt-tools
    [currentUnit]="unit"
    [isFullScreen]="isFullScreen"
    (goToday)="goToday()"
    (increaseUnit)="onIncreaseUnit()"
    (reduceUnit)="onReduceUnit()"
    (switchView)="onSwitchView($event)"
  >
    <d-button bsStyle="text" fullscreen-launch>
      <i
        [ngClass]="{ 'icon-frame-contract': isFullScreen, 'icon-frame-expand': !isFullScreen }"
      ></i>
    </d-button>
  </d-gantt-tools>
  <div #ganttBody [style.width]="ganttScaleWidth">
    <div *ngFor="let item of list">
      <d-gantt-bar
        [startDate]="item?.startDate"
        [endDate]="item?.endDate"
        [tipTemplateRef]="tipTemplate"
        [titleTemplateRef]="titleTemplate"
        [id]="item?.id"
        [title]="item?.title"
        [progressRate]="item?.progressRate"
        [scrollElement]="ganttContainer"
        [status]="item?.status"
        [data]="item"
        [showTitle]="true"
        (barMoveStartEvent)="onGanttBarMoveStart()"
        (barMovingEvent)="onGanttBarMoving($event)"
        (barResizeStartEvent)="onGanttBarResizeStart()"
        (barResizingEvent)="onGanttBarResizing($event)"
        (barMoveEndEvent)="onGanttBarMoveEnd($event)"
        (barResizeEndEvent)="onGanttBarResize($event)"
        (barProgressEvent)="onBarProgressEvent($event)"
      ></d-gantt-bar>
    </div>
  </div>
</div>
<ng-template #tipTemplate let-ganttInstance="ganttInstance" let-data="data">
  <div>{{ data?.title }}</div>
  <div>
    <div>Duration: {{ ganttInstance?.duration }}</div>
    <div>ProgressRate: {{ (ganttInstance?.progressRate || 0) + '%' }}</div>
    <div>startDate: {{ ganttInstance?.startDate | i18nDate: 'short' }}</div>
    <div>endDate: {{ ganttInstance?.endDate | i18nDate: 'short' }}</div>
  </div>
</ng-template>
<ng-template #titleTemplate let-data="data">
  <d-tag
    *ngIf="data?.overdueTime > 0 && data?.status !== 'done'"
    [tag]="'overdue ' + data?.overdueTime + ' days'"
    [labelStyle]="'pink-w98'"
  >
  </d-tag>
</ng-template>
```

```typescript
import {
  AfterViewInit,
  Component,
  ElementRef,
  OnDestroy,
  OnInit,
  ViewChild,
} from "@angular/core";
import {
  GanttScaleUnit,
  GanttService,
  GanttTaskInfo,
} from "@avenueui/ng-devui/gantt";
import { Subscription } from "rxjs";
import { basicData, curYear } from "./../mock-data";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
  providers: [GanttService],
})
export class BasicComponent implements OnInit, AfterViewInit, OnDestroy {
  @ViewChild("ganttContainer", { static: true }) ganttContainer: ElementRef;
  curYear = curYear;
  list = basicData;
  ganttStartDate: Date;
  ganttEndDate: Date;
  unit = GanttScaleUnit.day;
  ganttScaleWidth: string;
  ganttSacleConfigHandler: Subscription;
  originOffsetLeft = 0;
  scrollElement: HTMLElement;
  startMove = false;
  startMoveX = 0;
  isFullScreen = false;
  scaleStep = 50;
  private mouseDownHandler: Subscription | null;
  private mouseMoveHandler: Subscription | null;
  private mouseEndHandler: Subscription | null;

  constructor(private ganttService: GanttService, private ele: ElementRef) {}

  ngOnInit() {
    this.ganttStartDate = new Date(curYear, 0, 1);
    this.ganttEndDate = new Date(curYear, 11, 31);
    this.ganttService.setScaleConfig({
      startDate: this.ganttStartDate,
      endDate: this.ganttEndDate,
      unit: this.unit,
    });
    this.ganttScaleWidth =
      this.ganttService.getDurationWidth(
        this.ganttStartDate,
        this.ganttEndDate
      ) + "px";
    this.ganttSacleConfigHandler =
      this.ganttService.ganttScaleConfigChange.subscribe((config) => {
        if (config.startDate) {
          this.ganttStartDate = config.startDate;
        }
        if (config.endDate) {
          this.ganttEndDate = config.endDate;
        }
        if (config.startDate || config.endDate) {
          this.ganttScaleWidth =
            this.ganttService.getDurationWidth(
              this.ganttStartDate,
              this.ganttEndDate
            ) + "px";
        }
      });
    this.list.forEach((item) => this.updateBarData(item));
  }

  updateBarData(item) {
    item.overdueTime = this.getOverdueTime(item.endDate, new Date());
    if (item.overdueTime > 0 && item.status !== "done") {
      item.status = "overdue";
    } else if (item.overdueTime <= 0 && item.status !== "done") {
      item.status = "normal";
    }
  }

  updateBarItemStatus(item) {
    const barData = this.list.find((data) => data.id === item.id);
    if (barData) {
      this.updateBarData(barData);
    }
  }

  getOverdueTime(startDate: Date, endDate: Date): number {
    if (startDate && endDate) {
      const timeOffset = endDate.getTime() - startDate.getTime();
      const duration = timeOffset / GanttService.DAY_DURATION;
      return Math.floor(duration);
    }
  }

  goToday() {
    const today = new Date();
    const offset =
      this.ganttService.getDatePostionOffset(today) -
      this.ganttService.getScaleUnitPixel() * 3;
    if (this.scrollElement) {
      this.scrollElement.scrollTo(offset, this.scrollElement.scrollTop);
    }
  }

  onIncreaseUnit() {
    if (this.unit === GanttScaleUnit.month) {
      return;
    }
    if (this.unit === GanttScaleUnit.week) {
      this.unit = GanttScaleUnit.month;
    }
    if (this.unit === GanttScaleUnit.day) {
      this.unit = GanttScaleUnit.week;
    }
    this.ganttService.setScaleConfig({ unit: this.unit });
    this.ganttScaleWidth =
      this.ganttService.getDurationWidth(
        this.ganttStartDate,
        this.ganttEndDate
      ) + "px";
  }

  onReduceUnit() {
    if (this.unit === GanttScaleUnit.day) {
      return;
    }
    if (this.unit === GanttScaleUnit.week) {
      this.unit = GanttScaleUnit.day;
    }
    if (this.unit === GanttScaleUnit.month) {
      this.unit = GanttScaleUnit.week;
    }
    this.ganttService.setScaleConfig({ unit: this.unit });
    this.ganttScaleWidth =
      this.ganttService.getDurationWidth(
        this.ganttStartDate,
        this.ganttEndDate
      ) + "px";
  }

  onSwitchView(unit) {
    this.unit = unit;
    this.ganttService.setScaleConfig({ unit });
    this.ganttScaleWidth =
      this.ganttService.getDurationWidth(
        this.ganttStartDate,
        this.ganttEndDate
      ) + "px";
  }

  launchFullscreen({ isFullscreen }) {
    this.isFullScreen = isFullscreen;
    this.ganttService.setScaleConfig({ viewChange: true });
  }

  ngAfterViewInit() {
    this.scrollElement = this.ganttContainer.nativeElement;
    this.ganttService.registContainerEvents(this.scrollElement);
    this.mouseDownHandler = this.ganttService.mouseDownListener.subscribe(
      this.onMousedown.bind(this)
    );
    this.mouseMoveHandler = this.ganttService.mouseMoveListener.subscribe(
      this.onMouseMove.bind(this)
    );
    this.mouseEndHandler = this.ganttService.mouseEndListener.subscribe(
      this.onMouseEnd.bind(this)
    );
    this.goToday();
  }

  onGanttBarMoveEnd(info: GanttTaskInfo) {
    this.updateData(info);
    this.updateBarItemStatus(info);
  }

  onMousedown(pageX) {
    this.startMove = true;
    this.originOffsetLeft = this.scrollElement.scrollLeft;
    this.startMoveX = pageX;
  }

  onMouseMove(pageX) {
    if (this.startMove) {
      const moveOffset = this.startMoveX - pageX;
      this.scrollElement.scrollTo(
        this.originOffsetLeft + moveOffset,
        this.scrollElement.scrollTop
      );
    }
  }

  onMouseEnd() {
    this.startMove = false;
  }

  onGanttBarMoveStart() {
    this.originOffsetLeft = this.scrollElement.scrollLeft;
  }

  onGanttBarMoving(info: GanttTaskInfo) {
    this.adjustScrollView(info);
  }

  onGanttBarResizeStart() {
    this.originOffsetLeft = this.scrollElement.scrollLeft;
  }

  onGanttBarResizing(info: GanttTaskInfo) {
    this.adjustScrollView(info);
  }

  adjustScrollView(info: GanttTaskInfo) {
    if (
      info.left + info.width >
      this.scrollElement.scrollLeft + this.scrollElement.clientWidth
    ) {
      this.scrollElement.scrollTo(
        this.scrollElement.scrollLeft + this.scaleStep,
        this.scrollElement.scrollTop
      );
    }
    if (info.left < this.scrollElement.scrollLeft) {
      this.scrollElement.scrollTo(
        this.scrollElement.scrollLeft - this.scaleStep,
        this.scrollElement.scrollTop
      );
    }
  }

  onGanttBarMove(info: GanttTaskInfo) {
    this.updateData(info);
  }

  onGanttBarResize(info: GanttTaskInfo) {
    this.updateData(info);
    this.updateBarItemStatus(info);
  }

  updateData(info: GanttTaskInfo) {
    const index = this.list.findIndex((data) => {
      return data.id === info.id;
    });
    if (index > -1) {
      this.list[index].startDate = info.startDate;
      this.list[index].endDate = info.endDate;
    }
  }

  onBarProgressEvent(progress: number) {
    console.log(progress);
  }

  ngOnDestroy() {
    if (this.ganttSacleConfigHandler) {
      this.ganttSacleConfigHandler.unsubscribe();
      this.ganttSacleConfigHandler = null;
    }
    this.mouseDownHandler.unsubscribe();
    this.mouseMoveHandler.unsubscribe();
    this.mouseEndHandler.unsubscribe();
  }
}
```

mock-data

```ts
import { GanttRailStatus } from "@avenueui/ng-devui/gantt";

export const curYear = new Date().getFullYear();

export interface SourceType {
  id?: string;
  title?: string;
  ganttType?: string;
  firstName?: string;
  lastName?: string;
  gender?: string;
  detail?: string;
  $checked?: boolean;
  $expandConfig?: any;
  children?: any;
  startDate?: Date;
  endDate?: Date;
  ganttBarPositionOffset?: number;
  ganttBarWidth?: number;
  status?: GanttRailStatus;
  progressRate?: number;
  $isChildTableOpen?: boolean;
  progressDisabled?: boolean;
  overdueTime?: number;
}

export const basicData: SourceType[] = [
  {
    id: "1",
    title: "title1",
    startDate: new Date(curYear, 6, 15),
    endDate: new Date(curYear, 6, 20),
    progressRate: 30,
    status: "normal",
    overdueTime: 0,
  },
  {
    id: "2",
    title: "title2",
    startDate: new Date(curYear, 7, 6),
    endDate: new Date(curYear, 7, 9),
    progressRate: 30,
    status: "normal",
    overdueTime: 0,
  },
  {
    id: "3",
    title: "title3",
    startDate: new Date(curYear, 6, 18),
    endDate: new Date(curYear, 6, 22),
    progressRate: 30,
    status: "done",
    overdueTime: 0,
  },
  {
    id: "4",
    title: "title4",
    startDate: new Date(curYear, 6, 17),
    endDate: new Date(curYear, 6, 22),
    progressRate: 30,
    status: "normal",
    overdueTime: 0,
  },
  {
    id: "5",
    title: "title5",
    startDate: new Date(curYear, 7, 8),
    endDate: new Date(curYear, 7, 12),
    progressRate: 30,
    status: "normal",
    overdueTime: 0,
  },
];

export const treeDataSource: SourceType[] = [
  {
    id: "1",
    title: "table title0",
    lastName: "Mark",
    status: "done",
    startDate: new Date(curYear, 4, 5),
    endDate: new Date(curYear, 4, 10),
    ganttType: "parentProgress",
    $isChildTableOpen: true,
    progressRate: 30,
    progressDisabled: true,
    children: [
      {
        id: "2",
        title: "table title01",
        lastName: "Mark",
        status: "done",
        startDate: new Date(curYear, 4, 5),
        endDate: new Date(curYear, 4, 10),
        ganttType: "progress",
        progressRate: 30,
        $isChildTableOpen: true,
      },
    ],
  },
  {
    id: "6",
    title: "table title1",
    lastName: "Mark",
    status: "done",
    startDate: new Date(curYear, 4, 4),
    endDate: new Date(curYear, 4, 8),
    ganttType: "progress",
  },
  {
    id: "7",
    title: "table title2",
    lastName: "Mark",
    status: "done",
    startDate: new Date(curYear, 4, 6),
    endDate: new Date(curYear, 4, 9),
    ganttType: "progress",
  },
  {
    id: "8",
    title: "table title3",
    lastName: "Mark",
    status: "done",
    detail: "This is a line detail",
    startDate: new Date(curYear, 4, 7),
    endDate: new Date(curYear, 4, 10),
    ganttType: "progress",
  },
  {
    id: "9",
    title: "Milestone",
    ganttType: "milestone",
    lastName: "Mark",
    status: "done",
    startDate: new Date(curYear, 4, 10),
    endDate: new Date(curYear, 4, 10),
  },
  {
    id: "10",
    title: "table title4",
    lastName: "Mark",
    status: "done",
    ganttType: "progress",
    startDate: new Date(curYear, 5, 1),
    endDate: new Date(curYear, 5, 3),
  },
];
```

## d-gantt

### d-gantt-scale Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|milestoneList|`GanttMilestone[]`|[]|Optional. The version milestone list|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|ganttScaleContainerOffsetLeft|`number`|0|Optional. The left offset in pixels of the Gantt chart timeline container|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|ganttBarContainerElement|`Element`|null|Required. The Gantt chart time bar container, used to display Gantt chart rail lines|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|scrollElement|`Element`|--|Optional. The scrolling container|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|unit|`'day'\|'week'\|'month'`|'day'|Optional. The default time dimension|
|height|`number`|--|Optional. Height|
|startDate|`Date`|--|Optional. Start time|
|endDate|`Date`|--|Optional. End time|
|showDaySplitLine|`boolean`|`false`|Optional. Whether to display the daily split line|

### d-gantt-scale Events

|Event|Type|Description|
|---|---|---|---|
|addMilestoneEvent|`EventEmitter<GanttScaleDateInfo>`|The event triggered after clicking create|

### d-gantt-bar Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|startDate|`Date`|null|Required. Start time|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|endDate|`Date`|null|Required. End time|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|id|`string`|null|Optional. Supports passing in an id|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|data|`object`|null|Optional. Supports passing in arbitrary data|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|progressRate|`number`|0|Optional. Progress; for example, 30 means 30% progress|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|tipTemplateRef|`TemplateRef<any>`|null|Optional. Custom hint content template|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|barMoveDisabled|`boolean`|false|Optional. Whether bar dragging is disabled|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|barResizeDisabled|`boolean`|false|Optional. Whether adjusting the bar start and end times is disabled|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|progressDisabled|`boolean`|false|Optional. Whether adjusting the bar progress is disabled|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|originOffsetX|`number`|0|Optional. The horizontal offset relative to the parent container|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|showTitle|`boolean`|--|Optional. Whether to display the title|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|title|`string`|--|Optional. Title|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|customBarClass|`string`|--|Optional. Custom style of the dragged bar|--|
|customBgClass|`string`|--|Optional. The background color of the drag bar while moving|--|
|customTitleClass|`string`|--|Optional. Custom title style|--|
|scrollElement|`Element`|--|Optional. The scrolling container|[Basic Usage](demo#gantt-basic)|
|status|`GanttRailStatus`|--|Optional. Status: `'normal' \|'overdue' \|'done'`|[Basic Usage](demo#gantt-basic)|
|titleTemplateRef|`TemplateRef<any>`|null|Optional. Custom title content template|[Basic Usage](demo#gantt-basic)|

### d-gantt-bar Events

|Event|Type|Description|
|---|---|---|---|
|barMoveStartEvent|`EventEmitter<GanttTaskInfo>`|The event when dragging the work item time bar starts|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|barMovingEvent|`EventEmitter<GanttTaskInfo>`|The event while dragging the work item time bar|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|barMoveEndEvent|`EventEmitter<GanttTaskInfo>`|The event when dragging the work item time bar ends|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|barResizeStartEvent|`EventEmitter<GanttTaskInfo>`|The event when adjusting the work item time bar width starts|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|barResizingEvent|`EventEmitter<GanttTaskInfo>`|The event while adjusting the work item time bar width|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|barResizeEndEvent|`EventEmitter<GanttTaskInfo>`|The event when adjusting the work item time bar width ends|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|barProgressEvent|`EventEmitter<number>`|The work item progress adjustment event|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|

### d-gantt-milestone Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|startDate|`Date`|null|Required. Start time|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|id|`string`|null|Optional. Supports passing in an id|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|title|`string`|null|Optional. Supports passing in a title, used for milestone type titles|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|

### d-gantt-bar-parent Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|startDate|`Date`|null|Required. Start time|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|endDate|`Date`|null|Required. End time|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|id|`string`|null|Optional. Supports passing in an id|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|data|`object`|null|Optional. Supports passing in arbitrary data|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|progressRate|`number`|0|Optional. Progress; for example, 30 means 30% progress|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|tip|`string`|0|Optional. Hint information|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|

### d-gantt-tools Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|currentUnit|`[currentUnit](# currentUnit)`|null|Optional. The current view unit|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|isFullScreen|`Boolean`|false|Optional. Whether it is full screen|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|

### d-gantt-tools Events

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|goToday|`EventEmitter<any>`|null|Optional. Jump to today|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|reduceUnit|`EventEmitter<any>`|null|Optional. View unit +1|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|increaseUnit|`EventEmitter<any>`|null|Optional. View unit -1|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|switchView|`EventEmitter<currentUnit>`|null|Optional. The current view unit|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|

### GanttService Public Methods

|Method|Parameter|Return Type|Description|
|---|---|---|---|---|
|setScaleConfig|`GanttScaleConfig`|void|Configures the timeline|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|getDurationWidth|`startDate: Date, endDate: Date`|number|Gets the width of the start and end times on the timeline|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|
|getDatePostionOffset|`date: Date`|number|Gets the left offset of the time point on the timeline|[Gantt Chart Combined with Datatable Component](demo#gantt-with-datatable)|

#### Gantt Chart Type Definitions

```javascript
export interface GanttMilestone {
    date: Date;
    lable: string;
}

export interface GanttTaskInfo {
    id: string;
    startDate: Date;
    endDate: Date;
    title?: string;
    progress: string; // Current progress
    duration: string; // Duration
    moveOffset?: number; // Drag distance
}

export interface GanttScaleConfig {
    startDate?: Date;
    endDate?: Date;
    unit?: GanttScaleUnit;
}

export enum GanttScaleUnit {
    day = 'day',
    week = 'week',
    month = 'month'
}

export enum UnitRole {
  day = 10,
  week = 20,
  month = 30,
}

export type GanttRailStatus = 'normal' | 'overdue' | 'done';
```
