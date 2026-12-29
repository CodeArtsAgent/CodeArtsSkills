# MenuPro Menu

The MenuPro component is commonly used for navigation.

## Basic Usage

```vue
<template>
  <d-menu-pro
    :menu-list="menus"
    shadow-type="shadowed"
    mode="accordion"
    :disabled-values="['Parent1', 'Parent2-2']"
    :expand-values="['Parent2', 'Parent3', 'Parent2-3']"
    active-value="Child2-3-1"
    @itemClick="onItemClick"
  ></d-menu-pro>
</template>

<script setup>
import { ref } from 'vue';

const menus = ref([
  { label: 'Parent1 (This is a long text)', value: 'Parent1', icon: 'homepage' },
  {
    label: 'Parent2',
    value: 'Parent2',
    children: [
      { label: 'Parent2-1', value: 'Parent2-1', children: [{ label: 'Child2-1-1', value: 'Child2-1-1' }] },
      { label: 'Parent2-2', value: 'Parent2-2', children: [{ label: 'Child2-2-1', value: 'Child2-2-1' }] },
      { label: 'Parent2-3', value: 'Parent2-3', children: [{ label: 'Child2-3-1', value: 'Child2-3-1' }] },
    ],
  },
  {
    label: 'Parent3',
    value: 'Parent3',
    children: [
      { label: 'Parent3-1', value: 'Parent3-1' },
      { label: 'Parent3-2', value: 'Parent3-2', children: [{ label: 'Parent3-2-1', value: 'Parent3-2-1' }] },
    ],
  },
]);

const onItemClick = e => {
  console.log('Clicked menu item:', e);
};
</script>
```

### MenuPro Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|menu-list|[IMenuItem[]](#imenuitem)|[]|Optional. The menu data to be rendered|
|direction|[MenuProDirection](#menuprodirection)|'vertical'|Optional. Vertical or horizontal|
|key-map|[IMenuProKeyMap](#imenuprokeymap)|--|Optional. Sets the field name mapping for menu data|
|shadow-type|`'' \|'shadowed'`|''|Optional. Whether to show a shadow. Only effective for vertical menus|
|indent|`number`|16|Optional. Indentation for each level. Only effective for vertical menus|
|mode|[MenuProMode](#menupromode)|'all-expand'|Optional. Expansion mode for sibling menus at the same level: only one can be open (accordion) or all can be open. Only effective for vertical menus|
|all-expand|`boolean`|false|Optional. Whether all menus are expanded by default. Only effective for vertical menus|
|expand-values|`Array<string, number>`|[]|Optional. The `value` of menu items expanded by default. Mutually exclusive with `all-expand`. Only effective for vertical menus|
|disabled-values|`Array<string, number>`|[]|Optional. The `value` of menu items to disable|
|active-value|`string \|number`|--|Optional. The `value` of the menu item selected by default|

### MenuPro Events

|Event|Type|Description|
|:---|:---|:---|
|itemClick|`Function(e: InnerMenuItem)`|Triggered when a menu item is clicked. Triggered for both parent and child menu clicks|

### MenuPro Slots

|Slot Name|Parameters|Description|
|:---|:---|:---|
|item|`scope: InnerMenuItem`|Used to customize the display content of a menu item|

### Type Definitions

#### IMenuItem

```ts
interface IMenuItem {
  label: string; // Content displayed for the menu item
  value: string | number; // Value of the menu item. Required and must be unique
  icon?: string; // Icon
  children?: IMenuItem[]; // Child menus
  [k: string]: any; // Other business data
}
```

#### MenuProDirection

```ts
enum MenuProDirection {
  Horizontal = 'horizontal',
  Vertical = 'vertical',
}
```

#### IMenuProKeyMap

```ts
interface IMenuProKeyMap {
  label?: string; // Content displayed for the menu item
  value?: string; // Value of the menu item
  children?: string; // Child menus
}
```

#### MenuProMode

```ts
enum MenuProMode {
  Accordion = 'accordion',
  AllExpand = 'allExpand',
}
```

#### InnerMenuItem

Processed menu data

```ts
interface InnerMenuItem extends IMenuItem {
  $label: string; // Content displayed for the menu item
  $value: string | number; // Value of the menu item
  $disabled: boolean; // Whether disabled
  $isLeaf: boolean; // Whether it is a leaf node
  $active: boolean; // Whether selected
  $expand: boolean; // Whether expanded
  $level: number; // Level
  $parent?: InnerMenuItem; // Parent menu
  $childList: InnerMenuItem[]; // Child menus
}
```
