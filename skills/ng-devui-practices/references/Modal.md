# How to Use

Import it in your module:

```ts
import { ModalModule } from "@avenueui/ng-devui/modal";
```

```html
<div>
  <d-button bsStyle="common" (click)="openTemplateDialog()">Dialog</d-button>
  <d-button bsStyle="common" (click)="openTemplateModal()">Modal</d-button>
</div>

<ng-template
  #dialogContent
  let-modalInstance="modalInstance"
  let-modalContentInstance="modalContentInstance"
>
  <d-dialog-content
    [data]="dialogData"
    [modalInstance]="modalInstance"
    [modalContentInstance]="modalContentInstance"
  ></d-dialog-content>
</ng-template>
<ng-template #modalContent let-modalInstance="modalInstance">
  <d-modal-content
    [data]="modalData"
    [modalInstance]="modalInstance"
  ></d-modal-content>
</ng-template>
```

```typescript
import { Component, TemplateRef, ViewChild } from "@angular/core";
import { DialogService, ModalService } from "@avenueui/ng-devui/modal";

@Component({
  selector: "d-template",
  templateUrl: "./template.component.html",
})
export class TemplateComponent {
  @ViewChild("dialogContent", { static: true }) dialogContent: TemplateRef<any>;
  @ViewChild("modalContent", { static: true }) modalContent: TemplateRef<any>;
  dialogData = {
    name: "Tom",
    age: 10,
    address: "Chengdu",
  };

  modalData = {
    content: "Error: This is an error message, please take a look.",
  };

  constructor(
    private dialogService: DialogService,
    private modalService: ModalService
  ) {}

  openTemplateDialog() {
    const results = this.dialogService.open({
      id: "template",
      width: "346px",
      maxHeight: "600px",
      title: "Dialog Template Content",
      contentTemplate: this.dialogContent,
      backdropCloseable: true,
      onClose: () => {
        console.log("on dialog closed");
      },
      buttons: [
        {
          cssClass: "primary",
          text: "Ok",
          handler: ($event: Event) => {
            results.modalInstance.hide();
          },
        },
        {
          id: "btn-cancel",
          cssClass: "common",
          text: "Cancel",
          handler: ($event: Event) => {
            results.modalInstance.hide();
          },
        },
      ],
    });
  }

  openTemplateModal() {
    const results = this.modalService.open({
      id: "modal-modal",
      width: "300px",
      backdropCloseable: false,
      contentTemplate: this.modalContent,
      onClose: () => {
        console.log("on modal closed.");
      },
    });
  }
}
```

## Modal

**Open modal**: modalService.**open** ( ~ : **IModalOptions** )

### IModalOptions Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|id|`string`|--|Required, popup id|[Custom Dialog](demo#custom-dialog)|
|width|`string`|--|Optional, popup width (e.g. '300px')|[Custom Dialog](demo#custom-dialog)|
|zIndex|`number`|1050|Optional, popup z-index value|
|backDropZIndex|`number`|1049|Optional, popup backdrop z-index value|
|component|`Type<any>`|--|Optional, popup component; the popup displays the component content|[Custom Dialog](demo#custom-dialog)|
|injector|`Injector`|--|Optional, you can specify the injector to be used as the parent of the component.|
|data|`object`|--|Optional, properties passed into the component instance|[Custom Dialog](demo#custom-dialog)|
|showAnimation|`boolean`|true|Optional, whether to show animation|[Custom Dialog](demo#custom-dialog)|✔|
|backdropCloseable|`boolean`|true|Optional, whether the popup can be closed by clicking the blank area|[Custom Dialog](demo#custom-dialog)|
|componentFactoryResolver|`ComponentFactoryResolver`|--|Optional, custom dynamic rendering component resolver|
|onClose|`Function`|--|Optional, function called back after the popup is closed|[Custom Dialog](demo#custom-dialog)|
|beforeHidden|`Function\|Promise\|Observable`|--|Optional, callback before the window is closed|
|placement|`enum('center'\|'top'\|'bottom'\|'unset')`|'center'|Optional, the position where the popup appears; setting it to unset avoids transform styles affecting content positioning|
|offsetX|`string`|'0px'|Optional, horizontal offset of the popup|
|offsetY|`string`|'0px'|Optional, vertical offset of the popup|
|bodyScrollable|`boolean`|true|Optional, whether the body is scrollable after the modal is opened; scrollable by default. When false, the scrollbar is hidden, which may cause jitter. You can set a fixed outer container to avoid both scrolling and jitter|[Avoid Scrolling and Jitter via a Fixed Outer Container](demo#template-fixed)|
|contentTemplate|`TemplateRef<any>`|--|Optional, popup content template; incompatible with component|[Custom Popup Content Template](demo#template-content)|
|escapable|`boolean`|true|Optional, whether the popup can be closed with the esc key|
|cssClass|`string`|--|Optional, custom class name for the outermost Modal container|

### Modal Demo

Modal HTML

```html
<div [dMovable]="true" [handle]="header" [moveEl]="parent">
  <div class="header" #header>Modal Template Content</div>
  <div class="body">
    <div *ngIf="data?.content">{{ data?.content }}</div>
  </div>
  <div class="footer">
    <d-button bsStyle="primary" (btnClick)="onSubmit()" circled="true">Ok</d-button>
    <d-button bsStyle="common" (btnClick)="onClose()" circled="true">Cancel</d-button>
  </div>
</div>
```

Modal TS

```ts
import { Component, ElementRef, Input, OnInit } from '@angular/core';
import { ModalComponent } from '@avenueui/ng-devui/modal';

@Component({
  selector: 'd-modal-content',
  templateUrl: './modal-content.component.html',
  styleUrls: ['./modal-content.component.scss'],
})
export class ModalContentComponent implements OnInit {
  @Input() data: any;
  @Input() modalInstance: ModalComponent;

  constructor(private elr: ElementRef) {}

  parent: HTMLElement;

  ngOnInit() {
    this.parent = this.elr.nativeElement.parentElement;
    console.log(this.data);
  }

  onSubmit() {
    this.modalInstance.hide();
  }

  onClose() {
    this.modalInstance.hide();
  }
}
```

Modal CSS

```css
.header {
  padding: 32px 32px 0 32px;
  height: 56px;
  position: relative;
  border: none;
  font-size: $devui-font-size-modal-title;
  font-weight: bold;
  vertical-align: middle;
}

.body {
  padding-top: 20px;
  padding-right: 32px;
  padding-bottom: 20px;
  padding-left: 32px;
}

.footer {
  border-top: none;
  padding-bottom: 20px;
  text-align: center;
}
```

## dialog

**Open dialog**: dialogService.**open** ( ~ : **IDialogOptions** )

### IDialogOptions Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|id|`string`|--|Required, popup id|[Standard Dialog](demo#standard-dialog)|
|width|`string`|--|Optional, popup width (e.g. '300px')|[Standard Dialog](demo#standard-dialog)|
|zIndex|`number`|1050|Optional, popup z-index value|[Message Hint](demo#message-hint)|
|backDropZIndex|`number`|1049|Optional, popup backdrop z-index value|
|maxHeight|`string`|--|Optional, popup maximum height (e.g. '600px')|[Standard Dialog](demo#standard-dialog)|
|title|`string`|--|Optional, popup title; when neither a title nor a popup type is configured, the title placeholder height is removed|[Standard Dialog](demo#standard-dialog)|
|content|`string\|Type<any>`|--|Optional, popup content; supports strings and components|[Standard Dialog](demo#standard-dialog)|
|html|`boolean`|--|<font color="red"> Risk of XXS injection; will be deprecated soon. Consumers should replace it with a template or component type as soon as possible.</font>Optional, whether content is HTML code|[Warning Popup](demo#message-hint)|
|injector|`Injector`|--|Optional, you can specify the injector to be used as the parent of the component.|
|data|`object`|--|Optional, when content is a Component, the properties passed to the Component instance|[Standard Dialog](demo#standard-dialog)|
|buttons|`array`|--|Optional, popup buttons; supports custom text, style, disabled state, and click event|[Standard Dialog](demo#standard-dialog)|
|showAnimation|`boolean`|true|Optional, whether to show animation,|[Intercepting Dialog Close](demo#intercept-dialog-closed)|✔|
|backdropCloseable|`boolean`|true|Optional, whether the popup can be closed by clicking the blank area,|[Intercepting Dialog Close](demo#intercept-dialog-closed)|
|componentFactoryResolver|`ComponentFactoryResolver`|--|Optional, custom dynamic rendering component resolver,|
|onClose|`Function`|--|Optional, function called back after the popup is closed,|[Standard Dialog](demo#standard-dialog)|
|beforeHidden|`Function\|Promise\|Observable`|--|Optional, can prevent the dialog from closing|[Intercepting Dialog Close](demo#intercept-dialog-closed)|
|dialogtype|`string`|'standard'|Optional, popup type; there are four choices<br />`'standard' \|'success' \|'failed' \|'warning' \|'info'`|[Message Hint](demo#message-hint)|
|draggable|`boolean`|true|Optional, whether the popup can be dragged|
|placement|`enum('center'\|'top'\|'bottom'\|'unset')`|'center'|Optional, the position where the popup appears,, setting it to unset avoids transform styles affecting content positioning|
|offsetX|`string`|'0px'|Optional, horizontal offset of the popup|
|offsetY|`string`|'0px'|Optional, vertical offset of the popup|
|bodyScrollable|`boolean`|true|Optional, whether the body is scrollable after the dialog is opened; scrollable by default. When false, the scrollbar is hidden, which may cause jitter. You can set a fixed outer container to avoid both scrolling and jitter|[Avoid Scrolling and Jitter via a Fixed Outer Container](demo#template-fixed)|
|contentTemplate|`TemplateRef<any>`|--|Optional, popup content template; incompatible with content|[Custom Popup Content Template](demo#template-content)|
|escapable|`boolean`|true|Optional, whether the popup can be closed with the esc key|
|showCloseBtn|`boolean`|true|Optional, whether to show the close button|

### Dialog Demo

Dialog HTML

```html
<div>
  Dialog Content
  <div>name: {{ data.name }}</div>
  <div>age: {{ data.age }}</div>
  <div>address: {{ data.address }}</div>
</div>
```

Dialog TS

```ts
import { Component, Input, OnInit } from "@angular/core";
import { ModalComponent } from "@avenueui/ng-devui/modal";
@Component({
  selector: "d-dialog-content",
  templateUrl: "./dialog-content.component.html",
})
export class DialogContentComponent implements OnInit {
  @Input() data: any;
  @Input() modalInstance: ModalComponent;
  @Input() modalContentInstance;

  ngOnInit(): void {
    console.log("modalInstance", this.modalInstance);
    console.log("modalContentInstance", this.modalContentInstance);
  }
}
```

### ModalOpenResult

|Property|Type|Description|
|---|---|---|---|
|modalInstance|`ModalComponent`|Returns the Modal object, which can be used as the context of contentTemplate|[Standard Dialog](demo#standard-dialog)|
|modalContentInstance|`Type<any>`|Returns the Modal content object|[Standard Dialog](demo#standard-dialog)|

### modalInstance Public Methods

|Method Name|Parameters|Default|Description|
|---|---|---|---|---|
|hide|---|---|Closes the modal|[Standard Dialog](demo#standard-dialog)|
|updateButtonOptions|buttons|[]|Dynamically updates the button configuration in the dialog, such as disabled|[Updating Popup Button State](demo#update-button-options)|

### buttons Type Definition

```javascript
buttons: Array<{
    id?: string;
    cssClass?: string;
    text: string;
    handler: ($event: Event) => void;
    btnwidth?: string;
    autofocus?: boolean;
    disabled?: boolean;
  }>;
```

## dMoveable Directive

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|dMoveable|`boolean`|false|Optional, whether to enable drag-to-move functionality|[Custom Dialog](demo#custom-dialog)|
|handle|`HTMLElement`|--|Optional, the element that can be dragged|[Custom Dialog](demo#custom-dialog)|
|moveEl|`HTMLElement`|--|Optional, the block being dragged; defaults to the element using the dMoveable directive|[Custom Dialog](demo#custom-dialog)|
|disableSelectText|`boolean`|false|Optional, prevents text selection while dragging||
|checkParentRect|`boolean`|false|Optional, calculates the drag range based on the parent container of the dragged object||
