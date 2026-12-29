# How to Use

Import it in your module:

```ts
import { ImagePreviewModule } from "@avenueui/ng-devui/image-preview";
```

```html
<div dImagePreview>
  <img
    *ngFor="let item of images"
    [attr.src]="item | safe : 'url'"
    style="max-width: 800px; -webkit-user-drag: none"
  />
</div>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-image-preview-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  images = ["/components/assets/image1.png", "/components/assets/image2.png"];
}
```

## dImagePreview

### dImagePreview Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|customSub|`Subject<HTMLElement>`|--|Optional, opens the preview when customsub emits next|[Custom Opening of the Preview Window](demo#custom-usage)|
|disableDefault|`boolean`|false|Optional, disables the default click-to-preview behavior|[Custom Opening of the Preview Window](demo#custom-usage)|
|zIndex|`number`|1050|Optional, sets the z-index of the image during preview|[Setting zIndex](demo#z-index-usage)|
|backDropZIndex|`number`|1040|Optional, sets the z-index of the image backdrop during preview|[Setting zIndex](demo#z-index-usage)|
|toolbar|`IImagePreviewToolbar`|--|Optional, sets whether the toolbar buttons are displayed|[Custom Opening of the Preview Window](demo#custom-usage)|

## Interfaces & Type Definitions

```javascript
export interface IImagePreviewToolbar {
  zoomIn?: boolean;
  zoomOut?: boolean;
  rotate?: boolean;
  prev?: boolean;
  next?: boolean;
  index?: boolean;
  scaleBest?: boolean;
  scaleOriginal?: boolean;
  originnalImage?: boolean;
  download?: boolean;
}
```
