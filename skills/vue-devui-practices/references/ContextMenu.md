# ContextMenu

A context menu that is triggered by clicking anywhere or right-clicking, and is displayed at the corresponding position.

## Basic Usage

  After importing, pass in an Event and a custom menu to invoke it.

```vue
<template>
  <div>
    <d-button @click="showService($event)" variant="solid">Click to Trigger</d-button>
    <d-button @click.right.native="rightClickMenu($event)">Right-click to Trigger</d-button>
  </div>
</template>

<script setup>
import { getCurrentInstance } from 'vue';

const menuList = [
  {
    label: 'Print 1',
    operation: () => console.log(1),
  },
  {
    label: 'Print 2',
    operation: () => console.log(2),
  },
];

const { proxy } = getCurrentInstance();

const showMenu = e => {
  proxy.$contextMenu(e, menuList);
};

const rightClickMenu = e => {
  e.preventDefault();
  proxy.$contextMenu(e, menuList);
};
</script>
```



### ContextMenu Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|:---|
|menuList|[MenuList](#menulist)|[]|Menu list|[Basic Usage](#basic-usage)|

### ContextMenu Events

|Event|Type|Description|
|:---|:---|:---|
|close|`() => void`|Close event|

### Type Definitions

#### MenuList

```ts
type MenuList = Array<MenuItem>;
```

#### MenuItem

```ts
interface MenuItem {
  label: string;
  operation: Function;
}
```
