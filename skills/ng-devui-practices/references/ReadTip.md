# How to Use

Import it in your module:

```ts
import { ReadTipModule } from "@avenueui/ng-devui/read-tip";
```

```html
<div dReadTip [readTipOptions]="readTipOptions">
  <h1>Let's see how to use ReadTip</h1>
  <p>Set selector to display readtip</p>
  <p>The following is the target you want to show readtip</p>
  <span>&#64;Jack</span>
</div>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-demo-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  readTipOptions = {
    rules: {
      selector: ".readtip-target",
      title: "Name: Jack",
      content: "This is Jack's profile",
    },
  };
}
```

## dReadTip

### dReadTip Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|readTipOptions|[`ReadTipOptions`](#readtipoptions)|[See below](#readtipoptions)|Required, configures the tip options|[Basic Usage](demo#basic)|
|readTipOptions.rules|[`ReadTipRules`](#readtiprules)|--|Required, configures the readtip content|[Readtip with Multiple Tips](demo#multi-readtip)|
|contentTemplate|`TemplateRef<any>`|--|Optional, pass in a template to display the readtip content|[Displaying Content via a Template](demo#readtip-template)|

## Interfaces & Type Definitions

### ReadTipOptions

```ts
export interface ReadTipOptions {
  trigger?: "hover" | "click"; // Default value is hover
  showAnimate?: boolean; // Default value is false
  mouseenterTime?: number; // Default value is 100
  mouseleaveTime?: number; // Default value is 100
  position?: PositionType | PositionType[]; // Default value is 'top'
  overlayClassName?: string; // Default value is an empty string
  appendToBody?: boolean; // Default value is true
  rules: ReadTipRules;
}
```

### ReadTipRules

```ts
export type ReadTipRules = ReadTipRule | ReadTipRule[];

export interface ReadTipRule {
  key?: string;
  selector: string;
  trigger?: "hover" | "click"; // Can be inherited from ReadTipOptions
  title?: string;
  content?: string;
  showAnimate?: boolean; // Can be inherited from ReadTipOptions
  mouseenterTime?: number; // Can be inherited from ReadTipOptions
  mouseleaveTime?: number; // Can be inherited from ReadTipOptions
  position?: PositionType | PositionType[]; // Can be inherited from ReadTipOptions
  overlayClassName?: string; // Can be inherited from ReadTipOptions
  appendToBody?: boolean; // Can be inherited from ReadTipOtions
  // customData is used together with template; customData is the context passed to the template, and the template content can be customized
  dataFn?: ({ element, rule: ReadTipRule }) => Observable<{
    title?: string;
    content?: string;
    template?: TemplateRef<any>;
    customData?: any;
  }>;
}
```
