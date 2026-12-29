# How to Use

Import it in the module:

```ts
import { AutoCompleteModule } from "@avenueui/ng-devui/auto-complete";
```

```html
<div>
  <input
    dTextInput
    type="text"
    name="language"
    placeholder="Search"
    [minLength]="0"
    [(ngModel)]="selectItem"
    dAutoComplete
    [source]="languages"
    [maxHeight]="400"
  />
</div>
<pre>{{ (selectItem | json) || 'No language select!' }}</pre>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-auto-complete-basic",
  templateUrl: "./auto-complete-demo-basic.component.html",
})
export class AutoDemoBasicComponent {
  selectItem: any;
  languages = [
    "C#",
    "C",
    "C++",
    "CPython",
    "Java",
    "JavaScript",
    "Go",
    "Python",
    "Ruby",
    "F#",
    "TypeScript",
    "SQL",
    "LiveScript",
    "CoffeeScript",
  ];
}
```

## dAutoComplete

### dAutoComplete Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|source|`Array<any>`|--|Required, but can be omitted if searchFn exists|[Basic Usage](demo#basic-usage)|
|allowEmptyValueSearch|`boolean`|false|Optional. Whether to perform a search suggestion when the value of the bound input is empty|[Custom Template Display](demo#auto-custom)|
|appendToBody|`boolean`|false|Optional. Whether to append the dropdown popup to body|[Custom Template Display](demo#auto-custom)|
|appendToBodyDirections|`Array<AppendToBodyDirection \|ConnectedPosition>`|['rightDown', 'leftDown', 'rightUp', 'leftUp']|Optional. The direction array prefers the positions nearer the front of the array. For AppendToBodyDirection and ConnectedPosition, refer to dropdown|[Custom Template Display](demo#auto-custom)|
|appendToBodyScrollStrategy|`"close" \| "noop" \| "reposition"`|'reposition'|Optional. The policy for handling the popup during scrolling. See [AppendToBodyScrollStrategyType Description](#appendtobodyscrollstrategytype)||✔|
|disabled|`boolean`|false|Optional. Whether to disable the directive|[Set Disabled](demo#auto-disable)|
|delay|`number`|300|Optional. A search query is performed only after the delay has elapsed and a new value is entered (`ms`)|[Custom Template Display](demo#auto-custom)|
|disabledKey|`string`|--|Optional. Disables a single option. When the type of the passed-in source option is an object, for example set to 'disabled', the option is disabled when the disabled property of the object is true, e.g. { label: xxx, disabled: true }|[Set Disabled](demo#auto-disable)|
|itemTemplate|`TemplateRef`|--|Optional. Custom display template|[Custom Template Display](demo#auto-custom)|
|noResultItemTemplate|`TemplateRef`|--|Optional. The result displayed when there is no matching item|[Custom Template Display](demo#auto-custom)|
|formatter|`(item: any) => string`|[defaultFormatter](#defaultformatter)|Optional. Formatting function|[Set Disabled](demo#auto-disable)|
|isSearching|`boolean`|false|Optional. Whether it is searching, used to control whether searchingTemplate is displayed|[Custom Template Display](demo#auto-custom)|
|searchingTemplate|`TemplateRef`|--|Optional. Custom template displayed while searching|[Custom Template Display](demo#auto-custom)|
|sceneType|`string`|--|Optional. Values are 'select', 'suggest'|[Enable Lazy Load](demo#auto-lazy-load)|
|searchFn|`(term: string) => Observable<any[]>`|[defaultSearchFn](#defaultsearchfn)|Optional. Custom search filtering|[Custom Data Matching Method](demo#auto-object)|
|tipsText|`string`|'Recently Entered'|Optional. Hint text|[Set Disabled](demo#auto-disable)|
|latestSource|`Array<any>`|--|Optional. Recently entered|[Recently Entered](demo#auto-latest)|
|valueParser|`(item: any) => any`|[defaultValueParse](#defaultvalueparse)|Optional. Processes the data after selection|[Enable Lazy Load](demo#auto-lazy-load)|
|enableLazyLoad|`boolean`|false|Optional. Whether lazy loading is allowed|[Enable Lazy Load](demo#auto-lazy-load)|
|dAutoCompleteWidth|`number`|--|Optional. Adjusts the width (`px`)|
|showAnimation|`boolean`|true|Optional. Whether to enable animation||✔|
|maxHeight|`number`|`300`|Optional. The maximum height of the suggestion box||
|cdkOverlayOffsetY|`number`|`0`|Optional. The Y-axis offset when appendToBody is true|
|showGlowStyle|`boolean`|true|Optional. Whether to display the floating glow effect|

### dAutoComplete Events

|Parameter|Type|Description|
|---|---|---|
|loadMore|`EventEmitter<ComponentRef<AutoCompletePopupComponent>>`|Optional. The lazy-load trigger event, used together with `enableLazyLoad`. Use `$event.loadFinish()` to close the loading state, where \$event is the instance of AutoCompletePopupComponent|[Enable Lazy Load](demo#auto-lazy-load)|
|selectValue|`EventEmitter<any>`|Optional. The callback after an option is selected|[Enable Lazy Load](demo#auto-lazy-load)|
|transInputFocusEmit|`EventEmitter<{focus: boolean, popupRef: ComponentRef<AutoCompletePopupComponent>}>`|Optional. The callback when the Input is focused|[Enable Lazy Load](demo#auto-lazy-load)|
|toggleChange|`EventEmitter<boolean>`|Optional. Triggered when the dropdown is toggled; returns whether the dropdown is opened|

## Interface & Type Definitions

### defaultSearchFn

```ts
defaultSearchFn = (term) => {
  return of(
    this.source.filter(
      (lang) =>
        this.formatter(lang).toLowerCase().indexOf(term.toLowerCase()) !== -1
    )
  );
};
```

term is the entered keyword.

### defaultFormatter

```ts
defaultFormatter = (item) => (item ? item.label || item.toString() : "");
```

item is the data item.

### defaultValueParse

```ts
defaultValueParse = (item) => item;
```

item is the data item.

Please refer to [CDK Component Description](https://material.angular.io/cdk/overlay/api#ScrollStrategyOptions)
