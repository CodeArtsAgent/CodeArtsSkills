# How to Use

Import it in your module:

```ts
import { TextInputModule } from "@avenueui/ng-devui/text-input";
```

```html
<h4>Default</h4>
<input dTextInput placeholder="Please Enter" id="textInput" />
<h4>Disabled</h4>
<input dTextInput placeholder="Please Enter" [disabled]="true" />
<h4>Error</h4>
<input dTextInput placeholder="Please Enter" [error]="true" />
<h4>Gray Mode</h4>
<input dTextInput placeholder="Please Enter" [styleType]="'gray'" />
```

```typescript
import { Component, OnInit } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {}
```

## dTextInput

### dTextInput Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|error|`boolean`|false|Optional, whether an input error is shown in the text box|
|size|`'sm'\|''\|'lg'`|''|Optional, text box size|
|showGlowStyle|`boolean`|true|Optional, whether to show the hover glow effect|
|styleType|`'default' \|'gray'`|'default'|Optional, default is the default style with a bordered white background, gray is the borderless gray background style|

## Best Practices

- placeholder must be set
