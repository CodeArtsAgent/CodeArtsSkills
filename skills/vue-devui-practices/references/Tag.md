# Tag Tag

Tag display component.

## Basic Usage

  Select the tag type via the `type` property, customize the theme color via the `color` property, and set the maximum tag width via max-width

```vue
<template>
  <div>
    <d-tag>Tag One</d-tag>
    <d-tag type="primary">Tag Two</d-tag>
    <d-tag type="success">Tag Three</d-tag>
    <d-tag type="warning">Tag Four</d-tag>
    <d-tag type="danger">Tag Five</d-tag>
  </div>
  <div>
    <d-tag color="blue-w98">blue-w98</d-tag>
    <d-tag color="aqua-w98">aqua-w98</d-tag>
    <d-tag color="olivine-w98">olivine-w98</d-tag>
    <d-tag color="green-w98">green-w98</d-tag>
    <d-tag color="yellow-w98">yellow-w98</d-tag>
    <d-tag color="orange-w98">orange-w98</d-tag>
    <d-tag color="red-w98">red-w98</d-tag>
    <d-tag color="pink-w98">pink-w98</d-tag>
    <d-tag color="purple-w98">purple-w98</d-tag>
    <d-tag color="#aa2116">#aa2116</d-tag>
    <d-tag color="#007d65">#007d65</d-tag>
  </div>
  <div>
    <d-tag type="primary" max-width="100px">This is a very long tag</d-tag>
  </div>
</template>
```

### Tag Group

Pass the list of tags to render via the `list` parameter.

`collapse-tags` is of boolean or number type, used to set whether to collapse the extra tags; when set to a number, the part exceeding the specified count is collapsed.

`collapse-tags-tooltip` is of boolean or object type, used to set whether to show the collapsed tags when hovering over or clicking the collapse count; when configured as an object, the tooltip can be configured through that object.

```vue
<template>
  <d-tags :list="list" type="success" :collapse-tags="4" :collapse-tags-tooltip="{ class: 'aaa' }" @tagClick="onTagClick" @tagDelete="onTagDelete">
    <template #tag="{ tag, index }">
      <span v-if="index !== 3">{{ tag.content }}</span>
      <span v-else>{{ tag.content }}-{{ tag.customData }}</span>
    </template>
  </d-tags>
</template>

<script setup>
const list = [
  { content: 'Tag One', deletable: true },
  { content: 'Tag Two', type: 'primary' },
  { content: 'Tag Three', titleContent: 'Tag Three' },
  { content: 'Tag Four', customData: 'Other fields' },
  { content: 'Tag Five' },
  { content: 'Tag Six' },
  { content: 'Tag Seven' },
];
const onTagClick = (item, index, e) => {
  console.log('tag click', item, index, e);
};
const onTagDelete = (item, index, e) => {
  console.log('tag delete', item, index, e);
};
</script>
```

### Tag Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|type|[TagType](#tagtype)|''|Optional, the type of the tag; once a type is specified, color does not take effect|
|color|`string`|''|Optional, the theme color of the tag|
|title-content|`string`|''|Optional, sets the content displayed by title when hovering|
|checked|`boolean`|false|Optional, the initial checked state of the tag|
|deletable|`boolean`|false|Optional, sets whether the tag can be deleted|
|size|[SizeType](#sizetype)|xs|Optional, the tag size|
|max-width|`string`|''|Optional, the maximum width of the tag; overflowing text is truncated with an ellipsis|
|clickable|`boolean`|false|Optional, enables pointer cursor on hover|

### Tag Events

|Event Name|Description|
|:---|:---|
|click|Event triggered when the tag is clicked|
|tag-delete|Event triggered when the tag is deleted|
|checked-change|Event triggered when the check state of the tag changes, the latest state of the tag can be obtained via parameters|

### Tag Slots

|Slot Name|Description|
|:---|:---|
|default|Customize the content displayed by the tag|

### Tags Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|list|[TagsListItem](#tagslistitem)|[]|Required, the list of tags to render, each list item is the parameter of each tag|
|collapse-tags|`boolean \|number`|false|Optional, whether to collapse the extra tags into a count display; when configured as a number, they are collapsed, and the part exceeding the specified count is collapsed|
|collapse-tags-tooltip|`boolean \|`[TagsTooltipConfig](#tagstooltipconfig)|false|Optional, whether to show the collapsed tags when hovering over the collapse count; when configured as an object, the collapsed tags are shown on hover, and the tooltip is configured through that object|
|type|[TagType](#tagtype)|''|Optional, used the same way as the same-named parameter of tag, takes effect on all tags, with lower priority than the same-named parameter in list|
|color|`string`|''|Optional, used the same way as the same-named parameter of tag, takes effect on all tags, with lower priority than the same-named parameter in list|
|title-content|`string`|''|Optional, used the same way as the same-named parameter of tag, takes effect on all tags, with lower priority than the same-named parameter in list|
|checked|`boolean`|false|Optional, used the same way as the same-named parameter of tag, takes effect on all tags, with lower priority than the same-named parameter in list|
|deletable|`boolean`|false|Optional, used the same way as the same-named parameter of tag, takes effect on all tags, with lower priority than the same-named parameter in list|
|size|[SizeType](#sizetype)|xs|Optional, used the same way as the same-named parameter of tag, takes effect on all tags, with lower priority than the same-named parameter in list|
|max-width|`string`|''|Optional, used the same way as the same-named parameter of tag, takes effect on all tags, with lower priority than the same-named parameter in list|
|clickable|`boolean`|false|Optional, used the same way as the same-named parameter of tag, takes effect on all tags, with lower priority than the same-named parameter in list|

### Tags Events

|Event Name|Callback Parameter|Description|Demo Link|
|:---|:---|:---|:---|
|tagClick|`(item: TagsListItem, index: number, e: Event) => void`|Optional, triggered when a tag is clicked|[Tag Group](#tag-group)|
|tagDelete|`(item: TagsListItem, index: number, e: Event) => void`|Optional, triggered when the delete icon of a tag is clicked|[Tag Group](#tag-group)|
|checkedChange|`(item: TagsListItem, index: number, e: boolean) => void`|Optional, event triggered when the check state of the tag changes||

### Tags Slots

|Slot Name|Parameter|Description|Demo Link|
|:---|:---|:---|:---|
|tag|`{ tag: TagsListItem; index: number }`|Customize the content displayed by each tag|[Tag Group](#tag-group)|

### Type Definitions

#### TagType

```ts
type TagType = 'primary' | 'success' | 'warning' | 'danger';
```

#### SizeType

```ts
type SizeType = 'sm' | 'xs';
```

#### TagsListItem

```ts
interface TagsListItem {
  content: string; // The content displayed by the tag
  // The parameters below are used the same way as the tag parameters, and have higher priority than the same-named parameters of tags
  type?: TagType;
  color?: string;
  titleContent?: string;
  checked?: boolean;
  clickable?: boolean;
  deletable?: boolean;
  size?: SizeType;
  maxWidth?: string;
  // Other fields
  [k: string]: any;
}
```

#### TagsTooltipConfig

```ts
interface TagsTooltipConfig {
  trigger?: 'hover' | 'click'; // Trigger method
  position?: Placement[]; // The expansion position of the tooltip
  class?: string; // Customize the style of the tooltip
}
```

#### Placement

```ts
export type Placement =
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
