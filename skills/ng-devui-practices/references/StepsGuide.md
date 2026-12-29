# How to Use

Import in your module:

```ts
import { StepsGuideModule } from "@avenueui/ng-devui/steps-guide";
```

```html
<d-button
  bsStyle="common"
  dStepsGuide
  [pageName]="'step-basic-demo'"
  [steps]="steps"
  [stepIndex]="0"
  [dStepsGuidePosition]="'top'"
  (operateChange)="operateChange($event)"
  (click)="reset(0)"
>
  Step 1
</d-button>
<d-button
  bsStyle="common"
  dStepsGuide
  [pageName]="'step-basic-demo'"
  [steps]="steps"
  [stepIndex]="1"
  [dStepsGuidePosition]="'top'"
  [beforeChange]="beforeChange"
  (operateChange)="operateChange($event)"
  (click)="reset(1)"
>
  Step2
</d-button>
<d-button
  bsStyle="common"
  dStepsGuide
  [pageName]="'step-basic-demo'"
  [steps]="steps"
  [stepIndex]="2"
  [dStepsGuidePosition]="'top'"
  (operateChange)="operateChange($event)"
  (click)="reset(2)"
>
  Step 3
</d-button>
```

```typescript
import { Component, OnInit } from "@angular/core";
import { StepsGuideService } from "@avenueui/ng-devui/steps-guide";

export const basicData = [
  {
    title: "Step 1",
    content: "Guide Content",
  },
  {
    title: "Step 2",
    content: "Guide Content",
  },
  {
    title: "Step 3",
    content: "Guide Content",
  },
];

export const positionData = [
  {
    title: "Top Left",
    content: "Guide Content",
  },
  {
    title: "Top",
    content: "Guide Content",
  },
  {
    title: "Top Right",
    content: "Guide Content",
  },
  {
    title: "Right",
    content: "Guide Content",
  },
  {
    title: "Bottom Right",
    content: "Guide Content",
  },
  {
    title: "Bottom",
    content: "Guide Content",
  },
  {
    title: "Bottom Left",
    content: "Guide Content",
  },
  {
    title: "Left",
    content: "Guide Content",
  },
];

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent implements OnInit {
  currentStep: any;
  currentStepOutPut: any;
  steps = basicData;

  constructor(private stepService: StepsGuideService) {}

  ngOnInit() {
    this.stepService.currentIndex.subscribe((index) => {
      this.currentStep = index;
    });
    /* Because the whole demo displays multiple guide sequences on one page, the display state needs to be reset on initialization */
    localStorage.setItem(
      "devui_guide_step-position-demo",
      "0"
    ); /* Set the third sequence to the hidden state */
    localStorage.setItem(
      "devui_guide_step-custom-demo",
      "0"
    ); /* Set the second sequence to the hidden state */
    this.stepService.setSteps(
      this.steps
    ); /* Set the step data to the content of the first sequence */
    this.stepService.setCurrentIndex(0); /* Set the current displayed step of the sequence to the first step */
    this.stepService.showGuide(true); /* Display the current sequence */
  }

  reset(index = 0) {
    this.stepService.showGuide(false);
    localStorage.setItem("devui_guide_step-custom-demo", "0");
    localStorage.setItem("devui_guide_step-position-demo", "0");
    localStorage.removeItem("devui_guide_step-basic-demo");
    this.stepService.setSteps(this.steps);
    this.stepService.setCurrentIndex(index);
  }

  close() {
    this.stepService.showGuide(false);
  }

  beforeChange = (currentIndex, targetIndex) => {
    /* When the current step is the third step, switching to the second step prevents the step from showing and displays the first step */
    if (currentIndex === 2 && targetIndex === 1) {
      this.stepService.setCurrentIndex(0);
      return false;
    }
  };

  operateChange(response) {
    this.currentStepOutPut = response;
    if (response.clickType === "close" && response.currentIndex === 2) {
      localStorage.removeItem("devui_guide_step-position-demo");
      this.stepService.setSteps(positionData);
      this.stepService.setCurrentIndex(0);
    }
  }
}
```

## dStepsGuide

### dStepsGuide Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|pageName|`string`|--|Required. Identifies whether the guide is displayed. It is recommended to use the same value for a set of guide sequences|[Basic Usage](demo#basic-usage)|
|steps|`Array<`[`StepItem`](#stepitem)`>`|[]|Required. Array of guide steps. If guide steps are set via StepsGuideService.setSteps, the steps in the service take priority. See the StepItem object definition below|[Basic Usage](demo#basic-usage)|
|stepIndex|`number`|--|Required. Index of the current step in the whole guide sequence|[Basic Usage](demo#basic-usage)|
|beforeChange|`Function\|Promise\|Observable`|--|Optional. Executed before switching steps. The returned boolean value determines whether the current step is displayed|[Basic Usage](demo#basic-usage)|
|~~position~~|[`StepsGuidePositionType`](#stepsguidepositiontype)|top|Optional. Direction in which the guide information pops up. Options: top, top-left, top-right, bottom, bottom-left, bottom-right, left, right (`Deprecated, please use dStepsGuidePosition`)|[Basic Usage](demo#basic-usage)|
|dStepsGuidePosition|[`StepsGuidePositionType`](#stepsguidepositiontype)|top|Optional. Direction in which the guide information pops up. Options: top, top-left, top-right, bottom, bottom-left, bottom-right, left, right|[Basic Usage](demo#basic-usage)|
|leftFix|`number`|0|Optional. Used to correct the position of the guide information|[Custom Position](demo#custom-usage)|
|topFix|`number`|0|Optional. Used to correct the position of the guide information|[Custom Position](demo#custom-usage)|
|zIndex|`number`|1100|Optional. Used to adjust the display level of the guide information|[Custom Position](demo#custom-usage)|
|targetElement|`HTMLElement`|--|Optional. Target DOM on which the guide information is displayed. If specified, the DOM where the directive resides is no longer used as the target|[Custom Position](demo#custom-usage)|
|scrollElement|`HTMLElement`|--|Optional. Container DOM that the guide information follows for scroll positioning. It is obtained automatically by default. Specify it when it differs from the expected DOM||
|scrollToTargetSwitch|`boolean`|true|Optional. Whether to automatically scroll the page to the DOM where the guide information is displayed|[Basic Usage](demo#basic-usage)|
|observerDom|`HTMLElement`|--|Optional. Allows users to specify a DOM that feeds back page changes. Mainly used in cases where DOM changes that users cannot control or determine and that do not trigger resize events cause the guide information position to change. For example, when the guide information is bound to a fixed-position header menu, content changes on route navigation may show or hide a scrollbar, causing the header menu's DOM position to change|[Custom Position](demo#custom-usage)|
|extraConfig|[`ExtraConfig`](#extraconfig)|--|Optional. Extended configuration used to hide the previous-step button and step dot icons. See the ExtraConfig object definition below|[Custom Position](demo#custom-usage)|

### StepItem

The content in the parameter carries an XSS injection risk and will be deprecated soon. Consumers must protect themselves according to their own scenarios.

```ts
export interface StepItem {
  title: string; // Guide title
  content: string; // Guide introduction content
}
```

### StepsGuidePositionType

```ts
export type StepsGuidePositionType =
  | "top"
  | "top-left"
  | "top-right"
  | "bottom"
  | "bottom-left"
  | "bottom-right"
  | "left"
  | "right";
```

### ExtraConfig

```ts
export interface ExtraConfig {
  hidePreStep: boolean; // Hide the previous-step button
  hideStepNav: boolean; // Hide the display of step dot icons
}
```

### dStepsGuide Events

|Parameter|Type|Description|
|---|---|---|---|
|operateChange|`EventEmitter<`[`OperateResponse`](#operateresponse)`>`|Optional. Returns the current step index and the current operation. See the OperateResponse object definition below|[Basic Usage](demo#basic-usage)|

## Interfaces & Type Definitions

### OperateResponse

```ts
OperateResponse {
  currentIndex: number; // Current index
  clickType: 'prev' | 'next' | 'close'; // Current operation
}
```
