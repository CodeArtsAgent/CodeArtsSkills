# Skeleton Skeleton Screen

Used to display a set of placeholder graphics while content is loading.

### Custom Layout

  When the default layout does not meet your needs, you can customize the layout structure; width, height and other styles can be customized via `class` and `style`.

```vue
<template>
  <d-button @click="loading = !loading">Show/Hide</d-button>
  <br />
  <br />
  <d-skeleton :loading="loading">
    <div>
      <d-avatar name="MyAvatar" :width="36" :height="36"></d-avatar>
      <p>A short piece of text</p>
      <d-button variant="solid">A button</d-button>
    </div>
    <template #placeholder>
      <d-skeleton-item variant="circle"></d-skeleton-item>
      <d-skeleton-item></d-skeleton-item>
      <d-skeleton-item round></d-skeleton-item>
    </template>
  </d-skeleton>
</template>
<script setup>
import { ref } from 'vue';

const loading = ref(true);
</script>
```



### Skeleton Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|loading|`boolean`|`true`|Whether to display the skeleton screen; when `false` is passed, the content after loading is displayed|
|show-animation|`boolean`|`true`|Whether to enable animation|
|round|`boolean`|`false`|Whether to display a rounded style|
|rows|`number`|`3`|Default layout, configures the number of lines displayed for the paragraph|

### Skeleton Slots

|Slot Name|Description|
|:---|:---|
|default|The content displayed after loading is complete|
|placeholder|Customize the skeleton screen structure|

### SkeletonItem Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|variant|[IVariant](#ivariant)|`square`|The skeleton screen shape|
|size|[ISize](#isize)|`md`|For the `image` and `circle` shapes, three built-in sizes are available|

### SkeletonItem Type Definitions

#### IVariant

```ts
type IVariant = 'image' | 'circle' | 'square';
```

#### ISize

```ts
type ISize = 'lg' | 'md' | 'sm';
```
