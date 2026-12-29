# Progress Progress Bar

Progress bar.

## Basic Usage

  Basic progress and text configuration.

```vue
<template>
  <div>
    <d-progress :percentage="80" percentage-text="80%"></d-progress>
  </div>
  <div>
    <d-progress :percentage="30" percentage-text="30%" bar-bg-color="#50D4AB" height="30px"></d-progress>
  </div>
</template>
```

### d-progress Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|percentage|`number`|0|Optional. The maximum value of the progress bar is 100|
|percentage-text|`string`|--|Optional. Text description of the current value of the progress bar, e.g. '30%' \|'4/5'|
|bar-bg-color|`string`|#5170ff|Optional. Color of the progress bar. Defaults to sky blue|
|height|`string`|20px|Optional. Height of the progress bar. Defaults to 20px|
|is-circle|`boolean`|false|Optional. Whether the progress bar is displayed as a circle|
|stroke-width|`number`|6|Optional. Sets the width of the circular progress bar, in percent of the progress bar to the canvas width|
|show-content|`boolean`|true|Optional. Sets whether to show content inside the circular progress bar|
|status|`ProgressStatusType`|-|Optional. Sets the status of the progress bar|

### d-progress Types

```ts
// Success, warning, exception
type ProgressStatusType = 'success' | 'warning' | 'exception';
```
