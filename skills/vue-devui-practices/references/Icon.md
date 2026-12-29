# Icon Icon

## Basic Usage

Use the `name` property to specify the icon to display. Both DevUI icon library icons and URL-based icons are supported.

```vue
<template>
  <div>
    <d-icon name="like"></d-icon>
    <d-icon name="https://devui.design/components/assets/logo.svg" size="16px"></d-icon>
  </div>
</template>
```

### Icon Group

```vue
<template>
  <h5>Operable Icons</h5>
  <d-icon-group>
    <d-icon name="add" operable  size="16px"></d-icon>
    <d-icon name="delete" operable disabled size="16px"></d-icon>
  </d-icon-group>
</template>
```

### Icon Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|name|`string`|--|Required, icon name|
|size|`string`|'16px'|Optional, icon size|
|color|`string`|'#252b3a'|Optional, icon color|
|class-prefix|`string`|'icon'|Optional, custom font icon prefix|
|component|`VueComponent`|null|Optional, custom svg icon|
|operable|`boolean`|false|Optional, whether the icon is operable|
|disabled|`boolean`|false|Optional, whether the icon is disabled|
|rotate|`number \|'infinite'`|--|Optional, `infinite` means the icon rotates automatically, and a numeric value specifies the icon rotation angle|
|show-animation|`boolean`|true|Optional, whether operable icons show interaction animations|

### Icon Slots

|Slot|Description|
|:---|:---|
|prefix|Content before the icon|
|suffix|Content after the icon|

## Best Practice

- Used in tables, lists, and rows of multiple buttons where action buttons have no text description, usually prompting via Tooltip
- Icons should be vertically centered with the adjacent elements
- For more icons, use the DropDown component to implement the dropdown menu interaction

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
