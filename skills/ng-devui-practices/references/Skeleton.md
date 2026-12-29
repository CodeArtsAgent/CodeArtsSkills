# How to Use

Import in your module:

```ts
import { SkeletonModule } from "@avenueui/ng-devui/skeleton";
```

```html
<d-skeleton></d-skeleton>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {}
```

## d-skeleton

### d-skeleton Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|active|`boolean`|false|Optional. Whether the skeleton displays an animation|[Animation](demo#active-usage)|
|show|`boolean`|true|Optional. Whether to display the skeleton, commonly used in scenarios that require dynamic loading|[Dynamic Loading](demo#dynamic-usag)|
|title|[`SkeletonTitle`](#SkeletonType)\|`number`|true|Optional. Whether to display the title and the related title configuration|[Basic Usage](demo#basic-usage)|
|avatar|[`SkeletonTitle`](#SkeletonType)\|`number`|true|Optional. Whether to display the avatar and the related avatar configuration|[Avatar Display](demo#avatar-usage)|
|paragraph|[`SkeletonParagraph`](#SkeletonType)\|`number`|true|Optional. Whether to display the paragraph and the related paragraph configuration|[Basic Usage](demo#basic-usage)|

## Interfaces & Type Definitions

### SkeletonType

```ts
export type SkeletonParagraphWidth = number | string | Array<number | string>;
export type SkeletonAvatarShape = "square" | "circle";
export type SkeletonAvatarSize = SkeletonInputSize | number;
export type SkeletonInputSize = "lg" | "sm" | "md";

export interface SkeletonAvatar {
  size?: SkeletonAvatarSize;
  shape?: SkeletonAvatarShape;
}

export interface SkeletonTitle {
  width?: number | string;
}

export interface SkeletonParagraph {
  rows?: number;
  width?: SkeletonParagraphWidth;
}
```
