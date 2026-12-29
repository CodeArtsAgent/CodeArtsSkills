# How to Use

Import it in the module:

```typescript
import { AccordionModule } from "@avenueui/ng-devui/accordion";
```

```html
<d-accordion
  [data]="menu"
  [restrictOneOpen]="restrictOneOpen"
  (itemClick)="itemClick($event)"
  (menuToggle)="menuToggle($event)"
  (activeItemChange)="log($event)"
  [accordionType]="accordionTypeEmbed ? 'embed' : 'normal'"
></d-accordion>
<div>
  <d-toggle [(ngModel)]="restrictOneOpen"></d-toggle> Only one level-1 menu can
  be expanded.<!--Only one level-1 menu can be expanded-->
</div>
<div>
  <d-toggle [(ngModel)]="accordionTypeEmbed"></d-toggle> Embedded menu (no
  shadow)<!--Embedded menu form (no shadow)-->
</div>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-accordion-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  restrictOneOpen = false;
  accordionTypeEmbed = false;
  menu = [
    {
      title: "Content 1",
      children: [
        { title: "Child Content 1" },
        { title: "Child Content 2" },
        { title: "Child Content " },
      ],
    },
    {
      title: "Content 2（This is a long sentence for option display.）",
      children: [
        {
          title:
            "Child Content 1 (This is a long sentence for option display.)",
        },
        { title: "Child Content 2" },
        { title: "Child Content 3" },
      ],
    },
    {
      title: "Content 3 (Default Open)",
      open: true,
      children: [
        { title: "Child Content 1 (Disabled)", disabled: true },
        { title: "Child Content 2 (Default Active)", active: true },
        { title: "Child Content 3" },
      ],
    },
    {
      title: "Content 4 (No Child)",
      children: [],
    },
    {
      title: "Content 5 (Disabled)",
      disabled: true,
      children: [],
    },
    {
      title: "Content 6 (Dynamic Content)",
      needLoadChildren: true,
      loading: false,
      children: [],
    },
  ];

  itemClick(event) {
    console.log("item click" + JSON.stringify(event));
  }
  menuToggle(event) {
    console.log("menu toggle" + JSON.stringify(event));

    if (event.open && event.item.needLoadChildren) {
      event.item.loading = true;
      setTimeout(() => {
        event.item.children = [
          { title: "Child Content 1" },
          { title: "Child Content 2" },
        ];
        event.item.needLoadChildren = false;
        event.item.loading = false;
      }, 1000);
    }
  }
  log(...v) {
    console.log(...v);
  }
}
```

## Accordion

### d-accordion Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|data|`Array<any> \|AccordionMenuType`|--|Required. The data source; you can define a custom array or use the preset `AccordionMenuType`|[Basic Usage](demo#basic-usage)|
|titleKey|`string`|'title'|Optional. The property name of the title. item[titleKey] is of type `string` and is the content displayed as the title|[Change Values](demo#change-values)|
|loadingKey|`string`|'loading'|Optional. The property name used to determine whether the sub-menu is loading. item[loadingKey] is of type `boolean`|[Change Values](demo#change-values)|
|childrenKey|`string`|'children'|Optional. The property name of the child menu. item[childrenKey] is of type `Array<any>`|[Change Values](demo#change-values)|
|disabledKey|`string`|'disabled'|Optional. The property name for whether the item is disabled. item[disabledKey] is of type `boolean`|[Change Values](demo#change-values)|
|activeKey|`string`|'active'|Optional. The property name for whether the sub-menu is active. item[activeKey] is of type `boolean`|[Change Values](demo#change-values)|
|openKey|`string`|'open'|Optional. The property name for whether the menu is expanded. item[openKey] is of type `boolean`|[Change Values](demo#change-values)|
|restrictOneOpen|`boolean`|false|Optional. Limits the level-1 menu so that only one can be open at a time. Not restricted by default|[Basic Usage](demo#basic-usage)|
|menuItemTemplate|`TemplateRef<any>`|Built-in|Optional. The template for an expandable menu content row. See below for available variables|[Using Templates](demo#using-templates)|
|itemTemplate|`TemplateRef<any>`|Built-in|Optional. The template for a clickable menu content row. See below for available variables|[Using Templates](demo#using-templates)|
|noContentTemplate|`TemplateRef<any>`|Built-in|Optional. The custom template used when there is no content. See below for available variables|[Using Templates](demo#using-templates)|
|loadingTemplate|`TemplateRef<any>`|Built-in|Optional. The custom template used while loading. See below for available variables|[Using Templates](demo#using-templates)|
|innerListTemplate|`TemplateRef<any>`|Built-in|Optional. Fully custom content for the child list, used as a collapsible panel. See below for available variables|[Using Templates](demo#using-templates)|
|linkType|`'routerLink'\|'hrefLink'\|'dependOnLinkTypeKey'\|''`|''|Optional. `'routerLink'` is for routing scenarios; `'hrefLink'` is for external link scenarios; `'dependOnLinkTypeKey'` is for dynamic routing or external link scenarios; `''` is the default non-link type (you cannot right-click to open a new tab)|[Built-in Routing and Link Types](demo#use-built-in-routing-and-link-types)|
|linkTypeKey|`string`|'linkType'|Optional. The key of the link content type. When linkType is `'dependOnLinkTypeKey'`, it specifies the property name of the link type of the object. item[linkTypeKey] is of type `'routerLink'\|'hrefLink'\|string`, where `'routerLink'` is a routing link, `'hrefLink'` is an external link, and any other value is the default non-link type|
|linkKey|`string`|'link'|Optional. The key of the link content. When linkType is a link type (not `''`), it is the property name whose value is the link, i.e. item[linkKey] is the route address or hyperlink address|
|linkTargetKey|`string`|'target'|Optional. The key of the link target window, used for link types. item[linkTargetKey] is the target window of a single link|
|linkDefaultTarget|`string`|'\_self'|Optional. The default value of target when target is not set, i.e. `'_self'`, used for link types. Its value is the same as the target attribute of an a link|[Built-in Routing and Link Types](demo#use-built-in-routing-and-link-types)|
|autoOpenActiveMenu|`boolean`|false|Optional. Whether to automatically expand the menu containing active child items|[Compound Levels and Auto Expand](demo#compound-level-and-auto-expand)|
|accordionType|`'normal'\|'embed'`|'normal'|Optional. Whether the menu style is normal (with shadow) or embedded (without shadow)|[Basic Usage](demo#basic-usage)|
|showAnimation|`boolean`|true|Optional. Whether to display animation|[Built-in Routing and Link Types](demo#use-built-in-routing-and-link-types)|✔|
|showNoContent|`boolean`|true|Optional. Whether to display the no-data state when there is no content|||

### d-accordion Events

|Event|Type|Description|
|---|---|---|---|
|menuToggle|`EventEmitter<`[`AccordionMenuToggleEvent`](#accordionmenutoggleevent)`>`|Optional. The event fired when an expandable menu is expanded. In the returned object, item is the data of the clicked object, open being true means it is about to expand and false means it is about to close, parent is the parent object data, and event is the native event of the click|[Basic Usage](demo#basic-usage)|
|itemClick|`EventEmitter<`[`AccordionItemClickEvent`](#accordionitemclickevent)`>`|Optional. The event fired when a clickable menu is clicked. In the returned object, item is the data of the clicked object, preActive is the previously expanded object, parent is the parent object data, and event is the native event of the click|[Basic Usage](demo#basic-usage)|
|activeItemChange|`EventEmitter<any>`|Optional. Emits the data of the newly activated child item when the child item switches|[Basic Usage](demo#basic-usage)|

### AccordionMenuType Definition

```typescript
/* Basic data types */
type AccordionMenuItemLinkType = "routerLink" | "hrefLink" | string;
export interface AccordionBase {
  title: string;
  disabled?: boolean;
  [prop: string]: any;
}
interface IAccordionActiveable {
  active?: boolean;
}
interface IAccordionFoldable<T> {
  open?: boolean;
  loading?: boolean;
  children?: Array<T>;
}

interface IAccordionLinkable {
  link?: string;
  target?: boolean;
  linkType?: AccordionMenuItemLinkType;
}
export interface AccordionBaseItem
  extends AccordionBase,
    IAccordionActiveable {}
export interface AccordionBaseMenu<T>
  extends AccordionBase,
    IAccordionFoldable<T> {}

export interface AccordionLinkableItem
  extends AccordionBase,
    IAccordionActiveable,
    IAccordionLinkable {}
export interface AccordionMenuItem
  extends AccordionBase,
    IAccordionActiveable,
    IAccordionFoldable<AccordionMenuItem>,
    IAccordionLinkable {}

export type AccordionMenuType = Array<AccordionMenuItem>;

/* Common public configuration data types */
interface AccordionMenuKeyGroup {
  titleKey?: string;
  activeKey?: string;
  disabledKey?: string;
  openKey?: string;
  loadingKey?: string;
  childrenKey?: string;
  linkKey?: string;
  linkTargetKey?: string;
  linkTypeKey?: string;
}

type AccordionTemplateRefArray =
  | "itemTemplate"
  | "menuItemTemplate"
  | "noContentTemplate"
  | "loadingTemplate"
  | "innerListTemplate";
type AccordionTemplateRefGroup = {
  [p in AccordionTemplateRefArray]: TemplateRef<any>;
};
interface AccordionConfigOptions {
  restrictOneOpen?: boolean;
  autoOpenActiveMenu?: boolean;
  showNoContent?: boolean;
  linkDefaultTarget?: string;
  i18nText: any;
  linkType: "routerLink" | "hrefLink" | "dependOnLinkTypeKey" | "";
}
export interface AccordionOptions
  extends AccordionConfigOptions,
    AccordionMenuKeyGroup,
    AccordionTemplateRefGroup {}
```

## AccordionMenuToggleEvent

```typescript
export type AccordionMenuToggleEvent = {
  item: any;
  open: boolean;
  parent: any;
  event: MouseEvent;
};
```

## AccordionItemClickEvent

```typescript
export type AccordionItemClickEvent = {
  item: any;
  prevActiveItem?: any;
  parent: any;
  event: MouseEvent;
};
```

### Variables Available in Templates

#### How to Use Variables

```html
<ng-template let-myitem="item">{{myitem}}</ng-template>
```

#### Variables Available in menuItemTemplate

|Variable|Type|Description of Meaning|
|---|---|---|
|item|`any`|Data of the expandable type menu|
|deepth|`number`|Indicates the nesting level of the structure|
|parent|`any`|Data of the parent menu it belongs to|

#### Variables Available in itemTemplate

|Variable|Type|Description of Meaning|
|---|---|---|
|item|`any`|Data of the clickable type menu|
|deepth|`number`|Indicates the nesting level of the structure|
|parent|`any`|Data of the parent menu it belongs to|

#### Variables Available in noContentTemplate

|Variable|Type|Description of Meaning|
|---|---|---|
|item|`any`|A single data item of the parent menu|
|deepth|`number`|Indicates the nesting level of the structure|

#### Variables Available in loadingTemplate

|Variable|Type|Description of Meaning|
|---|---|---|
|item|`any`|A single data item of the parent menu|
|deepth|`number`|Indicates the nesting level of the structure|

#### Variables Available in innerListTemplate

|Variable|Type|Description of Meaning|
|---|---|---|
|item|`any`|A single data item of the parent menu|
|deepth|`number`|Indicates the nesting level of the structure|
|menuToggleFn|`Function`|The parameter should be item, indicating that the menu is expanded; the optional parameter event is the original event|
|itemClickFn|`Function`|The parameter should be the item of the clickable menu, indicating that the menu is clicked; the optional parameter event is the original event|
