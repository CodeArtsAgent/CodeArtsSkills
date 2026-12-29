# How to Use

Import it in the module:

```ts
import { CardModule } from "@avenueui/ng-devui/card";
```

```html
<d-card>
  <d-card-header>
    <d-avatar dCardAvatar [name]="'DevUI'"></d-avatar>
    <d-card-title>DEVUI Course</d-card-title>
    <d-card-subtitle
      ><i class="icon-company-member card-icon"></i
      ><span>DevUI</span></d-card-subtitle
    >
  </d-card-header>
  <d-card-content>
    DEVUI is a free open-source and common solution for the front end of
    enterprise mid- and back-end products. Its design values are based on...
  </d-card-content>
  <d-card-actions [align]="'start'">
    <div>
      <i class="icon-like card-icon"></i><span>12</span>
    </div>
    <div>
      <i class="icon-star-o card-icon"></i><span>8</span>
    </div>
    <div>
      <i class="icon-message card-icon"></i><span>8</span>
    </div>
  </d-card-actions>
</d-card>
```

## d-card

### d-card Sections

|Tag|Description|
|---|---|
|d-card-header|The title area, used as an overview. It usually contains elements such as the title `d-card-title`, the subtitle `d-card-subtitle`, and the avatar `dAvatar`|
|[dCardMeta]|The media information area, which can hold various media, including images, graphics, and videos.|
|d-card-content|The auxiliary information area, which analyzes and supports the title and can contain a summary or description.|
|d-card-actions|The decision area, which can contain operation text or operation icons.|

### d-card Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|interactive|`boolean`|--|Optional. Whether the card is interactive|[Interactive Card](demo#card-interactive-usage)||

### d-card-header Sections

|Tag|Description|
|---|---|
|d-card-title|The main content description of the card, generally defined as the card name|
|[dCardAvatar]|The avatar area, used for displaying avatars and other images|
|d-card-subtitle|A supplement to the title, which can contain information such as tags|

### d-card-actions Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|align|`'start' \|'end' \|'spaceBetween'`|'start'|Optional. The alignment of the operation area, corresponding to start alignment, end alignment, and stretch alignment respectively|[Basic Usage](demo#card-basic)|
