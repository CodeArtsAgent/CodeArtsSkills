# Modal Dialog

A modal dialog.

### Basic Usage

`v-model` two-way binding controls whether the Modal is displayed; the `title` parameter sets the Modal title.

`style` and `class` are automatically inherited onto the `.dv-modal` popup.

`overlay-class` is used to set the style of the overlay layer.


```vue
<template>
  <d-button @click="handleClick">Open modal</d-button>
  <d-modal
    type="warning"
    v-model="visible"
    title="Start Snapshot Version"
    modal-wrap-class="modal-wrap"
    overlay-class="modal-overlay"
  >
    <div>name: {{ data.name }}</div>
    <div>age: {{ data.age }}</div>
    <div>address: {{ data.address }}</div>
    <template #footer>
      <d-modal-footer>
        <d-button variant="solid" size="lg" @click="hidden">Confirm</d-button>
        <d-button variant="solid" color="secondary" size="lg" @click="hidden">Cancel</d-button>
      </d-modal-footer>
    </template>
  </d-modal>
</template>

<script setup>
import { ref, reactive } from 'vue';

const visible = ref(false);
const data = reactive({
  name: 'Tom',
  age: 20,
  address: 'Chengdu',
});
const handleClick = () => {
  visible.value = true;
};
const hidden = () => {
  visible.value = false;
};
</script>
```

### Modal Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|`boolean`|false|Whether to display the Modal|
|title|`string`|-|Optional. The title of the Modal|
|type|`'success' \|'danger' \|'warning' \|'info'`|-|Optional. The Modal prompt type|
|lock-scroll|`boolean`|true|Optional. Whether to lock body scrolling|
|close-on-click-overlay|`boolean`|true|Optional. Whether clicking the blank area can close the Modal|
|before-close|`(done) => void`|-|Optional. Callback before closing. Calling done closes the Modal|
|escapable|`boolean`|true|Optional. Whether the popup can be closed with the esc key|
|show-close|`boolean`|true|Optional. Whether to show the close button|
|show-overlay|`boolean`|true|Optional. Whether to show the overlay layer|
|append-to-body|`boolean`|true|Optional. Whether to append the Modal to the body|
|overlay-class|`string`|''|Optional. Custom style for the overlay layer|
|modal-wrap-class `2.41.0`|`string`|''|Optional. Custom style for the popup's parent node|
|is-draggable|`boolean`|false|Optional. Whether it is draggable. Only effective when there is a header|
|destroy-on-hide|`boolean`|true|Optional. Whether to destroy the DOM element when the Modal is closed|
|show-fullscreen|`boolean`|false|Optional. Whether to show the fullscreen button|
|fullscreen|`boolean`|-|Optional. Whether fullscreen|
|show-animation `2.37.0`|`boolean`|true|Optional. Whether to show the animation|
|width|`string`|-|Optional. Width of the modal|
|close-icon `2.41.0`|`string`|--|Optional. Custom close icon|
|fullscreen-icon `2.41.0`|`string`|--|Optional. Custom fullscreen icon|
|exit-fullscreen-icon `2.41.0`|`string`|--|Optional. Custom exit-fullscreen icon|

### Modal Events

|Event|Type|Description|
|---|---|---|
|fullscreen-change|`Function(isFullscreen: boolean)`|Fullscreen toggle event. Returns whether the fullscreen state is set|
|close|`() => void`|Popup close callback|

### Modal Slots

|Slot Name|Description|
|:---|:---|
|default|Modal content|
|header|Customize the Modal header|
|footer|Customize the Modal footer|

### ModalExpose

|Parameter Name|Type|Description|
|---|---|---|
|el `2.38.0`|`HTMLElement \|undefined`|Popup root node|
|close `2.40.0`|`() => void`|Method to close the popup|

### Service Invocation Parameters (including Modal parameters)

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|title|`string`||Optional. The title of the Modal|
|content|`string\|VNode`||Optional. The content of the Modal|
|onConfirm|`(close: Function) => void`||Optional. Callback when the confirm button of the Modal is clicked|
|onCancel|`() => void`||Optional. Callback when the cancel button of the Modal is clicked|
|confirmButtonText|`string`|Confirm|Optional. Text of the Modal confirm button|
|cancelButtonText|`string`|Cancel|Optional. Text of the Modal confirm button|
|isShowConfirmButton|`boolean`|true|Optional. Whether to show the confirm button of the Modal|
|isShowCancelButton|`boolean`|true|Optional. Whether to show the cancel button of the Modal|
|confirmAutoClose|`boolean`|true|Optional. Whether the Modal closes automatically after the confirm button is clicked|
|header|`VNode`||Optional. Custom header for the Modal|

## Best Practices

- Manage each popup feature in a separate vue file
