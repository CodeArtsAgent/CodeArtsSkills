# Tabs Tabs

Tab switching component.

## Basic Usage


```vue
<template>
  <d-tabs v-model="id">
    <d-tab id="tab1" title="Tab1">
      <span>Tab1 Content</span>
    </d-tab>
    <d-tab id="tab2" title="Tab2">
      <span>Tab2 Content</span>
    </d-tab>
    <d-tab id="tab3" title="Tab3">
      <span>Tab3 Content</span>
    </d-tab>
  </d-tabs>
</template>
<script setup>
import { ref } from 'vue';
const id = ref('tab1');
</script>
```

### Tabs Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|type|[ITabsType](#itabstype)|'tabs'|Optional, the type of the tab group|
|show-content|`boolean`|true|Optional, whether to display the content corresponding to the tab|
|v-model|`string \|number \|boolean`|--|Optional, the currently active tab, the value is the id of the tab|
|custom-width|`string`|--|Optional, customize the width of the tab|
|before-change|`function\|Promise`|--|Callback function before tab switching, returns a boolean type; returning false can prevent the tab from switching|
|reactivable|`boolean`|false|Optional, whether to trigger the `active-tab-change` event when clicking the currently active tab,<br>`true` allows triggering, `false` does not|
|closeable|`boolean`|false|Optional, whether to display the delete tab icon|
|addable|`boolean`|false|Optional, whether to display the add tab icon|
|destroy-on-hide|`boolean`|true|Optional, whether to destroy the tab content when it is hidden|
|auto-layout|`boolean`|false|Optional, enable when there is too much tabs data and scrolling display is needed|
|draggable|`boolean`|false|Optional, whether to allow dragging to adjust the order|
|dropdown-position|[Placement[]](#placement)|['bottom', 'bottom-start', 'bottom-end']|Optional, sets the position of the right-side dropdown expansion panel when there is a large amount|
|append-to-body|`boolean`|true|Optional, whether to render the popup layer under body|

### Tabs Events

|Parameter|Type|Description|
|---|---|---|
|active-tab-change|`function(string\|number)`|Optional, callback function for tab switching, returns the id of the currently active tab|
|tab-remove|`function(tab, event)`|Optional, triggered when the tab remove button is clicked, `tab` is the tab object being removed|
|tab-add|`function()`|Optional, triggered when the tab add button is clicked|
|tab-change|`function(string\|number)`|Optional, callback function for adding and removing tabs, returns the operated tab id and operation (add \|delete)|
|tab-sort|`function(tabs, fromIndex, toIndex)`|Optional, callback function for drag sorting, returns the array after drag sorting and `fromIndex` (the original drag position), `toIndex` (the new drag position)|

### Tabs Methods

|Method Name|Type|Description|
|:---|:---|:---|
|updateSlider `2.37.0`|`() => void`|Updates the style of the white slider of the `slider` type|

### Tab Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|id|`number \|string \|boolean`|--|Optional, the id value of the tab, needs to be set to a unique value|
|title|`string`|--|Optional, the title of the tab|
|disabled|`boolean`|false|Optional, whether the tab is unavailable|
|closeable|`boolean`|false|Optional, whether the tab can be closed; when the closeable of tabs is true, this property does not take effect|
|tooltip-config `2.37.0`|[TooltipProps](../tooltip/#tooltip-parameters)|--|Optional, the content shown when hovering over the tab, supports all parameters of tooltip|

### Tab Slots

|Name|Description|
|---|---|
|title|Customize the tab title|

### Type Definitions

#### ITabsType

```ts
type ITabsType = 'tabs' | 'pills' | 'options' | 'wrapped' | 'slider';
```

#### ITabPositionType

```ts
type ITabPositionType = 'top' | 'right' | 'bottom' | 'left';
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
