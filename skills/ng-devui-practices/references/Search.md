# How to Use

Import in your module:

```ts
import { SearchModule } from "@avenueui/ng-devui/search";
```



```html
<d-search [isKeyupSearch]="true" (searchFn)="onSearch($event)"></d-search>
```

```typescript
import { Component, OnInit } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  onSearch(term) {
    console.log(term);
  }
}
```

## d-search

## d-search Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|size|`string`|''|Optional. Size of the search box. Three options: lg, '', sm|[Basic Usage](demo#basic-usage)|
|placeholder|`string`|'Please Input keywords'|Optional. Placeholder of the input box|
|maxLength|`number`|Number.MAX_SAFE_INTEGER|Optional. max-length of the input box|[Two-way Binding](demo#bidirectional-binding)|
|delay|`number`|300|Optional. Delay of debounceTime|
|disabled|`boolean`|false|Optional. Whether the input box is disabled|[Basic Usage](demo#basic-usage)|
|autoFocus|`boolean`|false|Optional. Whether the input box is auto-focused|[Auto Focus](demo#auto-focus)|
|isKeyupSearch|`boolean`|false|Optional. Whether searchFn is triggered immediately upon input|[Basic Usage](demo#basic-usage)|
|iconPosition|`string`|'right'|Optional. Position of the search icon. Two options: 'left' / 'right'|[Search Icon on the Left](demo#icon-left)|
|noBorder|`boolean`|false|Optional. Whether to display the border|[No Border](demo#search-no-border)|
|styleType|`'default' \|'gray'`|'default'|Optional. 'default' is the default style with a bordered white background, 'gray' is the borderless style with a gray background|[No Border](demo#search-no-border)|✔|
|cssClass|`string`|''|Optional. Supports passing a class name to the input box||

## d-search Events

|Event|Type|Description|
|---|---|---|---|
|searchFn|`string`|Callback triggered by pressing Enter or clicking the search button; returns the value entered in the text box|[Basic Usage](demo#basic-usage)|
