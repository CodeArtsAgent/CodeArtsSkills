# How to Use

Import it in the module:

```ts
import { BreadcrumbModule } from "@avenueui/ng-devui/breadcrumb";
```

```html
<d-breadcrumb>
  <d-breadcrumb-item>
    <a routerLink="/components/zh-cn/get-start">DevUI</a>
  </d-breadcrumb-item>
  <d-breadcrumb-item>
    <span>Breadcrumb</span>
  </d-breadcrumb-item>
</d-breadcrumb>
<d-breadcrumb [source]="source"></d-breadcrumb>
```

```typescript
import { Component } from "@angular/core";
@Component({
  selector: "d-breadcrumb-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  source: SourceConfig[] = [
    { title: "DevUI", showMenu: false, link: "/components/zh-cn/get-start" },
    {
      title: "Breadcrumb",
      showMenu: true,
      link: "components/zh-cn/breadcrumb/demo",
      noNavigation: true,
      menuList: [
        {
          name: "Anchor",
          link: "/components/zh-cn/anchor/demo",
          target: "_blank",
        },
        {
          name: "Button",
          link: "/components/zh-cn/button/demo#button-primary",
          linkType: "routerLink",
        },
      ],
    },
  ];
}
```

## d-breadcrumb-item

### d-breadcrumb-item Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|showMenu|`boolean`|false|Optional. Whether to display the dropdown arrow and dropdown list content|[Dropdown Breadcrumbs](demo#drop-down-breadcrumbs)|
|menuList|[`Array<MenuConfig>`](#menuconfig)|--|Optional. Passed in when showMenu is true; the content displayed in the dropdown list|[Dropdown Breadcrumbs](demo#drop-down-breadcrumbs)|
|isSearch|`boolean`|false|Optional. Passed in when showMenu is true; whether the dropdown list needs search functionality|[Dropdown Breadcrumbs](demo#drop-down-breadcrumbs)|
|customMenuTemplate|`TemplateRef<any>`|--|Optional. Passed in when showMenu is true; custom dropdown list|[Breadcrumbs with Custom Dropdown List and Separator](demo#self-defined-breadcrumbs)|

## d-breadcrumb-item Events

|Event|Type|Description|
|---|---|---|---|
|toggleEvent|`EventEmitter<boolean>`|The event when the dropdown menu is expanded or collapsed; the return value is whether the current menu is open|[Dropdown Breadcrumbs](demo#drop-down-breadcrumbs)|

## d-breadcrumb

### d-breadcrumb Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|separatorIcon|`TemplateRef<any>`|' / '|Optional. Custom separator style|[Breadcrumbs with Custom Dropdown List and Separator](demo#self-defined-breadcrumbs)|
|source|[`Array<SourceConfig>`](#sourceconfig)|[]|Optional. The breadcrumb is displayed according to the configured source using the default rendering method|[Pass in Source](demo#source-config-breadcrumbs)|

## Interface & Type Definitions

### MenuConfig

```ts
export interface MenuConfig {
  name: string;
  link: string;
  linkType?: "hrefLink" | "routerLink";
  target?: string;
}
```

`name`: The displayed name

`link`: The navigation path, which can be absolute or relative. Note that it must be consistent with the route configuration

`linkType`: The link type, defaulting to the 'hrefLink' method. Options are 'hrefLink' or 'routerLink'

`target`: Specifies where to open the linked document

### SourceConfig

```ts
export interface SourceConfig {
  title: string;
  link?: string;
  showMenu?: boolean;
  isSearch?: boolean;
  target?: string;
  menuList?: Array<MenuConfig>;
  customMenuTemplate?: TemplateRef<any>;
  noNavigation?: boolean;
  linkType?: "hrefLink" | "routerLink";
}
```

`title`: The displayed name

`link`: The navigation path

`showMenu`: Whether to display the dropdown list

`isSearch`: Whether the dropdown list is searchable

`menuList`: The data of the dropdown list; for configuration, refer to MenuConfig above

`customMenuTemplate`: Custom dropdown list

`noNavigation`: Whether the link is not navigable, generally used for the configuration where the current location is not navigable

`linkType`: The link type, defaulting to the 'hrefLink' method. Options are 'hrefLink' or 'routerLink'

`target`: Specifies where to open the linked document

Note: Use `Object.assign` to trigger change detection when the source data changes.
