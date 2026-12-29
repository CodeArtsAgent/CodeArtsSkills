# How to Use

Import in your module:

```ts
import { ToastModule } from "@avenueui/ng-devui/toast";
```

```html
<d-toast [lifeMode]="'single'" [value]="msgs2"></d-toast>
```

```typescript
import { Component, TemplateRef, ViewChild } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  msgs2: Array<Object> = [
    {
      life: 3000,
      summary: "Summary",
      content: "This is a test text. This is a test text. This is a test text.",
    },
    {
      life: 6000,
      severity: "info",
      summary: "Summary",
      content: "This is a test text. This is a test text. This is a test text.",
    },
    {
      severity: "success",
      summary: "Success",
      content: "This is a test text. This is a test text. This is a test text.",
    },
    {
      severity: "warn",
      summary: "Warn",
      content: "This is a test text. This is a test text. This is a test text.",
    },
    {
      severity: "error",
      summary: "Error",
      content: "This is a test text. This is a test text. This is a test text.",
    },
    {
      severity: "loading",
      summary: "Loading",
      content: "This is a test text. This is a test text. This is a test text.",
    },
  ];
}
```

## d-toast

### d-toast Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|value|[`Array<Message>`](#message)|--|Required. Array of message content. See the Message object definition below|[Basic Usage](demo#basic-usage)|
|life|`number`|5000|Optional. Timeout, in milliseconds, after which it disappears automatically. Hovering prevents disappearance. Defaults to 5000 ms for common, success, and info types, and 10000 ms for error and warning types|[Timeout](demo#life)|
|lifeMode|`string`|global|Optional. Timeout mode. Preset values are global and single. Defaults to global, where all messages use life or the preset timeout of the first message in the group; when set to single, each message uses its own timeout. See the life definition in Message|[Separate Timeout per Message](demo#single)|
|sticky|`boolean`|false|Optional. Whether it is persistent. Closes automatically by default|
|style|`{[klass:string]:any;}`|--|Optional. Style. See [ngStyle](https://angular.cn/api/common/NgStyle)||
|styleClass|`string`|--|Optional. Class name.||
|styleMode|`block\|bar`|'block'|Optional. Style mode. Two styles: `block` and `bar`.|[Style Mode](demo#style-mode)|
|appendUpperLimit|`number`|0|Optional. Within this value, new messages are appended instead of clearing existing messages. Note that inserting new messages resets the duration of existing messages. Not enabled when set to 0.|[Append Display](demo#append)|

### d-toast Events

|Parameter|Type|Description|
|---|---|---|
|closeEvent|`EventEmitter<any>`|Optional. Returns the content of a single message that was manually closed or disappeared automatically|
|valueChange|`EventEmitter<Message[]>`|Optional. Returns the array of remaining messages after a change (manually closed or disappeared automatically). See the Message object definition below|

## Interfaces & Type Definitions

### Message

The detail parameter of Message carries an XSS injection risk and will be deprecated soon. Consumers must protect themselves according to their own scenarios.

```ts
export interface Message {
  severity?: string; // Preset values are common, success, error, warn, info. For timeouts, see the life description; when not set or not a preset value, the timeout is 5000 ms, and warn and error are 10000 ms
  summary?: string; // Message title. When a timeout is set but no title is set, the title and close button are not displayed
  content?: string | TemplateRef<any>; // Message content. Supports plain text and templates. Recommended
  life?: number; // Timeout of a single message. lifeMode must be set to single. Each message uses its own timeout; if this mode is enabled but the value is not set, the timeout is determined by severity
  id?: any; // Message ID
}
```

## ToastService

Import in the component:

```ts
import { ToastService } from "@avenueui/ng-devui/toast";
```

Declare in the constructor of the component:

```ts
constructor( private toastService: ToastService ) {}
```

Use on the page:

```html
<d-button (click)="openToast()">click me show simplest toast!</d-button>
In the openToast function, call toastService.open() to open the global toast notification. The returned value is an instance whose sticky is false by default, meaning it closes automatically. If sticky is set to true, it is persistent; call close() on the instance to
close the global toast notification.
```

```ts
this.toastService.open({
  value: [{ severity: "info", summary: "Summary", content: "Details" }],
});
```

### ToastService Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|value|[`Array<Message>`](#message)|--|Required. Array of message content. See the Message object definition below|[Service Invocation](demo#toast-service)|
|life|`number`|5000|Optional. Timeout, in milliseconds, after which it disappears automatically. Hovering prevents disappearance. Defaults to 5000 ms for common, success, and info types, and 10000 ms for error and warning types|[Service Invocation](demo#toast-service)|
|lifeMode|`string`|global|Optional. Timeout mode. Preset values are global and single. Defaults to global, where all messages use life or the preset timeout of the first message in the group; when set to single, each message uses its own timeout. See the life definition in Message|[Service Invocation](demo#toast-service)|
|sticky|`boolean`|false|Optional. Whether it is persistent. Closes automatically by default|[Service Invocation](demo#toast-service)|
|style|`{[klass:string]:any;}`|--|Optional. Style. See [ngStyle](https://angular.cn/api/common/NgStyle)|[Service Invocation](demo#toast-service)|
|styleClass|`string`|--|Optional. Class name.|[Service Invocation](demo#toast-service)|
|injector|`Injector`|--|Optional. Can specify the injector to be used as the parent of the component.|
|componentFactoryResolver|`ComponentFactoryResolver`|--|Optional. Can specify the injector to be used as the parent of the component.|

Receives the emitted data. closeEvent returns the content of a single message that was manually closed or disappeared automatically; valueChange returns the array of remaining messages after a change (manually closed or disappeared automatically). See the [`Array<Message>`](#message) object definition in Interfaces & Type Definitions:

```ts
const results = this.toastService.open({
  value: [
    { severity: "info", summary: "Summary", content: "First line details" },
    { severity: "error", summary: "Summary", content: "Second line details" },
    { severity: "error", summary: "Summary", content: "Third line details" },
  ],
  sticky: true,
  style: { width: "600px", color: "red" },
  styleClass: "myCustom-toast",
  life: 5000,
  lifeMode: "single ",
});
// Receives data emitted by closeEvent
results.toastInstance.closeEvent.subscribe((value: any) => {
  console.log("closeEvent", value);
});
// Receives data emitted by valueChange
results.toastInstance.valueChange.subscribe((value: any) => {
  console.log("valueChange", value);
});
this.results = results;
console.log("results", this.results);

// Because sticky: true sets a persistent notification, it needs to be closed manually. Call close() on the returned instance to close the global notification
this.results.toastInstance.close();
//Close the notification at the specified index
this.results.toastInstance.close(1);
//Close the notification with the specified content
this.results.toastInstance.close({
  severity: "info",
  summary: "Summary",
  content: "First line details",
});
```

## Global Configuration beforeToastShow to Intercept Popup Notifications

Used to obtain the global notification content or prevent the notification from popping up. It is recommended to configure it at the same level as or a higher level than the component that invokes the notification.

```ts
import { DevConfigService } from '@avenueui/ng-devui/utils';

constructor(private devConfigService: DevConfigService) {
  this.devConfigService.set('global', {
    beforeToastShow: (content, source) => {
      /* content is the value data obtained by the component */
      console.log(content);
      /* source represents the message source. This parameter is optional and can be omitted. 'component' is from the d-toast component, 'service' is from service invocation. */
      console.log(`from ${source}`);
      /* No return value or returning true sends the notification normally; returning false prevents the notification from being sent. Note that in service invocation this causes the open method to return no value, so null checks are required. */
      return true;
    },
  });
}
```
