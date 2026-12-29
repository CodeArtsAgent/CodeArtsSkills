# How to Use

Import it in the module:

```ts
import { CascaderModule } from "@avenueui/ng-devui/cascader";
```

```html
<d-cascader
  [options]="options"
  [placeholder]="'please select'"
  [(ngModel)]="value2"
  [trigger]="'click'"
  (ngModelChange)="onChanges($event)"
  [showPath]="true"
  [allowClear]="true"
  [dropdownWidth]="130"
></d-cascader>
<d-cascader
  [options]="options"
  [placeholder]="'please select'"
  [(ngModel)]="value1"
  [trigger]="'click'"
  [width]="300"
  [dropdownWidth]="200"
  [multiple]="true"
  [allowClear]="true"
  [showPath]="true"
  (toggleEvent)="onToggleChange($event)"
>
</d-cascader>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  options = [
    {
      label: "option1",
      value: 1,
      children: [
        {
          label: "option1-1",
          value: 4,
          children: [
            {
              label: "option1-1-1",
              value: 8,
              children: [],
            },
            {
              label: "option1-1-2",
              value: 9,
              children: [
                {
                  label: "option1-1-2-1",
                  value: 81,
                  isLeaf: true,
                },
              ],
            },
          ],
        },
        {
          label: "option1-2",
          value: 41,
          isLeaf: true,
        },
        {
          label: "option1-3",
          value: 42,
          isLeaf: true,
        },
        {
          label: "option1-4",
          value: 43,
          isLeaf: true,
        },
      ],
    },
    {
      label: "option2",
      value: 2,
      children: [
        {
          label: "option2-1",
          value: 5,
          children: [
            {
              label: "option2-1-1",
              value: 51,
              isLeaf: true,
            },
            {
              label: "option2-1-2",
              value: 61,
              isLeaf: true,
              disabled: true,
            },
          ],
        },
        {
          label: "option2-2",
          value: 6,
          children: [
            {
              label: "option2-2-1",
              value: 512,
              isLeaf: true,
            },
            {
              label: "option2-2-2",
              value: 611,
              isLeaf: true,
            },
          ],
        },
        {
          label: "option2-3",
          value: 712,
          isLeaf: true,
        },
      ],
    },
    {
      label: "option3",
      value: 3,
      children: [],
      isLeaf: true,
      disabled: true,
    },
  ];

  value1: Array<string | number>[] = [
    [1, 4, 8],
    [1, 4, 9, 81],
    [1, 41],
  ];
  value2: Array<string | number> = [2, 6, 512];

  onChanges(value: any) {
    console.log(value);
  }

  onToggleChange(isOpen: boolean) {
    if (!isOpen) {
      console.log(this.value1);
    }
  }
}
```

## d-cascader

### d-cascader Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|trigger|`'hover'\|'click'`|'hover'|Optional. Specifies how to expand sub-menus|[Basic Usage](demo#basic-usage)|
|options|[`CascaderItem`](#cascaderitem)`[]`|[]|Required. The menu information of the cascader|[Basic Usage](demo#basic-usage)|
|placeholder|`string`|''|Optional. The information displayed in the input box when nothing is selected|[Basic Usage](demo#basic-usage)|
|width|`number`|200|Optional. In px. Used to control the width of the component input box and the dropdown|[Basic Usage](demo#basic-usage)|
|dropdownWidth|`number`|width|Optional. In px. Controls the width of the dropdown list; defaults to the same as the component input box width|[Basic Usage](demo#basic-usage)|
|disabled|`boolean`|false|Optional. Whether the cascader is disabled|[Basic Usage](demo#basic-usage)|
|showPath|`boolean`|false|Optional. Whether the selected item of the cascader displays its path; only effective in single-select mode|[Basic Usage](demo#basic-usage)|
|allowClear|`boolean`|false|Optional. Whether clearing is allowed|[Basic Usage](demo#basic-usage)|
|multiple|`boolean`|false|Optional. Whether the cascader enables multi-select mode; once enabled, it uses checkbox selection|[Multiple Select Mode](demo#multiple-cascader)|
|canSelectParent|`boolean`|false|Optional. Whether the cascader allows selecting parent nodes|[Parent Selectable](demo#parent-cascader)|
|checkboxRelation|`{upward: boolean, downward: boolean}`|`{upward: true, downward: true}`|Optional. Advanced state configuration for the cascader in multi-select mode; upward updates the state to the parent, and downward updates the state to the children|[Parent Selectable](demo#parent-cascader)|
|allowSearch|`boolean`|false|Optional. Whether the cascader enables search mode|[Search Mode](demo#search-cascader)|
|dropDownItemTemplate|`TemplateRef<any>`|-|Optional. Pass in a fixed template for rendering dropItem; the option and label parameters are available|[Template Type](demo#template-cascader)|
|dropdownHeaderTemplate|`TemplateRef<any>`|-|Optional. Pass in a rendering template for the dropdown header; the index parameter is available|[Template Type](demo#cascader-header-template)|
|loadChildrenFn|`(value: CascaderItem) => Promise<CascaderItem[]> \|Observable<CascaderItem[]>`|null|Optional. Pass in a function for lazily loading child nodes|[Click to Load](demo#lazyload-cascader)|
|dropdownPanelClass|`string`|-|The class of the dropdown panel, used for the user to select a certain panel|[Basic Usage](demo#basic-usage)|
|showAnimation|`boolean`|true|Optional. Whether to enable animation||✔|
|appendToBody|`boolean`|true|Optional. Attaches the dropdown to body||
|appendToBodyScrollStrategy|`AppendToBodyScrollStrategyType`|`reposition`|Optional. The policy for handling the popup during scrolling. See [AppendToBodyScrollStrategyType Description](#appendtobodyscrollstrategytype)||✔|
|hostTemplate|`templateRef<any>`|-|Custom host for the dropdown, exposing the parameter value, which is the currently selected value|[Basic Usage](demo#basic-usage)|
|showGlowStyle|`boolean`|true|Optional. Whether to display the floating glow effect|
|tagMaxWidth|`string`|'200px'|Optional. In multi-select mode with path display enabled, the maximum width of each option tag|

### d-cascader Events

|Parameter|Type|Description|
|---|---|---|---|
|toggleEvent|`EventEmitter<boolean>`|Optional. The dropdown toggle event; returns a boolean indicating whether it is open|[Multiple Select Mode](demo#multiple-cascader)|

### ngModel

In single-select mode, ngModel is bound to the path value array of the selected item, 'Array<string | number>', for example [1,2].

In multi-select mode, ngModel is bound to an array of the path arrays of all selected items, 'Array<string | number>[]', for example [[1,2], [1,3], [1,4,5]].

ngModelChange can be used to listen for changes.

## Interface & Type Definitions

### CascaderItem

```typescript
interface CascaderItem {
  label: string;
  value: number | string;
  isLeaf?: boolean;
  children?: CascaderItem[];
  disabled?: boolean;
  icon?: string;
  // Users can pass in custom properties and use them in dropDownItemTemplate
  [prop: string]: any;
}
```

### AppendToBodyScrollStrategyType

```typescript
export type AppendToBodyScrollStrategyType = "close" | "noop" | "reposition";
```

Please refer to [CDK Component Description](https://material.angular.io/cdk/overlay/api#ScrollStrategyOptions)
