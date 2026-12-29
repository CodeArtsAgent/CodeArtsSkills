# How to Use

Import in your module:

```ts
import { UserGuideModule } from "@avenueui/ng-devui/user-guide";
```

```html
<section>
  <h3>clickable event show</h3>
  <d-button (click)="openSuccessDialog('success')"
    >open modal!</d-button
  >
  <h3>inputable event show</h3>
  <input
    id="inputable-event"
    dTextInput
    placeholder="Please Enter"
    [(ngModel)]="content"
  />
  <span *ngIf="content">input value is: {{ content }}</span>
  <d-user-guide
    [steps]="steps"
    [userGuideEntrancePosition]="{ bottom: '30px', left: '30px' }"
  ></d-user-guide>
</section>

<ng-template #contentTemplate>
  <div>If a step does not pass in element, it will not be positioned to a specific element but will display the information as a whole~</div>
</ng-template>
```

```typescript
import { Component, OnInit, TemplateRef, ViewChild } from "@angular/core";
import { DialogService } from "@avenueui/ng-devui/modal";
import { IStep, UserGuideCoreService } from "@avenueui/ng-devui/user-guide";
import { mockSteps } from "../mock-steps";

@Component({
  selector: "d-user-guide-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent implements OnInit {
  @ViewChild("contentTemplate") contentTemplate: TemplateRef<any>;
  steps: Array<IStep> = mockSteps;
  content = "";

  constructor(
    private userGuideCoreService: UserGuideCoreService,
    private dialogService: DialogService
  ) {}

  ngOnInit() {
    this.userGuideCoreService.inputData.subscribe((data) => {
      // The default value of data is undefined
      if (data) {
        this.content = data;
      }
    });
    setTimeout(() => {
      this.steps[0].detail[0].content = this.contentTemplate;
    });
  }

  openSuccessDialog(dialogtype?: string) {
    const results = this.dialogService.open({
      id: "dialog-service",
      width: "346px",
      maxHeight: "600px",
      title: "",
      content: "Awesome!",
      backdropCloseable: true,
      dialogtype: dialogtype,
      buttons: [
        {
          cssClass: "primary",
          text: "Ok",
          handler: ($event: Event) => {
            results.modalInstance.hide();
          },
        },
      ],
    });
  }
}
```

mock-steps

```ts
import { IStep } from "@avenueui/ng-devui/user-guide";
export const mockSteps: Array<IStep> = [
  {
    title: "Quick Start",
    desc: "Quick guide",
    showDots: false,
    onExit: () => console.log("exit"),
    detail: [
      {
        title: "Welcome to the UserGuide component!",
        content: "If a step does not pass in element, it will not be positioned to a specific element but will display the information as a whole~",
      },
      {
        element: ".header-logo",
        content:
          "This is the general guide mode. It is positioned to the element and visually highlights the current step for display; the page and elements are not clickable",
        type: "normal",
        highlightOffset: [4, 4, 4, 4],
        beforeChange: ($event) => {
          console.log("beforeChange", $event);
          return new Promise((resolve) => {
            setTimeout(() => {
              resolve(true);
            });
          });
        },
      },
      {
        element: ".demo-textinput",
        title: "Please enter content",
        type: "interactable",
        eventType: "inputable",
        inputData: "master",
        highlightOffset: [4, 4, 4, 4],
      },
      {
        element: ".clickable-event",
        content: "The current step is a clickable event in the interactable mode. Try clicking it!",
        type: "interactable",
        eventType: "clickable",
        highlightOffset: [4, 4, 4, 4],
      },
      {
        element: ".modal-content",
        title: "Click Finish to exit the tutorial",
        showPrevButton: false,
        highlightOffset: [4, 4, 4, 4],
      },
    ],
  },
  {
    title: "Theme Guide",
    desc: "How to switch themes",
    detail: [
      {
        element: ".theme-toggle",
        title: "Click the button to open the theme panel",
        type: "interactable",
        eventType: "clickable",
        highlightOffset: [4, 4, 4, 4],
      },
      {
        element: ".theme-menu",
        title: "Click a theme to try it out",
        type: "interactable",
        eventType: "exit",
        highlightOffset: [4, 4, 4, 4],
      },
    ],
  },
  {
    title: "Single-step Guide",
    desc: "Single-step guide",
    onExit: () => console.log("exit"),
    detail: [
      {
        element: "api",
        title: "Click here to view the API",
        position: "top",
        type: "tip",
      },
    ],
  },
];
```

Using it in service mode:

```ts
import { UserGuideService } from '@avenueui/ng-devui/user-guide';

constructor(private userGuideService: UserGuideService) { }

ngOnInit() {
this.userGuideService.setSteps(this.steps);
}

startTutorial(index: number) {
this.userGuideService.start(index);
}
```

## UserGuide

### d-user-guide Parameters (Component Mode)

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|steps|`Array<IStep>`|`[]`|Sets the user guide. Each IStep is a set of guide tutorials|[Basic Guide](demo#user-guide-basic)|
|userGuideEntrancePosition|`{bottom: string, left: string}`|`{bottom: '30px', left: '30px'}`|Optional. Sets the position of the floating user guide entrance|[Basic Guide](demo#badge-basic)|
|showUserGuideEntrance|`boolean`|`true`|Optional. Whether to display the floating user guide entrance|[Basic Guide](demo#user-guide-basic)|

## d-user-guide Public Methods (Service Mode)

|Method Name|Parameter|Type|Description|
|---|---|---|---|
|setSteps|steps|`Array<IStep>`|Sets the guide tutorial data|[Service Mode](demo#user-guide-service-way)|
|start|index|`number`|Starts a certain tutorial set|[Service Mode](demo#user-guide-service-way)|
|goStep|index|`number`|Starts from a certain step of the current tutorial|[Service Mode](demo#user-guide-service-way)|
|getCurrentStep|---|---|Gets which step is current|[Service Mode](demo#user-guide-service-way)|
|getCurrentDirection|---|---|Gets the current step switching direction. The return value is `'forward' \|'backward'`|[Service Mode](demo#user-guide-service-way)|
|updateCurrentStepElement|---|---|Dynamically updates the element of the current step|[Service Mode](demo#user-guide-service-way)|
|exit|---|---|Exits the user guide|[Service Mode](demo#user-guide-service-way)|
|showDot|item|`string`|Element on which to show a dot. Supports class names or id names|[Service Mode](demo#user-guide-service-way)|
|removeDot|item|`string`|Element from which to remove the dot. Supports class names or id names|[Service Mode](demo#user-guide-service-way)|

### IStep A set of guide tutorials appearing in the guide list

```TS
export interface IStep {
    title: string; // Title of this guide set

    desc?: string; // Description of this guide set

    showDots?: boolean; //Whether to show step dots

    maxContentWidth?: number; //Maximum width of the content area

    defaultStart?: boolean; // Whether to automatically start this tutorial after the page finishes loading

    isCover?: boolean; // Whether there is a mask layer

    extraConfig?: IUserGuideExtraConfig; //Guide panel configuration items

    onExit?: Function; //Callback function on exit

    detail: Array<IStepElement>; //Specific steps of this guide set
}
```

```TS

export interface IUserGuideExtraConfig {
  panelBackground?: string; // Background color of the guide panel
  nextButtonType?: string; // Type of the next button
  infoColor?: string; // Content color
  operationColor?: string; // Operation color
  dotColor?: string; // Navigation dot color
}
```

### IStepElement

The content parameter carries an XSS injection risk and will be deprecated soon. Consumers must protect themselves according to their own scenarios.

```TS
export interface IStepElement {
    element?: object; // Element associated with the guide step. Supports class names or id names

    title: string; // Title of the guide step

    content?: string | TemplateRef<any>; // Explanation content of the guide step. Supports strings, html, or TemplateRef

    position?: PositionType; //Popup position. If not passed, a suitable position is automatically selected

    type: 'normal' | 'interactable' | 'tip'; //Guide mode type
    // Defaults to 'normal', i.e. the general guide mode. If element is not undifined, it is positioned to the element and visually highlights the current step for display; the page and elements are not clickable; if element is undifined, it is not positioned to a specific element and the guide window displays the information as a whole, with the rest of the page not clickable
    // The second is 'interactable' mode, which highlights the step element with a blue frame and breathing animation. Users can click the element for dynamic interaction. It must be used together with the eventType parameter. Three interactive events are currently provided: click, input, and exit
    // The third is 'tip' mode, suitable for single-step guides that give users eye-catching prompts

    eventType?: 'clickable' | 'inputable' | 'exit'; //Interactable event type
    // 'clickable' is a clickable event. After the user clicks the element, additional click operations are performed and the guide proceeds to the next step. Mostly used where a user click opens a popup, dropdown menu, etc.
    // 'inputable' is an inputable event. When the user clicks the auxiliary area of the guide window, input is performed automatically; after automatic input or user input in the input box, the interaction is complete and the next button is shown
    // 'exit' is an exit event. Used in the last step of a guide, it automatically closes the guide tutorial and pops up a prompt that the user has completed the guide

    highlightOffset?: Array<Number>; //Highlight area offset, in the format [top, right, bottom, left], in px

    inputData?: string; //Content automatically entered by the inputable event. Must be set when eventType is 'inputable'

    waitingTime?: number; //Event waiting time

    beforeChange?: Function | Promise | Observable; //User callback function before each step starts. The function parameter is the current step information. Continue to the next step when there is no return value or the return value is true

    showPrevButton?: boolean; //Whether to show the previous-step button
}
```

```TS
export type PositionType =  'left' | 'right' | 'top' | 'bottom' | 'bottom-left'| 'bottom-right'| 'top-left'| 'top-right'|
    'left-top'| 'left-bottom'| 'right-top'| 'right-bottom';
```
