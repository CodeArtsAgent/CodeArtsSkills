# How to Use

Import in your module:

```typescript
import { SelectModule } from "@avenueui/ng-devui/select";
```

```html
<d-select [placeholder]="'Standard Input'" [options]="options"></d-select>
<d-select
  [filterKey]="'name'"
  [(ngModel)]="currentOption"
  [searchFn]="onSelectObject"
  [isSearch]="true"
  [multiple]="true"
  [searchPlaceholder]="'search options'"
  [ngModelOptions]="{ updateOn: 'blur' }"
>
</d-select>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-select-basic",
  templateUrl: "./select-basic.component.html",
})
export class SelectBasicComponent {
  currentOption = [];
  options = [
    "Option 1",
    "Option 2",
    "Option 3",
    "Option 4",
    "Option 5",
    "Option 6",
    "Option 7",
    "Option 8",
    "Option 9",
    "Option 10",
  ];

  /* searchFn is recommended to return an observable, but PromiseLike<T> is also accepted
   * For example, after requesting an API, simply return the array via promise resolve. Note that the array needs to be wrapped in the [{ id: index, option: option }] structure
   * When using a custom searchFn, do not use options */
  onSelectObject = (term) =>
    new Promise((resolve, reject) => {
      this.http.post("url/api", { keyword: term }).subscribe(
        (res: Array<any>) => {
          const result = res.map((option, index) => ({
            id: index,
            option: option,
          }));
          resolve(result);
        },
        (error) => {
          resolve([]);
        }
      );
    });
}
```

## d-select

### d-select Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|options|`array`|[]|Optional. Mutually exclusive with searchFn; one of the two must be provided. Dropdown option types are `string` and `object`|[Basic Usage](demo#basic-usage)|
|isSearch|`boolean`|false|Optional. Whether to support filtered search|[Using Objects](demo#object-filter)|
|scrollHight|`string`|'300px'|Optional. Height of the dropdown menu. Using px as the height unit is recommended||
|highlightItemClass|`string`|'active'|Optional. Class name for the dropdown highlight style||
|filterKey|`string`|--|Required when the provided options are of type object. Performs filtering on the corresponding field of each provided option|[Using Objects](demo#object-filter)|
|valueKey|`string`|--|Optional. When the provided options are of type object, this value is used to get the corresponding property of the option and assign it to the bound variable|[Using Objects](demo#object-filter)|
|multiple|`boolean`|false|Optional. Whether to support multiple selection|[Custom Search](demo#custom-search)|
|isSelectAll|`boolean`|false|Optional. Whether to display select-all|[Select All Options](demo#select-all)|
|readonly|`boolean`|true|Optional. Whether input is allowed|[Labelization](demo#labelization)|
|size|`string`|''|Optional. Size of the select box. Three options: `'lg'`, `''`, `'sm'`|[Basic Usage](demo#basic-usage)|
|disabled|`boolean`|false|Optional. Whether to disable the select box|[Disabled](demo#disabled)|
|placeholder|`string`|'Please Input keywords'|Optional. Placeholder of the input box|[Basic Usage](demo#basic-usage)|
|searchPlaceholder|`string`|''|Optional. Placeholder of the search input box|[Custom Search](demo#custom-search)|
|searchFn|`(term: string) => Observable<Array<{id: number，option: any}>>`|--|Optional. Search function, used when custom dropdown option filtering rules are needed|[Custom Search](demo#custom-search)|
|valueParser|`Function`|--|Optional. Determines how the selected text is displayed. By default, the filterKey field or its own value is displayed||
|formatter|`Function`|--|Optional. Determines how each dropdown item's text is displayed. By default, the filterKey field or its own value is displayed||
|direction|`'up'\|'down'\|'auto'`|''|Optional. Pop-up direction of the dropdown. Three options: `'up'`, `'down'`, `'auto'`|[Disabled](demo#disabled)|
|overview|`string`|'border'|Optional. Determines the select box style. Default is bordered `'border'`, or `'underlined'`|[Basic Usage](demo#basic-usage)|
|enableLazyLoad|`boolean`|false|Optional. Whether to support lazy data loading, used to dynamically request data when scrolling to the bottom|[Virtual Scrolling or Lazy Loading](demo#lazy-load-virtual-scroll)|
|extraConfig|`object`|N/A|Optional. Configuration items that can be entered. See the examples|[Custom Template](demo#select-template)|
|extraConfig.labelization|`object`|N/A|Optional. Configuration for labelized multiple selection results. See the examples|[Labelization](demo#labelization)|
|extraConfig.labelization.enable|`boolean`|false|Optional. Whether to enable labelization. Must be set to true when used|[Labelization](demo#labelization)|
|extraConfig.labelization.overflow|`string`|''|Optional. Preprocessing behavior when multiple labels overflow the container. The value `'normal' \|'scroll-y' \|'multiple-line' \|'string'` corresponds to hidden by default, vertical scrolling, automatically wrapping into multiple lines, and custom class respectively|[Labelization](demo#labelization)|
|extraConfig.labelization.containerMaxHeight|`string`|'1.8em'|Optional. Limits the maximum height of the container. In multi-line mode, the height is not limited by default; in single-line mode, the default is 1.8em||
|~~extraConfig.labelization.containnerMaxHeight~~|`string`|'1.8em'|Deprecated. Limits the maximum height of the container. In multi-line mode, the height is not limited by default; in single-line mode, the default is 1.8em. Please use `extraConfig.labelization.containerMaxHeight` instead||
|extraConfig.labelization.labelMaxWidth|`string`|'100%'|Optional. Limits the label width. The default value is 100% of the row width||
|extraConfig.labelization.maxTags|`number`|40|Optional. When multiple selection, select-all, labels, and virtual scrolling are enabled, the maximum number of selected labels that can be displayed at the same time. Excess labels are omitted|[Virtual Scrolling or Lazy Loading](demo#lazy-load-virtual-scroll)|
|extraConfig.enableFocusFirstFilteredOption|`boolean`|--|Optional. In the case of multiple selection, allows the user to press Enter to select the first filtered option after searching; if there is no result, the dropdown list is closed||
|extraConfig.selectedItemWithTemplate|`object`|N/A|Optional. In the case of single selection, when the options are displayed using a template, whether the selected content at the top is also displayed with the template|[Custom Template](demo#select-template)|
|extraConfig.selectedItemWithTemplate.enable|`boolean`|--|Optional. Whether to enable using a template for the selected item. Must be set to true when used|[Custom Template](demo#select-template)|
|optionDisabledKey|`string`|''|Optional. Disables a single option. When the provided options are of type `Object`, for example, if set to `'disabled'`, the option will be disabled when the object's disabled property is true; when set to `''`, no single option is disabled|[Disabled](demo#disabled)|
|optionImmutableKey|`string`|''|Optional. Makes a single option immutable. When the provided options are of type `Object`, for example, if set to `'immutable'`, the option will be prohibited from changing when the object's immutable property is true; when set to `''`, it has no effect|[Disabled](demo#disabled)|
|noResultItemTemplate|`TemplateRef`|--|Optional. Display result when there is no matching item||
|keepMultipleOrder|`string`|'user-select'|Optional. `'user-select' \|'origin'`. Configures whether to keep the original array order or the user selection order for multiple selection. Default is user order|[Set Selected Item Order to Source Array Order or Selection Order](demo#multi-keep-order)|
|customViewTemplate|`TemplateRef`|--|Optional. Supports customization of the content displayed in a custom area. You can use choose to select an item. choose requires two mandatory parameters: the first is the selected option, and the second is the index of the option in the list. The event parameter is optional; if not provided, handle event bubbling yourself. See the demo for details|[Custom Area](demo#custom-area)|
|customViewDirection|`'bottom' \|'right'\|'left'\|'top'`|'bottom'|Optional. Position of customViewTemplate relative to the dropdown list|[Custom Area Direction and Selection](demo#custom-area-direction)|
|appendToBody|`boolean`|false|Optional. When true, it will be appended to the body|[Append to Body](demo#append-to-body)|
|appendToBodyDirections|`Array<AppendToBodyDirection \|ConnectedPosition>`|['rightDown', 'leftDown', 'rightUp', 'leftUp']|Optional. For the direction array, the earlier position in the array takes priority. For AppendToBodyDirection and ConnectedPosition, please refer to dropdown|[Custom Area Direction and Selection](demo#custom-area-direction)|
|appendToBodyScrollStrategy|`AppendToBodyScrollStrategyType`|'reposition'|Optional. Popup handling strategy when scrolling. See [AppendToBodyScrollStrategyType description](#appendtobodyscrollstrategytype)||✔|
|autoFocus|`boolean`|false|Optional. Whether to auto-focus||
|toggleOnFocus|`boolean`|false|Optional. Whether to automatically expand the dropdown when focused||
|width|`number`|--|Optional. Used with appendToBody to set the dropdown width|[Custom Area Direction and Selection](demo#custom-area-direction)|
|virtualScroll|`boolean`|false|Optional. Whether to use virtual scrolling, for trial in large data scenarios|[Virtual Scrolling or Lazy Loading](demo#lazy-load-virtual-scroll)|
|allowClear|`boolean`|false|Optional. Configures whether clearing the selected value is allowed. Only applicable to single selection|[Allow Clearing Value](demo#allow-clear-value)|
|inputItemTemplate|`TemplateRef`|--|Optional. Custom template. If passed in, ContentChild will be ignored||
|~~~notAutoScroll~~~|`boolean`|false|`To be renamed`~~~Optional. When auto-focusing, automatically scroll to the select position~~~||
|templateItemSize|`number`|false|`To be improved` Optional. Height of a single template item. appendToBody must be true||
|loadingTemplateRef|`TemplateRef<any>`|--|Optional. Custom loading template|[Virtual Scrolling or Lazy Loading](demo#lazy-load-virtual-scroll)|
|showAnimation|`boolean`|true|Optional. Whether to enable animation||✔|
|color|`string`|--|Optional. Checkbox color||
|showGlowStyle|`boolean`|true|Optional. Whether to display the hover glow effect||
|showItemTitle|`boolean`|false|Optional. Whether to force displaying the option title. By default, the option title is not displayed when a custom template is used||
|beforeChange|`(index, option, action) => boolean \|Promise<boolean> \|Observable<boolean>`|--|Optional. Callback function before selecting an option. Returns a boolean; returning false prevents selection||
|searchInputDebounceTime|`number`|300|Optional. Debounce interval for dropdown search||

### d-select Events

|Event|Type|Description|
|---|---|---|---|
|valueChange|`EventEmitter<Array<any>\|any>`|Optional. Output function. Called after an option is selected, with the value of the current selected item as the parameter|
|toggleChange|`EventEmitter<boolean>`|Optional. Output function. Toggle event when the dropdown opens or closes|[Async Loading with Loading Indicator](demo#async-loading)|
|loadMore|`EventEmitter<{instance: SelectComponent, event: ScrollEvent}>`|Lazy loading trigger event, used with `enableLazyLoad`. Use `$event.instance.loadFinish()` to finish the current loading. event is the scroll event listened by lazy loading. See dLazyLoad|[Virtual Scrolling or Lazy Loading](demo#lazy-load-virtual-scroll)|

Note: After using appendToBody, you need to use `cdkScrollable` where there is a scrollbar

```bash
npm install @angular/cdk --save
```

```TypeScript
import { ScrollingModule } from '@angular/cdk/scrolling';

@NgModule({
  imports: [
    // ...
    ScrollingModule,
    // ...
  ]
})
```

```html
<div cdkScrollable>
  <!--Other content of the scrollable container-->
</div>
```

## Interfaces & Type Definitions

### AppendToBodyScrollStrategyType

```typescript
export type AppendToBodyScrollStrategyType = "close" | "noop" | "reposition";
```

Please refer to the [CDK component documentation](https://material.angular.io/cdk/overlay/api#ScrollStrategyOptions)
