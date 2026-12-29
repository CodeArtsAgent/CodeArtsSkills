# How to Use

Import in your module:

```ts
import { TagsInputModule } from "@avenueui/ng-devui/tags-input";
```

```html
<d-tags-input
  [displayProperty]="taskTagConfig.displayProperty"
  [placeholder]="taskTagConfig.placeholder"
  [multiline]="taskTagConfig.multiline"
  [suggestionList]="suggestionList"
  [generateOptionFromInput]="false"
  [(ngModel)]="tagList"
  (valueChange)="getTagValue($event)"
>
</d-tags-input>
```

```typescript
import { Component, OnInit } from "@angular/core";

@Component({
  selector: "d-tags-input-basic",
  templateUrl: "./basic.component.html",
})
export class TagsInputDemoBasicComponent implements OnInit {
  taskTagConfig: any;
  tagList = [];
  suggestionList = [];

  ngOnInit() {
    this.tagList = [{ id: 1769, name: "inputTag" }];
    this.taskTagConfig = {
      displayProperty: "name",
      maxLength: 24,
      minLength: 1,
      maxTags: 4,
      maxHeight: "84px",
      multiline: false,
      placeholder: "Add a tag",
      spellcheck: false,
      caseSensitivity: false,
      isAddBySpace: true,
    };
    this.suggestionList = [
      { name: "item1" },
      { name: "item2" },
      { name: "item3" },
      { name: "item4" },
      { name: "item5" },
      { name: "item6" },
      { name: "item7" },
      { name: "item8" },
    ];
  }

  getTagValue(value) {
    console.log(value);
  }
}
```

## TagsInput

### d-tags-input Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|tags|`Array`|[]|Required. Records the entered tags and the list of selected tags|[Basic Usage](demo#basic-usage)|
|displayProperty|`string`|'name'|Optional. Property name used by list items|[Basic Usage](demo#basic-usage)|
|placeholder|`string`|''|Optional. Placeholder of the input box|[Basic Usage](demo#basic-usage)|
|maxPlaceholder|`string`|'Maximum number reached: '|Optional. Placeholder of the input box when the number of input tags reaches the maximum. Not displayed when set to an empty string||
|minLength|`number`|3|Optional. Minimum length of input tag content|[Basic Usage](demo#basic-usage)|
|maxLength|`number`|524288|Optional. Maximum length of input tag content|[Basic Usage](demo#basic-usage)|
|minTags|`number`|0|Optional. Minimum number of tags that can be entered|[Basic Usage](demo#basic-usage)|
|maxTags|`number`|Number.MAX_SAFE_INTEGER|Optional. Maximum number of tags that can be entered|[Basic Usage](demo#basic-usage)|
|caseSensitivity|`boolean`|false|Optional. Case sensitivity. Case is ignored by default|[Basic Usage](demo#basic-usage)|
|spellcheck|`boolean`|true|Optional. Whether spelling check is enabled for the input box|[Basic Usage](demo#basic-usage)|
|isAddBySpace|`boolean`|true|Optional. Whether the space key can be used to enter a tag|[Basic Usage](demo#basic-usage)|
|showSuggestion|`boolean`|true|Optional. Whether to hide the dropdown list, so that tags can only be added by input|[Basic Usage](demo#basic-usage)|
|suggestionList|`Array`|[]|Optional. Dropdown options, i.e. the default list of selectable tags|[Basic Usage](demo#basic-usage)|
|<span style="white-space:nowrap">checkBeforeGenerate</span>|`Function`|--|Optional. Custom validation function of type (newTag: string) => boolean, used to determine whether the option generation is allowed|[Customization](demo#customize)|
|checkBeforeAdd|`Function\|Promise\|Observable`|--|Optional. Custom validation function of type (newTag: string) => boolean, Promise<boolean>, or Observable<boolean>|[Customization](demo#customize)|
|disabled|`boolean`|false|Optional. Disabled (grayed-out) state|[Basic Usage](demo#basic-usage)|
|showAnimation|`boolean`|true|Optional. Whether to enable animation||✔|
|appendToBody|`boolean`|false|Optional. Whether the dropdown popup is appended to body|[Customization](demo#customize)|
|appendToBodyScrollStrategy|`AppendToBodyScrollStrategyType`|'reposition'|Optional. Popup handling strategy when scrolling. See [AppendToBodyScrollStrategyType description](#appendtobodyscrollstrategytype)||✔|
|itemTemplate|`TemplateRef`|--|Optional. Custom template for displaying options|[Customization](demo#customize)|
|tagTemplate|`TemplateRef`|--|Optional. Custom template for displaying tags|[Customization](demo#customize)|
|noResultItemTemplate|`TemplateRef`|--|Optional. Custom display result when there is no matching item||
|virtualScroll|`boolean`|false|Optional. Whether to use virtual scrolling, used in large data scenarios|[Virtual Scrolling](demo#virtual-scroll)|
|multiline|`boolean`|true|Optional. Whether the component is displayed in two rows. When true, it is used with maxHeight to control whether selected tags are displayed in multiple rows|[Basic Usage](demo#basic-usage)|
|maxHeight|`string`|--|Optional. Maximum height of the container of selected tags|[Basic Usage](demo#basic-usage)|
|generateOptionFromInput|`boolean`|true|Optional. Whether to allow adding the input content as a new option|[Basic Usage](demo#basic-usage)|

### d-tags-input Events

|Event|Type|Description|
|---|---|---|---|
|valueChange|`EventEmitter<any>`|Called after an option is selected, with the value of the current selected item as the parameter. If you need to get the values of all selection states, use (ngModelChange)|[Basic Usage](demo#basic-usage)|
|searchChange|`EventEmitter<any>`|Triggered when the content of the input box changes; returns the input value|[Customization](demo#customize)|

## Interfaces & Type Definitions

### AppendToBodyScrollStrategyType

```typescript
export type AppendToBodyScrollStrategyType = "close" | "noop" | "reposition";
```

Please refer to the [CDK component documentation](https://material.angular.io/cdk/overlay/api#ScrollStrategyOptions)
