# How to Use

Import in your module:

```ts
import { TextareaModule } from "@avenueui/ng-devui/textarea";
```

```html
<textarea
  dTextarea
  placeholder="Please Enter"
  [disabled]="false"
  [error]="true"
></textarea>
<textarea
  dTextarea
  placeholder="Please Enter"
  resize="both"
></textarea>
<d-textarea-max-length
  [autoHeight]="true"
  placeholder="Please Enter"
  maxLength="80"
  maxHeight="300px"
  maxWidth="80%"
></d-textarea-max-length>
```

## dTextarea

### dTextarea Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|error|`boolean`|false|Optional. Whether an input error occurs in the text box|[Basic Usage](demo#basic-usage)||
|maxLengthBlocker|`boolean`|false|Optional. Can be enabled when the Chinese symbols entered in the text box exceed the maxLength limit|||
|~~maxLengthCounter~~|`boolean`|false|Optional. Length statistics of the content entered in the text box|[Monitor Input and Max Character Count](demo#count)||
|resize|`none \|vertical \|horizontal \|both \|inherit`|none|Optional. Whether the text box is resizable. Options: not resizable, adjust horizontally, adjust vertically, free adjustment, inherit by default|[Resize](demo#resize)||
|showGlowStyle|`boolean`|true|Optional. Whether to display the hover glow effect||✔|
|styleType|`'default' \|'gray'`|'default'|Optional. 'default' is the default style with a bordered white background, 'gray' is the borderless style with a gray background||✔|

## dTextareaMaxLength

### dTextareaMaxLength Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|disabled|`boolean`|false|Optional. Whether the text box is disabled|||
|error|`boolean`|false|Optional. Whether an input error occurs in the text box|||
|maxWidth|`string`|--|Optional. Maximum width of the text box|[Monitor Input and Max Character Count](demo#count)||
|maxHeight|`string`|--|Optional. Maximum height of the text box|[Monitor Input and Max Character Count](demo#count)||
|maxLength|`number`|--|Optional. Maximum length that can be entered in the text box|[Monitor Input and Max Character Count](demo#count)||
|maxLengthBlocker|`boolean`|false|Optional. Can be enabled when the Chinese symbols entered in the text box exceed the maxLength limit|||
|placeholder|`string`|--|Optional. Placeholder of the text box|[Monitor Input and Max Character Count](demo#count)||
|rows|`number`|3|Optional. Number of rows of the text box|||
|resize|`none \|vertical \|horizontal \|both \|inherit`|none|Optional. Whether the text box is resizable. Options: not resizable, adjust horizontally, adjust vertically, free adjustment, inherit by default|[Monitor Input and Max Character Count](demo#count)||
|showGlowStyle|`boolean`|true|Optional. Whether to display the hover glow effect||✔|
|styleType|`'default' \|'gray'`|'default'|Optional. 'default' is the default style with a bordered white background, 'gray' is the borderless style with a gray background||✔|
