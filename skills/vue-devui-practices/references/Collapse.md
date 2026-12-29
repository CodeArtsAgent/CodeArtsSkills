# Collapse

Contain content areas by using collapse panels.

## Basic Usage

Multiple panels can be expanded at the same time without affecting each other.

```vue
<template>
  <div>
    <d-collapse v-model="collapseValue">
      <d-collapse-item title="Immersive" name="immersive">
        <div>
          Immersive experience includes both sensory experience and cognitive experience. When the user's personal skills match the challenges they face and remain in a stable state for a long time, the user reaches a state of flow and is not easily disturbed by external factors.
        </div>
      </d-collapse-item>
      <d-collapse-item title="Flexible" name="flexible">
        <div>It comes with various complete templates and typical scenarios. At the same time, DevUI provides more than 50 independent atomic-level components. Users can freely combine them to assemble molecule-level controls that meet their own product needs;</div>
        <div>You can choose flexibly according to your own product requirements: you can directly use the existing typical page templates, or start from small components and assemble your own pages with existing resources.</div>
      </d-collapse-item>
      <d-collapse-item title="Simple" name="simple" disabled>
        <div>Adhere to user-centered design, focus on intuitive accessibility, and exemplify services to help users quickly integrate into usage.</div>
        <div>At the same time, DevUI provides a large number of shortcuts, as well as graphical information feedback and guidance, to simplify the usage process and lower the barrier to use.</div>
        <div>Let users get what they see, so they can get started quickly and enjoy convenience and practicality.</div>
      </d-collapse-item>
    </d-collapse>
  </div>
</template>
<script setup>
import { ref } from 'vue';

const collapseValue = ref(['immersive']);
</script>
```

### Collapse Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|`string \|array`|''|Required, bound value, the currently active panel (a string in accordion mode, an array otherwise)|
|accordion|`boolean`|false|Optional, whether to enable accordion effect|
|destroy-on-hide|`boolean`|true|Optional, whether to destroy the content area after the panel is collapsed|
|fix-title `2.39.0`|`boolean`|false|Optional, whether to fix the title at the top when scrolling|

### Collapse Events

|Event|Type|Description|
|:---|:---|:---|
|change|`(value: string \|array) => void`|Optional, callback function triggered when the collapse panel changes|

### Collapse Slots

|Name|Description|
|:---|:---|
|default|Customize the default content, usually the CollapseItem sub-component|

### Collapse Item Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|name|`string \|number`|''|Required, unique identifier of the currently active panel|
|title|`string`|''|Optional, title of the panel (choose one of `title` and the slot)|
|disabled|`Boolean`|''|Optional, whether the current panel is disabled|

### Collapse Item Slots

|Name|Description|
|:---|:---|
|default|Customize the expanded content under a single panel|
|title|Customize the title content of a single panel|
