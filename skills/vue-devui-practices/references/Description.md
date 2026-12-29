# Descriptions

A table for displaying data.

## Basic Usage

```vue
<template>
  <d-descriptions :title="title" :items="items"></d-descriptions>
</template>
<script setup>
import { h, resolveComponent } from 'vue';

const title = h(
  'div',
  { style: 'display: flex; gap: 12px; align-items: center;' },
  [h('span', 'Order Detail'), h(resolveComponent('d-status'), { type: 'waiting' }, () => 'Progress')]
);

const items = [
  { key: '0', label: 'OrderID', children: '5678', helpTips: 'Unique order ID' },
  { key: '1', label: 'UserName', children: 'Bob Johnson' },
  { key: '2', label: 'Telephone', children: h(resolveComponent('d-text'), { type: 'danger' }, () => '+86 88888888') },
  { key: '3', label: 'Email', children: 'defghijvki.user.bob.johnson@example.com', span: 2 },
  { key: '4', label: 'Goods', children: 'SmartWatch 9000 features and specifications...' },
  { key: '5', label: 'Address', children: 'Smart community (Sunshine Mountain)' },
  { key: '6', label: 'Remark', children: 'Order #5678 with special handling instructions...' }
];
</script>
```

### Descriptions Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|column|`number`|3|Optional, number of columns in a row|
|bordered|`boolean`|false|Optional, whether to show borders|
|direction|[IDescriptionsDirection](#idescriptionsdirection)|'horizontal'|Optional, arrangement direction|
|items|[IDescriptionsItems](#idescriptionsitems)|--|Optional, content|
|title|`string \|number \|JSX.Element`|--|Optional, title|

### Descriptions Type Definitions

#### IDescriptionsDirection

```ts
type IDescriptionsDirection = 'horizontal' | 'vertical';
```

#### IDescriptionsItem

```ts
type IDescriptionsItem = Readonly<{
  key: string;
  label?: string | number | JSX.Element;
  children?: string | number | JSX.Element;
  helpTips?: IDescriptionsHelpTips;
  span?: number;
}>;
```

#### IDescriptionsItems

```ts
type IDescriptionsItems = ReadonlyArray<IDescriptionsItem>;
```

#### IDescriptionsHelpTips

> For the `PopoverProps` type, please refer to the Popover parameters of the Popover tooltip component.

```ts
type IDescriptionsHelpTips = string | PopoverProps;
```
