# How to Use

Import in your module:

```ts
import { TagsModule } from "@avenueui/ng-devui/tags";
```

```html
<d-tag [tag]="'label color1'" [labelStyle]="'blue-w98'"></d-tag>
<d-tag
  [tag]="'large custom color#F50'"
  [customColor]="'#f50'"
  [titleContent]="'large size'"
  [size]="'lg'"
  [maxWidth]="'100px'"
></d-tag>
<d-tag
  [tag]="tagName"
  (tagDelete)="getTagValue($event); deleteTag($event)"
  [customViewTemplate]="customTag"
>
</d-tag>
<div [style.width.px]="300">
  <d-tags
    [tags]="tagList"
    [displayProperty]="'name'"
    [mode]="'checkable'"
    [titleProperty]="'id'"
    [hideBeyondTags]="true"
    [popConfig]="popConfig"
  >
  </d-tags>
</div>
<ng-template #customTag let-tag="tag">
  <span class="icon-partner"></span>
  <span title="{{ tag }}">{{ tag }}</span>
</ng-template>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-custom",
  templateUrl: "./custom.component.html",
})
export class CustomComponent {
  tagName = "partner";
  tagList = [
    { id: 911, name: "default color", labelStyle: "" },
    { id: 918, name: "label color1", labelStyle: "blue-w98" },
    { id: 1769, name: "label color2", labelStyle: "green-w98" },
    { id: 555, name: "label color4", labelStyle: "yellow-w98" },
    { id: 668, name: "custom label5", labelStyle: "pink-w98" },
    { id: 777, name: "custom label6", labelStyle: "purple-w98" },
  ];
  popConfig = {
    position: "right",
    zIndex: 1100,
  };

  getTagValue(value) {
    console.log(value.tag);
  }

  deleteTag(tag) {
    console.log(tag);
  }

  changeChecked(color, $event) {
    console.log(`${color} is selected: ${$event}`);
  }
}
```

## Tags

### d-tag Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|tag|`string`|--|Required. Records the entered tag and the selected tag|[Single Tag](demo#single-tag)|
|mode|`ITagMode`|<span style="white-space:nowrap">'default'</span>|Optional. Type of the tag. Options: `'default' \|'checkable' \|'closeable'`|[Single Tag](demo#single-tag)|
|variant|`ITagVariant`|'default'|Optional. Built-in extended type of the tag|[Solid Background Tag](demo#variant-tag)|
|size|`ITagSize`|'md'|Optional. Size of the tag. Options: `'md' \|'lg'`|[Single Tag](demo#single-tag)|
|titleContent|`string`|--|Optional. Sets the content of the title displayed on mouse hover|[Single Tag](demo#single-tag)|
|labelStyle|`string \|ITagColor`|''|Optional. Style of the tag. You can use 'blue-w98', 'aqua-w98', 'olivine-w98', 'green-w98', 'yellow-w98', 'orange-w98', 'pink-w98', 'red-w98', 'purple-w98', or pass a custom class|[Single Tag](demo#single-tag)|
|~~deletable~~|`boolean`|false|Optional. Sets whether the tag can be deleted|[Single Tag](demo#single-tag)|
|customViewTemplate|`TemplateRef<any>`|--|Optional. Custom tag template|[Single Tag](demo#single-tag)|
|checked|`boolean`|false|Optional. Initial checked state of the tag|[Single Tag](demo#single-tag)|
|customColor|`string`|''|Optional. Pass a color string (e.g. '#f50') to customize the color of a colored tag|[Single Tag](demo#single-tag)|
|maxWidth|`string`|--|Optional. Maximum tag width. Text exceeding it is truncated and an ellipsis appears|[Single Tag](demo#single-tag)|
|beforeDelete|`(tag?: string)=>boolean\|Promise<boolean>\|Observable<boolean>`|--|Optional. Callback before deletion|

### d-tag Events

|Event Name|Type|Description|
|---|---|---|---|
|tagDelete|`EventEmitter<{ tag: tag, event: event }>`|Event triggered when a tag is deleted|[Single Tag](demo#single-tag)|
|checkedChange|`EventEmitter<boolean>`|Event triggered when the checked state of a tag changes||

### d-tags Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|tags|`Array`|[]|Required. Records the entered tags and the selected tags|[Tag Group](demo#tags-group)|
|mode|`ITagMode`|'default'|Optional. Type of the tag `'default' \|'checkable' \|'closeable'`|[Tag Group](demo#tags-group)|
|variant|`ITagVariant`|'default'|Optional. Built-in extended type of the tag|[Solid Background Tag](demo#variant-tag)|
|size|`ITagSize`|'md'|Optional. Size of the tag. Options: `'md' \|'lg'`|[Tag Group](demo#single-tag)|
|displayProperty|`string`|''|Optional. Sets the property name so that the tag name is the value corresponding to that property|[Tag Group](demo#tags-group)|
|~~deletable~~|`boolean`|false|Optional. Sets whether the tag can be deleted|[Tag Group](demo#tags-group)|
|titleProperty|`string`|''|Optional. Sets the property name of the value displayed in the title on mouse hover|[Tag Group](demo#tags-group)|
|hideBeyondTags|`boolean`|false|Optional. Whether to hide tags that overflow the parent width when the total width of the tag group exceeds it|[Hide Overflowing Tags](demo#hide-tags)|
|beforeDelete|`(tag?: string)=>boolean\|Promise<boolean>\|Observable<boolean>`|--|Optional. Callback before deletion|
|maxWidth|`string`|--|Optional. Uniformly sets the maximum width of each tag. If a single tag has its own maxWidth property, it overrides the global setting||
|popConfig|`DTagsPopConfig`|{ popoverStyle: { backgroundColor: 'var(--devui-base-bg)' } }|Optional. Popover tooltip configuration|[Hide Overflowing Tags](demo#hide-tags)|

### d-tags Events

|Event Name|Type|Description|
|---|---|---|---|
|tagDelete|`EventEmitter<{ tag: tag, index: index, event: event }>`|Event triggered when a tag is deleted|[Tag Group](demo#tags-group)|
|checkedChange|`EventEmitter<{ tag: tag, index: index, checked: event }>`|Event triggered when the checked state of a tag changes||

## Interfaces & Type Definitions

```typescript
const tagColors = [
  "blue",
  "green",
  "yellow",
  "orange",
  "red",
  "sky",
  "lime",
  "magenta",
  "purple",
  "blue-w98",
  "aqua-w98",
  "olivine-w98",
  "green-w98",
  "yellow-w98",
  "orange-w98",
  "red-w98",
  "pink-w98",
  "purple-w98",
] as const;
export type ITagColor = (typeof tagColors)[number];
export type ITagSize = "md" | "lg";
export type ITagMode = "default" | "checkable" | "closeable" | "both";
export type ITagVariant = "default" | "outline" | "filled";
export const isTagColor = (color: any): color is ITagColor =>
  tagColors.includes(color);
export type ITagPositionType =
  | "left"
  | "right"
  | "top"
  | "bottom"
  | "bottom-left"
  | "bottom-right"
  | "top-left"
  | "top-right"
  | "left-top"
  | "left-bottom"
  | "right-top"
  | "right-bottom";
export interface DTagsPopConfig {
  position?: ITagPositionType | ITagPositionType[];
  popMaxWidth?: number;
  popoverStyle?: { [klass: string]: any };
  showAnimation?: boolean;
  zIndex?: number;
}
```
