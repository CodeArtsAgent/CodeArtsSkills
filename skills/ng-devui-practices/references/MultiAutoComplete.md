# How to Use

Import it in your module:

```ts
import { MultiAutoCompleteModule } from "@avenueui/ng-devui/multi-auto-complete";
```

```html
<d-multi-auto-complete
  [placeholder]="'Select one...'"
  [source]="languages"
  [(ngModel)]="multiItems"
  [appendToBody]="true"
  [appendToBodyDirections]="['leftDown', 'leftUp']"
></d-multi-auto-complete>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-multi-auto-complete-default",
  templateUrl: "./multi-auto-complete-demo-default.component.html",
})
export class MultiAutoCompleteDemoDefaultComponent {
  multiItems: string[] = ["C#", "C", "C++", "CPython", "Java"];
  latestSource: string[] = ["SQL", "LiveScript", "CoffeeScript"];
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

## d-multi-auto-complete

### d-multi-auto-complete Parameters

- This component is implemented based on dAutoComplete. Parameters such as itemTemplate and noResultItemTemplate are used the same way as in dAutoComplete (for such parameters, follow the Demo links to refer to dAutoComplete usage).

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|appendToBody|`boolean`|--|Optional, whether to appendToBody|[Basic Usage](demo#basic-usage)|
|appendToBodyDirections|`Array<AppendToBodyDirection \|ConnectedPosition>`|`['rightDown', 'leftDown', 'rightUp', 'leftUp']`|Optional, direction array; positions earlier in the array are preferred. For AppendToBodyDirection and ConnectedPosition, refer to dropdown|[Basic Usage](demo#basic-usage)|
|width|`number`|--|Optional, controls the drop-down width, used with appendToBody (`px`)||
|disabled|`boolean`|--|Optional, whether to disable|[Using the Disabled State](demo#auto-complete-disabled)|
|disabledKey|`string`|--|Optional, disables a single option. When the passed source option type is an object, for example if set to 'disabled', then when the object's disabled property is true, such as { label: xxx, disabled: true }, that option is disabled|[Setting Disabled](demo#auto-disable)|
|source|`Array<any>`|--|Optional, data list|[Basic Usage](demo#basic-usage)|
|itemTemplate|`TemplateRef`|--|Optional, drop-down option template|[Custom Template Display](demo#auto-custom)|
|noResultItemTemplate|`TemplateRef`|--|Optional, template shown when there is no result|[Custom Template Display](demo#auto-custom)|
|delay|`number`|300|Optional, starts the query after the input ends with a delay in milliseconds (`ms`)|[Custom Template Display](demo#auto-custom)|
|searchFn|`(term: string) => Observable<any[]>`|[`defaultSearchFn`](#defaultsearchfn)|Optional, custom search filtering|[Custom Matching Method](demo#auto-complete-array)|
|formatter|`(item: any) => string`|[`defaultFormatter`](#defaultformatter)|Optional, custom display content for item data; by default shows item.label or item.toString()|[Setting Disabled](demo#auto-disable)|
|valueParser|`(item: any) => any`|[`defaultValueParse`](#defaultvalueparse)|Optional, transforms the selected data|[Enabling Lazy Loading](demo#auto-lazy-load)|
|tipsText|`string`|--|Optional, hint text|[Setting Disabled](demo#auto-disable)|
|placeholder|`string`|--|Optional, placeholder|[Basic Usage](demo#basic-usage)|
|latestSource|`Array<any>`|--|Optional, recently entered values|[Recent Input](demo#auto-latest)|
|showAnimation|`boolean`|true|Optional, whether to enable animation||✔|
|cssClass|`string`|--|Optional, className of the input box|
|showGlowStyle|`boolean`|true|Optional, whether to show the hover glow effect|
|retainInputValue|`boolean`|false|Optional, whether to clear the input after creating a tag|

### d-multi-auto-complete Events

|Parameter|Type|Default|Description|
|---|---|---|---|
|autoSubmit|`EventEmitter<any>`|--|Optional, returns the currently selected data when the currently selected data changes|[Custom Matching Method](demo#auto-complete-array)|

## Interfaces & Type Definitions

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
