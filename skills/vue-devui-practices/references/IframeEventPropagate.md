# IframeEventPropagate iframe Bubble Event

Capture events inside an iframe. Supported in version `2.38.0` and later.

## Basic Usage

Add this directive to the outer element of the iframe to propagate the iframe's mouse events (the `click` event by default) to that element. The example shows clicking inside the iframe to close the dropdown menu.



```vue
<template>
  <d-dropdown>
    <d-button>Click Me</d-button>
    <template #menu>
      <d-list>
        <d-list-item>Item 1</d-list-item>
        <d-list-item>Item 2</d-list-item>
        <d-list-item>Item 3</d-list-item>
        <d-list-item>Item 4</d-list-item>
      </d-list>
    </template>
  </d-dropdown>
  <div v-dIframeEventPropagate>
    <div><h2>Parent container</h2></div>
    <iframe id="iframeEventPropagate"></iframe>
  </div>
</template>

<script setup>
import { onMounted } from 'vue';

onMounted(() => {
  const divElement = document.createElement('div');
  divElement.innerHTML = `
      <h2>iframe</h2>
      <p>After the dropdown is expanded, click here to close the dropdown menu</p>
  `;
  document.querySelector('iframe#iframeEventPropagate').contentDocument.body.appendChild(divElement);
});
</script>
```



### IframeEventPropagate Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|v-dIframeEventPropagate|`string`|'click'|Event captured inside the iframe|
