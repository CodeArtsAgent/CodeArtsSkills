# ConfigProvider Global Configuration

A component for globally setting the configuration of DevUI components.

### Set the DataGrid Empty State Image

You can use the `empty` slot to globally set the empty state image of data-grid, when data-grid has no empty state image configured.

```vue
<template>
  <d-config-provider>
    <d-data-grid/>
    <template #empty>
      <div>No data</div>
    </template>
  </d-config-provider>
</template>
<script setup>
const columns = [
  { field: 'firstName', header: 'First Name', helpTipsConfig: { content: 'Given name' } },
  { field: 'lastName', header: 'Last Name' },
  { field: 'gender', header: 'Gender', searchMaxLength: 20, panelType: 'search', filterable: true },
  { field: 'date', header: 'Date of birth' },
];
</script>
```

### Set the Spacing Between Popups and Their Hosts

Use the `popupOffset` parameter to globally set the spacing between popups and their hosts.

```vue
<template>
  <d-config-provider :popupOffset="4">
    <h5>Dropdown</h5>
    <d-dropdown place-strategy="no-space">
      <d-button>Dropdown</d-button>
      <template #menu>
        <ul>
          <li>Item 1</li>
          <li>Item 2</li>
          <li>Item 3</li>
          <li>Item 4</li>
        </ul>
      </template>
    </d-dropdown>
    <h5>Select</h5>
    <d-select v-model="selectValue" :options="options"></d-select>
  </d-config-provider>
</template>
<script setup>
import { ref } from 'vue';

const selectValue = ref('');
const options = ref(new Array(6).fill(0).map((item, i) => `Option ${i + 1}`));
</script>
```

### Parameters

|Parameter|Type|Default|Description|Jump to Demo|
|---|---|---|---|---|
|popupOffset|`number`|--|Optional, sets the spacing between popups and their hosts|[Set the Spacing Between Popups and Their Hosts](#set-the-spacing-between-popups-and-their-hosts)|
|iconPrefix|`string`|--|Optional, sets the icon prefix||
|modalWrapClass|`string`|--|Optional, customizes the style of the parent node of the modal dialog||

### Slots

|Slot|Type|Description|Jump to Demo|
|---|---|---|---|
|empty|--|Optional, slot for setting the empty state image of data-grid|[Set the DataGrid Empty State Image](#set-the-datagrid-empty-state-image)|
