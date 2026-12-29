# How to Use

Import in your module:

```ts
import { TabsModule } from "@avenueui/ng-devui/tabs";
```



```html
<d-tabs
  type="pills"
  [(activeTab)]="tabActiveId"
  (activeTabChange)="activeTabChange($event)"
>
  <d-tab
    *ngFor="let item of tabItems"
    [id]="item.id"
    [title]="item.title"
  ></d-tab>
</d-tabs>
<d-tabs [(activeTab)]="tabActiveId" type="options" customWidth="100px">
  <d-tab *ngFor="let item of tabItems" [id]="item.id">
    <ng-template dTabTitle> {{ item.title }} </ng-template>
  </d-tab>
</d-tabs>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  tabActiveId: string | number = "tab2";
  tabItems = [
    {
      id: "tab1",
      title: "Tab1",
    },
    {
      id: "tab2",
      title: "Tab2",
    },
    {
      id: "tab3",
      title: "Tab3",
    },
  ];

  activeTabChange(tab) {
    console.log(tab);
  }
}
```

## d-tabs

### d-tabs Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|type|`tabs\|pills\|options\|wrapped\|slider`|'tabs'|Optional. Type of the tab group|[Pills Type](demo#type-pills)|
|size|`xs\|sm\|md\|lg`|'md'|Optional. Size of the tab group|[Tab Size](demo#size)|
|showContent|`boolean`|true|Optional. Whether to display the content corresponding to the tab|[No Content Set](demo#no-set-content)|
|activeTab|`string`|--|Optional. Currently active tab. The value is the tab id|[Basic Usage](demo#basic-usage)|
|customWidth|`string`|--|Optional. Custom tab width||
|beforeChange|`function\|Promise\|Observable`|--|Callback before tab switching. Returns a boolean; returning false prevents the tab switch|[Intercept Tab Switch](demo#intercept-tab-switch)|
|reactivable|`boolean`|false|Optional. Whether clicking the currently active tab triggers the `activeTabChange` event. `true` allows triggering, `false` does not|[Intercept Tab Switch](demo#intercept-tab-switch)|
|closeable|`boolean`|false|Optional. Whether to display the delete icon|[Add / Delete](demo#add-delete)|
|closeableIds|`Array<string>`|[]|Optional. Specifies the ids of tabs that can be deleted. Defaults to an empty array, in which all tabs can be deleted|[Add / Delete](demo#add-delete)|
|addable|`boolean`|false|Optional. Whether to display the add-tab button|[Add / Delete](demo#add-delete)|
|addTabTpl|`TemplateRef<any>`|--|Optional. Used with addable to customize the add-tab button||
|scrollMode|`boolean \|'normal'\|'auto'`|false|Optional. Whether to enable scrolling display for large data. Enabled when normal or true; when auto, the scroll mode is automatically toggled by comparing the total tab width with the container width|[Large Data Display](demo#big-data)|
|scrollModeOperationTpl|`TemplateRef<any>`|--|Optional. Adds custom operations in large-data scroll mode|[Large Data Display](demo#big-data)|
|isHidden|`boolean`|false|Optional. Whether to use the hidden approach instead of destroying the DOM when the tab content is hidden|[Custom Template](demo#custom-template)|

### d-tabs Events

|Parameter|Type|Description|
|---|---|---|---|
|activeTabChange|`EventEmitter<number\|string>`|Optional. Callback for tab switching. Returns the id of the currently active tab|[Basic Usage](demo#basic-usage)|
|addOrDeleteTabChange|`EventEmitter<number\|string>`|Optional. Callback for adding and deleting tabs. Returns the operated tab id and operation (add \|delete)|[Add / Delete](demo#add-delete)|

### d-tab Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|id|`number\|string`|--|Optional. Unique value used to identify the tab|[Basic Usage](demo#basic-usage)|
|title|`string`|--|Optional. Title of the tab|[Basic Usage](demo#basic-usage)|
|disabled|`boolean`|false|Optional. Whether the tab is disabled|[No Content Set](demo#no-set-content)|
