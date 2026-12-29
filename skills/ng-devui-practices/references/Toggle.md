# How to Use

Import in your module:

```ts
import { ToggleModule } from "@avenueui/ng-devui/toggle";
```

```html
<d-toggle [checked]="true"></d-toggle>
<d-toggle
  [(ngModel)]="enable"
  [beforeChange]="beforeChange"
  (change)="onChange($event)"
></d-toggle>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  enable = true;

  beforeChange: (value: any) => Promise<boolean> = (currentValue) => {
    console.log("currentValue: " + currentValue);
    retrun true;
  };

  onChange(state) {
    console.log(state);
  }
}
```

## Toggle

### d-toggle Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|size|`'sm'\|''\|'lg'`|''|Optional. Size of the toggle|[Basic Usage](demo#basic-usage)|
|color|`string`|--|Optional. Custom color when the toggle is on|[Custom Style](demo#custom)|
|checked|`boolean`|false|Optional. Whether the toggle is on. Off by default|[Basic Usage](demo#basic-usage)|
|ngModel|`boolean`|false|Optional. Specifies whether it is currently on. Supports two-way binding|[Two-way Binding](demo#two-binding)|
|disabled|`boolean`|false|Optional. Whether to disable the toggle|[Basic Usage](demo#basic-usage)|
|checkedContent|`string\|TemplateRef`|--|<font color="red"> The html string type carries an XSS injection risk and will be deprecated soon. Consumers must protect themselves according to their own scenarios.</font> Optional. Inner template when the toggle is on|[Custom Style](demo#custom)|
|uncheckedContent|`string\|TemplateRef`|--|<font color="red"> The html string type carries an XSS injection risk and will be deprecated soon. Consumers must protect themselves according to their own scenarios.</font> Optional. Inner template when the toggle is off|[Custom Style](demo#custom)|
|beforeChange|`Function\|Promise\|()=> Observable<boolean>`|--|Optional. Callback before the toggle changes. Returns a boolean; returning false prevents the toggle from changing|[Two-way Binding](demo#two-binding)|

### d-toggle Events

|Event|Type|Description|
|---|---|---|---|
|change|`EventEmitter<boolean>`|Optional. Returns true when the toggle is on and false when off|[Callback Event](demo#callback)|
