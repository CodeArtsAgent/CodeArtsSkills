# How to Use

Import it in your module:

```ts
import { InputGroupModule } from "@avenueui/ng-devui/input-group";
```

```html
<div>
  <d-input-group [prefixContent]="'duration'" [suffixContent]="'ms'">
    <input
      dTextInput
      [(ngModel)]="duration"
      [placeholder]="'Please enter execution duration.'"
    />
  </d-input-group>
  <br />
  <d-input-group [prefixContent]="'compare value'" [spliceType]="'right'">
    <input
      dTextInput
      [placeholder]="'Please enter'"
      [(ngModel)]="leftValue"
    />
    <d-select
      [(ngModel)]="comparisonSymbol"
      [options]="comparisonSymbols"
    ></d-select>
    <d-input-number [(ngModel)]="rightValue"></d-input-number>
  </d-input-group>
  <br />
  <d-input-group [suffixContent]="star">
    <input
      dTextInput
      [placeholder]="'Please enter the user name.'"
      [(ngModel)]="userName"
    />
  </d-input-group>
</div>

<ng-template #star>
  <d-icon [icon]="'icon-star'">
    <span iconPrefix>user name</span>
  </d-icon>
</ng-template>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-input-group-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  duration: number;
  leftValue = 240;
  rightValue = 8;
  comparisonSymbol = ">";
  comparisonSymbols = [">", "<", "="];
  userName = "Anonymous";
}
```

## d-input-group

### d-input-group Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|prefixContent|`'string \|TemplateRef<any`|--|Optional, sets the prefix|[Basic Usage](demo#basic-usage)|
|suffixContent|`'string\|TemplateRef<any`|--|Optional, sets the suffix|[Basic Usage](demo#basic-usage)|
|spliceType|`ISpliceType`|<pre>'standalone'</pre>|Optional, sets the adaptive splice type; note that it must be set on both sides of the splice|[Basic Usage](demo#basic-usage)|
|isEmbed|`boolean`|false|Optional, used with dTextInput to embed the prefix and suffix inside the input box|[Embedded Usage](demo#embed-usage)|
|disabled|`boolean`|false|Optional, used with isEmbed to set the disabled state|[Embedded Usage](demo#embed-usage)|

## Interfaces & Type Definitions

### ISpliceType

The default value is 'standalone'. Sets the adaptive splice type; note that it must be set on both sides of the splice

```ts
export type ISpliceType = "standalone" | "left" | "right" | "both";
```
