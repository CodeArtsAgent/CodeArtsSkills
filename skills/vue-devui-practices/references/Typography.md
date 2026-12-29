# Typography Text Layout

Text layout

## Title Usage

  Set the text style via `type`; for titles we support four types: `page`, `modal`, `drawer`, and `card`

```vue
<template>
  <div>
    <d-title>Page Title</d-title>
    <d-title type="modal">Modal Title</d-title>
    <d-title type="drawer">Drawer Title</d-title>
    <d-title type="card">Card Title</d-title>
    <d-title size="24px" color="#465eb8" weight="500">Custom Title</d-title>
  </div>
</template>
```

### Text Usage

  Set the text style via `type`; for regular text we support four types: `default`, `warning`, `danger`, and `success`

```vue
<template>
  <div>
    <d-text>Regular Text</d-text>
    <d-text type="warning">Warning Text</d-text>
    <d-text type="danger">Important Notice</d-text>
    <d-text type="success">Success Text</d-text>
    <d-text size="20px" color="lightgray">Custom Text</d-text>
    <d-text :copyable="copyable">Cannot Copy</d-text>
  </div>
</template>
<script setup>
const copyable = false;
</script>
```

### Editable Usage

  Set the display form via the `default` slot, and display the editing state via the `editingTpl` slot

```vue
<template>
  <d-form :data="formModel">
    <d-form-item field="name" label="Name">
      <d-typography ref="typography" placeholder="" :editable="editable" :trigger="'click'">
        <template #default>
          <div>{{ formModel.name }}</div>
        </template>
        <template #editingTpl>
          <d-input v-model="formModel.name" autofocus autocomplete="off" @blur="onBlur" />
        </template>
      </d-typography>
    </d-form-item>
  </d-form>
</template>

<script setup>
import { reactive, ref } from 'vue';

const editable = true;
const trigger = 'click';
const typography = ref(null);
const selectOptions = reactive(['Options1', 'Options2', 'Options3']);
const onBlur = () => {
  typography.value.editing = false;
};

let formModel = reactive({
  name: '123',
});
</script>
```

### Single-line Text Overflow Ellipsis

  Can be used together with `d-tooltip` to show a tip with the full content

```vue
<template>
  <div>
    <div>Single-line Ellipsis</div>
    <d-tooltip
      content="The purpose of standardized componentization is not to limit creation, but to make creators more certain, scientific, and efficient. The value of all behavior decisions is subordinated to the product business. The product business is always more important than componentization itself; business first. Standards are not absolute, dogmatic, cold, or mandatory. In actual work there are always new requirements, opportunities to optimize existing code, and emotional design needs that go beyond general common standards. While staying restrained, standards may be broken based on strong business needs; afterwards, if there is sufficient reason to iterate out a component, then componentize it."
    >
      <d-ellipsis
        content="The purpose of standardized componentization is not to limit creation, but to make creators more certain, scientific, and efficient. The value of all behavior decisions is subordinated to the product business. The product business is always more important than componentization itself; business first. Standards are not absolute, dogmatic, cold, or mandatory. In actual work there are always new requirements, opportunities to optimize existing code, and emotional design needs that go beyond general common standards. While staying restrained, standards may be broken based on strong business needs; afterwards, if there is sufficient reason to iterate out a component, then componentize it."
      ></d-ellipsis>
    </d-tooltip>
  </div>
</template>
```

### Title Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|type|`string`|'page'|Defaults to the page title style|
|weight|`string`|--|Font weight|
|color|`string`|--|Font color|
|size|`string`|--|Font size|

_The available values for type are:_`page`, `modal`, `card`, `drawer`

### Title Slots

|Slot Name|Description|
|:---|:---|
|default|Default display slot|

### Text Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|type|`string`|'default'|Defaults to the page title style|
|copyable|`boolean`|true|Whether copy is allowed|
|color|`string`|--|Font color|
|size|`string`|`'14px'`|Font size|

_The available values for type are:_`default`, `warning`, `danger`, `success`

### Text Slots

|Slot Name|Description|
|:---|:---|
|default|Default display slot|

### Ellipsis Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|maxLine|`number`|1|Number of lines to display|
|content|`string`|--|Text content|
|customFix|`number`|0|Custom number of correction characters|
|expandText|`string`|''|Custom expand text|
|collapseText|`string`|''|Custom collapse text|
|position|`'start' \|'end'`|'end'|Sets the ellipsis position|

### Typography Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|content|`string`|--|Default value|
|editable|`boolean`|false|Whether it is editable|
|operations|`ITypographyOperation[]`|[]|Operation icon configuration|
|trigger|`'operate' \|'click'`|'operate'|Trigger method|

### Typography Events

|Parameter Name|Type|Description|
|:---|:---|:---|
|changeEvent|`{operation, content}`|Event triggered when the editing state changes|

### Typography Slots

|Slot Name|Description|
|:---|:---|
|default|Default display slot|
|editingTpl|Editing state display slot|
