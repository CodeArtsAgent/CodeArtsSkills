# Alert

Displays warning messages to inform users of information that needs their attention.

#### How to Use



## Basic Usage

There are four styles: success, danger, warning, and info.



```vue
<template>
  <div>
    <d-alert type="success" :closeable="false">success</d-alert>
    <d-alert type="danger" :closeable="false">danger</d-alert>
    <d-alert type="warning" :closeable="false">warning</d-alert>
    <d-alert type="info" :closeable="false">info</d-alert>
    <d-alert type="simple" :closeable="false">simple</d-alert>
  </div>
</template>
```



### Alert Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|type|[AlertType](#alerttype)|'info'|Required. Specifies the style of the warning alert.|
|css-class|`string`|--|Optional. Custom class name.|
|closeable|`boolean`|true|Optional. Whether to show the close button by default.|
|dismiss-time|`number`|--|Optional. Delay before the alert closes automatically (`ms`).|
|show-icon|`boolean`|true|Optional. Whether to show the type icon.|
|center|`boolean`|false|Optional. Whether to center the text.|
|autoplay-speed|`number`|3000|Optional. Used with carousel; controls the carousel switching speed.|

### Alert Events

|Event|Type|Description|
|:---|:---|:---|
|close|`(event?: MouseEvent) => void`|Optional. Callback triggered when the alert is closed.|
|active-index-change `2.43.0`|`(e: number) => void`|Optional. Event triggered when the carousel switches; the parameter is the index of the currently displayed item.|

### Alert Slots

|Slot|Description|
|:---|:---|
|default|Optional. Content.|
|operation|Optional. Custom content for the operation area on the right side of the alert.|
|typeIcon `2.42.0`|Optional. Custom type icon.|

### Alert Type Definitions

#### AlertType

The default value is 'info'. Specifies the type of the alert warning message.

```ts
type AlertType = 'success' | 'danger' | 'warning' | 'info' | 'simple' | 'bulletin';
```
