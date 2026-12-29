# CascaderPro Cascading Menu

Dropdown cascading menu

## Basic Usage

`v-model` is the two-way bound value; `options` is the option data; `show-path` indicates whether to display the path of the selected item, which defaults to `false`; `clearable` indicates one-click clearing of the selected items.

```vue
<template>
  <d-cascader-pro v-model="selected" :options="options" show-path clearable placeholder="Please select" @value-change="onChange"></d-cascader-pro>
</template>

<script setup>
import { ref } from 'vue';

const selected = ref([]);
const options = ref([
  {
    label: 'option1',
    value: 1,
    children: [
      {
        label: 'option1-1',
        value: 4,
        children: [
          {
            label: 'option1-1-1',
            value: 8,
            children: [],
          },
          {
            label: 'option1-1-2',
            value: 9,
            children: [
              {
                label: 'option1-1-2-1',
                value: 81,
              },
            ],
          },
        ],
      },
      {
        label: 'option1-2',
        value: 41,
      },
    ],
  },
  {
    label: 'option2',
    value: 2,
    children: [
      {
        label: 'option2-1',
        value: 5,
        children: [
          {
            label: 'option2-1-1',
            value: 51,
          },
          {
            label: 'option2-1-2',
            value: 61,
            disabled: true,
          },
        ],
      },
      {
        label: 'option2-2',
        value: 6,
        children: [
          {
            label: 'option2-2-1',
            value: 512,
          },
          {
            label: 'option2-2-2',
            value: 611,
          },
        ],
      },
      {
        label: 'option2-3',
        value: 712,
      },
    ],
  },
  {
    label: 'option3',
    value: 3,
    children: [],
    disabled: true,
  },
]);

const onChange = e => {
  console.log(e);
};
</script>
```

### CascaderPro Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|[CascaderNodeValue[] \|CascaderNodeValue[][]](#cascadernodevalue)|[]|The two-way bound selected value; an array for single selection, a two-dimensional array for multiple selection|
|options|[CascaderOption[]](#cascaderoption)|[]|Optional. Option data|
|show-path|`boolean`|false|Optional. Whether to display the path of the selected items|
|clearable|`boolean`|false|Optional. Whether to support one-click clearing of the selected items|
|placeholder|`string`|''|Optional. Placeholder of the input box|
|disabled|`boolean`|false|Optional. Whether to disable the selector|
|multiple|`boolean`|false|Optional. Whether to enable multiple selection mode|
|searchable|`boolean`|false|Optional. Whether options are searchable|
|search-fn|`(item: InnerCascaderOption, keyword: string) => boolean`|--|Optional. Custom search logic|
|expand-trigger|`'hover' \|'click'`|'hover'|Optional. The way the sub-menu expands|
|can-select-parent|`boolean`|false|Optional. Whether parent nodes are selectable|
|checkable-relation|[CheckableRelation](#checkablerelation)|'both'|Optional. The parent-child node relationship|
|key-map|[ICascaderKeyMap](#icascaderkeymap)|--|Optional. Custom key name mapping|
|menu-width|`number`|200|Optional. The width of a single list in the dropdown menu|
|separator|`string`|' / '|Optional. The character separating options|
|overlay-class|`string`|''|Optional. The dropdown class name, used for custom styles|
|append-to-body|`boolean`|true|Optional. Whether the dropdown is rendered under body|
|position|[Placement[]](#placement)|['bottom-start', 'top-start']|Optional. The position where the dropdown is rendered|
|menu-shift-offset|`number`|16|Optional. When none of the positions in `position` can fit, the dropdown menu automatically snaps to the edge; this parameter sets the offset from the screen boundary when snapping to the edge|
|collapse-tags|`boolean \|number`|false|Optional. Whether to collapse the selected values into a count when there are many selected values|
|collapse-tags-tooltip|`boolean` \|[ICascaderTagsTooltipConfig](#icascadertagstooltipconfig)|false|Optional. Whether to show the specific values when hovering over the collapsed count|
|tag-max-width|`number`|--|Optional. The maximum width of each tag in multiple selection; by default it fills the container|
|display-type|`'popup' \|'panel'`|'popup'|Optional. Display form; `popup` shows the cascading menu as a popup, `panel` places the host and the cascading menu at the same level|
|search-menu-width `2.43.0`|`number`|300|Optional. The width of the search dropdown|

### CascaderPro Events

|Event|Type|Description|
|:---|:---|:---|
|value-change|`Function(value: CascaderNodeValue[] \|CascaderNodeValue[][])`|Event triggered when the selected value changes|
|toggle-change|`Function(status: boolean)`|Triggered when the expanded/collapsed state of the dropdown menu changes|
|lazy-load|`Function(node: InnerCascaderOption, cb: (param: LazyLoadCbParam) => void))`||

### CascaderPro Slots

|Slot Name|Type|Description|
|:---|:---|:---|
|host|--|Custom host element|
|option|`scope: Record<string, any>`|Customize the structure of each option; the parameter is the data of each option|
|empty `2.41.0`|--|Customize the structure when the list is empty|
|searchEmpty `2.41.0`|--|Customize the structure when the search result is empty|
|emptyMenuRender `2.44.0`|`scope: { nodes: InnerCascaderOption[]; menuIndex: number }`|Customize the content of an empty level; menuIndex is counted from 0|

### CascaderPro Methods

|Method Name|Type|Description|
|:---|:---|:---|
|getCheckedNodes `2.42.0`|`() => InnerCascaderOption[]`|Get the selected nodes; in single selection, returns the selected leaf node; in multiple selection, returns the fully selected nodes|
|toggleMenuVisible `2.44.0`|`(status?: boolean) => void`|Update the expanded/collapsed state of the dropdown panel; the state can be specified via the status parameter|

### Type Definitions

#### CascaderNodeValue

The value of an option

```ts
type CascaderNodeValue = string | number;
```

#### CascaderOption

```ts
interface CascaderOption {
  label: string; // Display content of the option
  value: string | number; // Option value
  children: CascaderOption[]; // Sub-levels
  disabled?: boolean; // Whether disabled
  forceShowEmptyMenu?: boolean; // Whether to force an empty node to show the next level, 2.44.0+
}
```

#### CheckableRelation

The parent-child linkage relationship in multiple selection

```ts
type CheckableRelation = 'upward' | 'downward' | 'both' | 'none';
```

#### ICascaderKeyMap

Supported custom key names

```ts
interface ICascaderKeyMap {
  label?: string;
  value?: string;
  children?: string;
  disabled?: string;
}
```

#### ICascaderTagsTooltipConfig

The configurable tooltip parameters in multiple selection

```ts
interface ICascaderTagsTooltipConfig {
  trigger: 'hover' | 'click'; // Trigger mode, defaults to hover
  position: Placement[]; // Expand position, defaults to top
  popMaxWidth: number; // Maximum width, defaults to 300px
  class: string; // Class name for custom styles
}
```

#### InnerCascaderOption

The processed option data

```ts
interface InnerCascaderOption {
  $label: CascaderNodeValue; // The content displayed for the option
  $value: CascaderNodeValue; // The value of an option
  $parent?: InnerCascaderOption; // Parent node
  childList: InnerCascaderOption[]; // List of child nodes
  descendantList: InnerCascaderOption[]; // List of descendant nodes
  parentNodes: InnerCascaderOption[]; // List of ancestor nodes
  parentLabels: CascaderNodeValue[];
  parentValues: CascaderNodeValue[];
  $disabled: boolean;
  $isLeaf: boolean;
  $active: boolean; // Selected in single selection
  $checked: boolean; // Selected in multiple selection
  $halfChecked: boolean; // Whether half-checked in multiple selection
  $loading: boolean;
  $level: number;
  $searchLabel?: string;
}
```

#### LazyLoadCbParam

Parameters of the lazy-load callback function

```ts
interface LazyLoadCbParam {
  node: InnerCascaderOption; // The current option data
  children: CascaderOption[]; // List of child nodes
}
```

#### Placement

```ts
type Placement =
  | 'top'
  | 'right'
  | 'bottom'
  | 'left'
  | 'top-start'
  | 'top-end'
  | 'right-start'
  | 'right-end'
  | 'bottom-start'
  | 'bottom-end'
  | 'left-start'
  | 'left-end';
```
