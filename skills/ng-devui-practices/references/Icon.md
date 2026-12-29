# How to Use

Import it in your module:

```typescript
import { IconModule } from "@avenueui/ng-devui/icon";
```

```html
<d-icon [icon]="'icon-setting'"></d-icon>
<d-icon [icon]="'icon-setting'" [disabled]="true"></d-icon>
<d-icon [icon]="'icon-refresh'" [rotate]="'infinite'"></d-icon>
<d-icon [icon]="'icon-setting'" [operable]="true"></d-icon>
<d-icon [icon]="'icon-star'" [color]="'#f0f0f0'"></d-icon>
<d-icon icon="icon-helping" dIconLink>
  <a iconSuffix href="/components/zh-cn/icon/api"
    >How to Use the Icon</a
  >
</d-icon>

<h4>Text Icon - Text After the Icon</h4>
<d-icon [icon]="'icon-setting'" [operable]="true">
  <span iconSuffix>Settings</span>
</d-icon>

<h4>Text Icon - Icon Color Change, Commonly Used in Text Form Scenarios</h4>
<d-icon [icon]="'icon-edit'" dIconHover>
  <span iconPrefix>No description</span>
</d-icon>

<h4>Text Icon - Custom Icon</h4>
<d-icon [icon]="customTemplate" [operable]="true">
  <span iconSuffix>Add</span>
</d-icon>

<ng-template #customTemplate>
  <svg><path d="xxx"></path></svg>
</ng-template>
```

## d-icon

### d-icon Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|icon|`string\|TemplateRef<any>`|--|Required, for example 'icon-add'|
|operable|`boolean`|false|Optional, whether the icon is operable|
|disabled|`boolean`|false|Optional, whether the icon is disabled|
|rotate|`number\|'infinite'`|--|Optional, the rotation angle of the icon; when set to 'infinite' the icon keeps rotating continuously|
|color|`string`|--|Optional, the color setting of the icon|

## Best Practice

- Used in tables, lists, or rows of multiple buttons where the action button has no text description; usually a Popover hint is used
- Icons should be vertically centered with the adjacent element
- For more icons, use the DropDown component to implement the drop-down menu interaction
- When used as an action button, usually set operable to true

### Common Icons

|Purpose|Value|
|---|---|
|Add|add|
|More|more-2|
|Delete|codehub-delete-op|
|Settings|setting|
|Help|helping|
|View|view-2|
|Download|download-2|
|Left|chevron-left-2|
|Right|chevron-right-2|
|Folder|ipd-file|
|Edit|codehub-op-edit|
|Home|homepage|
