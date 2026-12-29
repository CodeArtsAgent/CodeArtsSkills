# How to Use

Import in your module:

```typescript
import { NewToolbarModule } from "@avenueui/ng-devui-plus/new-toolbar";
```

```html
<dp-new-toolbar>
  <dp-filter-zone>
    <div
      class="btn-group"
      dDropDown
      appendToBody
      (toggleEvent)="onToggle($event)"
    >
      <d-icon
        dDropDownToggle
        [icon]="'icon-chevron-down-2'"
        [operable]="true"
        [rotate]="rotateDegrees"
      >
        <span iconPrefix>All Changes</span>
      </d-icon>
      <ul dDropDownMenu class="devui-dropdown-menu devui-scrollbar">
        <li role="menuitem">
          <a class="devui-dropdown-item">New</a>
        </li>
        <li role="menuitem">
          <a class="devui-dropdown-item">Delete</a>
        </li>
      </ul>
    </div>
    <d-category-search [category]="category"></d-category-search>
  </dp-filter-zone>

  <dp-minor-operation-zone>
    <d-icon [icon]="'icon icon-codehub-refresh'" [operable]="true">
      <span iconSuffix>Refresh</span>
    </d-icon>
    <d-icon [icon]="'icon-form-settings'" [operable]="true">
      <span iconSuffix>Settings</span>
    </d-icon>
  </dp-minor-operation-zone>
</dp-new-toolbar>
```

```typescript
import { Component, OnInit } from "@angular/core";

@Component({
  selector: "dp-new-toolbar-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  rotateDegrees = 0;
  category = [
    {
      label: "status",
      field: "status",
      type: "radio",
      group: "Basic",
      filterKey: "status",
      options: [
        {
          status: "new",
        },
        {
          status: "developing",
        },
        {
          status: "completed",
        },
        {
          status: "under acceptance",
        },
        {
          status: "closed-loop",
        },
      ],
    },
    {
      label: "creator",
      field: "creator",
      type: "radio",
      group: "Personnel-related",
      filterKey: "name",
      options: [
        {
          name: "Jack",
        },
        {
          name: "Tom",
        },
        {
          name: "Jerry",
        },
      ],
    },
    {
      label: "create time",
      field: "createTime",
      type: "dateRange",
      group: "Time-related",
      showTime: true,
    },
  ];

  onToggle(event) {
    this.rotateDegrees = event ? 180 : 0;
  }
}
```

## dp-new-toolbar

### dp-nav-zone

Category tab area. Using the Tab component is recommended

|Parameter|Type|Default|Description|
|---|---|---|---|
|showSplitLine|`boolean`|true|Optional. Whether to display the split line|

### dp-main-operation-zone

Main operation area. Using a primary-type Button component is recommended, and only one should be placed

### dp-filter-zone

Filter and search area. When there are few filters, it is recommended to place only the CategorySearch component. When filtering is more complex, the DropDown component can be used together with the CategorySearch component

(If the search does not use CategorySearch, to fill the space and support responsiveness, add the style `flex: 1; width: 0;` to the search implemented in the business code)

(If the search component is used, the bordered mode `[noBorder]="false"` is recommended, with a width not exceeding 400px)

### dp-minor-operation-zone

Secondary operation area. Using the Icon component to place secondary buttons is recommended

### dp-extend-zone

Extended area. Using the Icon component (use an icon group for multiple buttons) to place view, display, and other extended operations is recommended
