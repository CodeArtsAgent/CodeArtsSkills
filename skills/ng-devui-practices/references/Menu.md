# How to Use

Import it in your module:

```ts
import { MenuListModule } from '@avenueui/ng-devui-plus/menu-list';
```

```html
<dp-menu-list width="292px" [title]="'Filter Menu'" [menuList]="menuList"> </dp-menu-list>
```

```typescript
import { DpMenuList } from '@avenueui/ng-devui-plus/menu-list';
import { Component } from '@angular/core';

@Component({
  selector: 'dp-simple-demo',
  templateUrl: './simple.component.html',
  styleUrls: ['./simple.component.scss']
})
export class SimpleComponent {
  menuList: DpMenuList = [
    {
      title: 'View',
      collapsible: true,
      collapse: false,
      children: [
        {
          title: 'All',
          value: 1,
          icon: 'icon-devcloud-service',
          operation: 'more',
          id: 333
        },
        {
          title: 'Recently Run',
          value: 2,
          icon: 'icon-trigger',
          operation: 'more'
        },
        {
          title: 'Recently Visited',
          value: 3,
          icon: 'icon icon-codehub-retroactive',
          operation: 'more'
        },
        {
          title: 'My Followed',
          value: 4,
          icon: 'icon icon-codehub-reviewer',
          operation: 'more'
        },
        {
          title: 'Created by Me',
          value: 5,
          icon: 'icon icon-member',
          operation: 'more'
        }
      ]
    },
    {
      title: 'Groups',
      collapsible: true,
      canFilter: true,
      filterContent: '1',
      isKeyupSearch: true,
      children: [
        {
          title: 'Custom Group_1',
          value: 6,
          icon: 'icon-folder',
          operation: 'add',
        },
        {
          title: 'Custom Group_2',
          value: 7,
          icon: 'icon-folder',
          operation: 'add'
        },
        {
          title: 'Custom Group_3',
          value: 8,
          icon: 'icon-folder',
          operation: 'add'
        }
      ]
    }
  ];
}
```



## dp-menu-list

### dp-menu-list Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|menuList|`DpMenuList`|--|Required, menu data passed in|
|title|`string`|--|Required, menu title passed in|
|activeMode|`single` \|`multiple`|single|Required, the active selection type passed in: multiple or single selection|
|height|`string`|--|Required, component height|
|width|`string`|270px|Required, component width|
|indent|`number`|16|Optional, indent distance of child items, in px|
|clickDeactive|`boolean`|false|Optional, in single-select mode, whether clicking an active item again deactivates it|
|titleKey|`string`|-|Optional, the property of the title in the sidebar object; defaults to title if not passed|
|activeKey|`string`|-|Optional, the property indicating whether an item in the sidebar object is active; defaults to active if not passed|
|filterFn|`(key: string, menu: DpMenu) => Array<DpMenuItem>`|-|Custom filter content function|
|showAnimation|`boolean`|true|Optional, whether to enable animation; with large data sets animation affects performance, so disabling it is recommended|
|collapsed|`boolean`|false|Optional, whether the menu is collapsed to show only first-level menu icons|

### dp-menu-list Events

|Parameter|Type|Default|Description|
|---|---|---|---||------------------|
|menuSelectedChange|`EventEmitter<{menuItem: DpMenuItem;menu: DpMenuList;activeList: DpMenuItem[]}>`|--|Callback event when a menu is selected|
|menuCollapseToggle|`EventEmitter<DpMenu>`|--|Callback event when a menu is collapsed/expanded|
|afterSearch|`EventEmitter<DpMenu>`|--|Search event|

### Custom Templates

|Parameter|Type|Default|Description|
|---|---|---|---|
|headerTemplate|`TemplateRef<any>`|--|Optional, custom template for the content in the top-right area of the main title|
|titleOpAreaTemplate|`TemplateRef<any>`|--|Optional, custom area template to the right of the secondary title|
|contentOpAreaTemplate|`TemplateRef<any>`|--|Optional, custom area template to the right of the child content|
|iconTemplate|`TemplateRef<any>`|--|Optional, icon template|
|contentTemplate|`TemplateRef<any>`|--|Optional, content template, excluding the icon and operation area|
|titleTemplate|`TemplateRef<any>`|--|Optional, title template, including the icon and title area|
|footerTemplate|`TemplateRef<any>`|--|Optional, custom template below the entire expanded area|

## Interfaces & Type Definitions

### DpMenuItem

```typescript
export interface DpMenuItem {
  title: string;
  // The icon before the content; pass the icon class from devui-assets
  icon?: string;
  value: any;
  // Whether it is selected
  active?: boolean;
  // Whether the content operation area is always shown; when false it is shown only on hover
  alwaysShowOpArea?: boolean;
  // Pass in the id used to mark the menu-item
  id?: string | number;
  // Custom marker content can be passed in
  [prop: string]: any;
}
```

### DpMenu

```typescript
export interface DpMenu {
  // Secondary title
  title: string;
  // Whether collapsing/expanding is allowed
  collapsible?: boolean;
  icon?: string;
  collapse?: boolean;
  // This parameter cannot be empty in DpMenu and cannot exist in DpMenuItem
  children: Array<DpMenuItem>;
  // Sub-menu filtering allowed
  canFilter?: boolean;
  // Whether to show loading in the sub-menu area
  isLoading?: boolean;
  // Whether the title can be selected
  canSelected?: boolean;
  // Whether search is triggered on keyup
  isKeyupSearch?: boolean;
  // Search box placeholder
  searchPlaceholder?: string;
  active?: boolean;
  [porp: string]: any;
}
```

### DpMenuList

```typescript
export type DpMenuList = Array<DpMenu>;
```
