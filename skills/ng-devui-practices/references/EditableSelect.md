# How to Use

Import it in the module:

```ts
import { EditableSelectModule } from "@avenueui/ng-devui/editable-select";
```

```html
<h4>Selected Value List</h4>
<d-editable-select
  placeholder="Search"
  [source]="languages"
  [maxHeight]="300"
  [allowClear]="true"
  [enableSelectedValueList]="true"
  [(ngModel)]="associationListLang"
>
</d-editable-select>
<pre>Selected Language: {{ associationListLang || '--' }}</pre>
<h4>Full List</h4>
<d-editable-select
  placeholder="Search"
  [source]="languages"
  [maxHeight]="300"
  [allowClear]="true"
  [appendToBody]="true"
  [appendToBodyDirections]="['leftDown', 'leftUp']"
  [(ngModel)]="fullListLang"
  (selectItem)="selectItem($event)"
  (toggleChange)="toggleChange($event)"
>
</d-editable-select>
<pre>Selected Language: {{ fullListLang || '--' }}</pre>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-with-source",
  templateUrl: "./with-source.component.html",
})
export class WithSourceComponent {
  associationListLang = "Python";
  fullListLang = "TypeScript";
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

  selectItem(event) {
    console.log("select:", event);
  }

  toggleChange(event) {
    console.log("isOpen:", event);
  }
}
```

## d-editable-select

### d-editable-select Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|appendToBody|`boolean`|false|Optional. Whether to appendToBody the dropdown|[Basic Usage](demo#basic-usage)|
|appendToBodyDirections|`Array<AppendToBodyDirection \|ConnectedPosition>`|['rightDown', 'leftDown', 'rightUp', 'leftUp']|Optional. The direction array prefers the positions nearer the front of the array. For AppendToBodyDirection and ConnectedPosition, refer to dropdown|[Basic Usage](demo#basic-usage)|
|appendToBodyScrollStrategy|`AppendToBodyScrollStrategyType`|'reposition'|Optional. The policy for handling the popup during scrolling. See [AppendToBodyScrollStrategyType Description](#appendtobodyscrollstrategytype)||✔|
|width|`number`|--|Optional. Controls the width of the dropdown box; used with appendToBody (`px`)|
|ngModel|`any`|--|Optional. Binds the selected object; supports two-way binding|[Basic Usage](demo#basic-usage)|
|source|`Array<any>`|--|Required. The data list|[Basic Usage](demo#basic-usage)|
|allowClear|`boolean`|false|Optional. Whether clearing is allowed|[Basic Usage](demo#basic-usage)|
|disabled|`boolean`|false|Optional. When the value is true, disables the dropdown box|
|disabledKey|`string`|--|Optional. Sets the Key value of disabled options|[Set Disabled Options](demo#disable-data-with-source)|
|formatter|`(item: any) => string`|[defaultFormatter](#defaultformatter)|Optional. Formatting function||
|valueParser|`(item: any) => any`|[defaultValueParse](#defaultvalueparse)|Optional. Processes the data after selection||
|placeholder|`string`|''|Optional. The hint text when no item is selected|
|itemTemplate|`TemplateRef`|--|Optional. The template for dropdown menu items|
|noResultItemTemplate|`TemplateRef`|--|Optional. The template for when there are no results after searching the dropdown menu items|
|customViewTemplate|`TemplateRef`|--|Optional. Supports content customization for the custom area display|[Custom Area](demo#custom-area-usage)|
|customViewDirection|`'bottom' \|'right'\|'left'\|'top'`|'bottom'|Optional. The position of customViewTemplate relative to the dropdown list|[Custom Area](demo#custom-area-usage)|
|maxHeight|`number`|--|Optional. The maximum height of the dropdown menu (`px`)|[Basic Usage](demo#basic-usage)|
|searchFn|`(term: string) => Observable<any[]>`|[defaultSearchFn](#defaultsearchfn)|Optional. Custom search function|[Custom Matching Method](demo#with-search-function)|
|enableLazyLoad|`boolean`|false|Optional. Whether lazy loading is allowed|[Data Lazy Loading](demo#lazy-load)|
|enableSelectedValueList|`boolean`|false|Optional. Whether to display all dropdown options when a value is selected, with the selected value displayed as the placeholder|[Basic Usage](demo#basic-usage)|
|showAnimation|`boolean`|true|Optional. Whether to enable animation||✔|
|showGlowStyle|`boolean`|true|Optional. Whether to display the floating glow effect|

### d-editable-select Events

|Event|Type|Description|
|---|---|---|
|hoverItem|`EventEmitter<any>`|Optional. Output function; the mouseover event when the mouse stays on a dropdown option|[Custom Area](demo#custom-area-usage)|
|selectItem|`EventEmitter<any>`|Optional. Output function; triggered when an option in the dropdown list is selected|[Basic Usage](demo#basic-usage)|
|loadMore|`EventEmitter<ComponentRef<AutoCompletePopupComponent>>`|Optional. The lazy-load trigger event, used together with `enableLazyLoad`. Use `$event.loadFinish()` to close the loading state, where \$event is the instance of AutoCompletePopupComponent|[Data Lazy Loading](demo#lazy-load)|
|toggleChange|`EventEmitter<boolean>`|Optional. Output function; the dropdown open/close toggle event|[Basic Usage](demo#basic-usage)|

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

### AppendToBodyScrollStrategyType

```typescript
export type AppendToBodyScrollStrategyType = "close" | "noop" | "reposition";
```

Please refer to [CDK Component Description](https://material.angular.io/cdk/overlay/api#ScrollStrategyOptions)
