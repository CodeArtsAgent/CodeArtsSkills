# How to Use

Import it in the module:

```ts
import { ButtonModule } from "@avenueui/ng-devui/button";
```

```html
<d-button>Primary</d-button>
<d-button bsStyle="primary" [bordered]="true"> Confirm </d-button>
<d-button bsStyle="common">Common</d-button>
<d-button [disabled]="true">Disabled</d-button>
<d-button bsStyle="danger" type="submit">Delete</d-button>
<d-button bsStyle="text" bsSize="lg">lgText</d-button>
<d-button [showLoading]="showLoading" (btnClick)="toggleLoading()">
  click me!
</d-button>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-button-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  showLoading = false;

  toggleLoading() {
    this.showLoading = true;
    setTimeout(() => {
      this.showLoading = false;
    }, 1000);
  }
}
```

## d-button

## d-button Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|id|`string`|--|Optional. Button id|
|type|`"button" \| "submit" \| "reset"`|'button'|Optional|
|bsStyle|`"common" \| "primary" \| "text" \| "danger"`|'primary'|Optional|
|bsSize|`"lg" \| "md" \| "sm" \| "xs"`|'md'|Optional|
|bordered|`boolean`|false|Optional. Whether there is a border|
|icon|`string`|--|Optional. Custom button icon|
|shape|`'circle'`|--|Optional. Custom button shape|
|showLoading|`boolean`|false|Optional. Whether to display the loading indicator|
|width|`string`|--|Optional. Button width|
|disabled|`boolean`|false|Optional. Whether to disable the button|
|autofocus|`boolean`|false|Optional. Whether the button automatically gains focus when it is loaded|
|loadingTemplateRef|`TemplateRef<any>`|--|Optional. The template displayed while the button is loading|

## d-button Events

|Parameter|Type|Description|
|---|---|---|
|btnClick|`EventEmitter<MouseEvent>`|Optional. The button click event; solves the issue that click is still triggered when disabled. Returns the mouse event object after the click|

## d-button-group

### d-button-group Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|size|`"lg" \| "md" \| "sm" \| "xs"`|'md'|Optional|

## Best Practices

- When there are multiple buttons in a row, there should be only one primary button
- Buttons usually use the default size
- Distinguish between "icon buttons" and "buttons"; "icon buttons" use the Icon component
- When using the Button component, an icon must use the icon property, e.g. a create button `<d-button icon="add"></d-button>`
