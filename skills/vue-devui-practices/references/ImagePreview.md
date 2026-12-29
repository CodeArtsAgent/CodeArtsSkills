# ImagePreview Image Preview

A component for previewing one or more images.

## Basic Usage

Use the v-d-image-preview directive to preview images within a container.

```vue
<template>
  <div v-d-image-preview>
    <img v-for="src in imageList" :src="src" :key="src" />
  </div>
</template>

<script setup>
import { ref } from 'vue';

const _imageList = ['../../assets/image1.png', '../../assets/image2.png'];
const imageList = ref(_imageList);
</script>
```

### Service Invocation

```vue
<template>
  <d-button variant="solid" @click="open">Service Invocation</d-button>
</template>

<script setup>
import { getCurrentInstance } from 'vue';

const imageList = ['../../assets/image1.png', '../../assets/image2.png'];
const { proxy } = getCurrentInstance();

function open() {
  proxy.$imagePreviewService.open({ url: imageList[0], previewUrlList: imageList });
}
return { open };

/**
 * On-demand import invocation
 * import { ImagePreviewService } from '@devui/vue-devui/image-preview';
 * ImagePreviewService.open({ url: imageList[0], previewUrlList: imageList })
 */
</script>
```

### dImagePreview Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|custom|`object`|--|Optional, the directive automatically injects an open method; use custom.open to open the preview window|
|disableDefault|`boolean`|false|Optional, disables the default click-to-preview behavior|
|zIndex|`number`|1050|Optional, sets the z-index value of the image during preview|
|backDropZIndex|`number`|1049|Optional, sets the z-index value of the image background during preview|
|ignoreElements|`string[]`|--|Optional, CSS selector(s) of the image or common parent of several images to be ignored|
|loop|`boolean`|true|Optional, whether clicking the left and right arrows loops through the images|
|destroyOnHostHide|`boolean`|true|Optional, whether to destroy the image preview when the host element of the directive is destroyed|
