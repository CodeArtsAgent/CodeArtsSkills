<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Upload

File upload component.

## Basic Usage

By default, files are uploaded automatically after being selected. Upload parameters can be configured via `upload-options`; when the upload succeeds, the `on-success` hook is triggered, and when the upload fails, the `on-error` hook is triggered.

```vue
<template>
  <d-upload accept=".png" :upload-options="uploadOptions" :on-success="onSuccess" :on-error="onError" />
</template>

<script setup>
const uploadOptions = {
  uri: 'https://api.example.invalid/upload',
};
const onSuccess = e => {
  console.log('upload success', e);
};
const onError = e => {
  console.log('upload error', e);
};
</script>
```

### Upload Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|accept|`string`|-|Optional, specifies the file types that can be submitted via file upload, e.g. `accept: '.xls,.xlsx,.png'`|
|before-upload|`boolean Promise<boolean>`|-|Optional, callback before upload; returns `true` or `false` to control whether the file is uploaded; the parameters are the file information and the upload configuration|
|disabled|`boolean`|false|Optional, whether to disable the upload component|
|droppable|`boolean`|false|Optional, whether drag-and-drop is supported|
|multiple|`boolean`|false|Optional, whether selecting multiple files is supported|
|upload-options|[IUploadOptions](#iuploadoptions)|-|Optional, upload configuration
|uploaded-files|`Array<File>`|-|Optional, the list of files to be echoed|
|on-success|`function([{file, response}])`|-|Optional, hook called when a file is uploaded successfully|
|on-error|`function({file, response})`|-|Optional, hook called when a file upload fails|
|on-exceed|`function(files, uploadFiles)`|-|Optional, hook called when the number of uploaded files exceeds the limit|
|on-change|`function(files, uploadFiles)`|-|Optional, hook called when the file state changes; it is called when a file is added, uploaded successfully, or fails to upload|
|on-progress|`function(files, uploadFiles)`|-|Optional, hook called during file upload|
|on-preview|`function(file)`|-|Optional, hook called when a file in the file list is clicked|
|limit|`number`|-|Optional, the maximum number of files allowed to be uploaded|
|auto-upload|`boolean`|true|Optional, whether to upload immediately after files are selected|
|http-request|`function(files)`|-|Optional, overrides the default upload behavior; files is the list of selected file objects|-|
|allow-repeat-upload `2.45.0`|`boolean`|false|Optional, whether already-uploaded files can be uploaded repeatedly; by default only files in the not-yet-uploaded state are selected for upload||
|before-delete `2.45.0`|`(file: FileUploader, done: () => void) => void`|--|Optional, hook function called before deletion; execute the `done` function when deletion should proceed|

### Upload Events

|Event Name|Type|Description|
|:---|:---|:---|:---|
|delete-uploaded-file|`(v: string) => void`|Callback for deleting an uploaded file; returns the path information of the deleted file|
|delete-selected-file|`(file: File) => void`|Deletes a selected file; returns the information of the deleted file||
|file-drop|`(v: any) => void`|When drag-and-drop upload is supported, callback for the currently dragged file list;<br>for single-file upload, returns the first file by default|
|file-over|`(v: boolean) => void`|When drag-and-drop upload is supported, event triggered when a file moves over the droppable area;<br>returns `false` when the draggable element leaves the drop target,<br>and returns `true` when the element is being dragged over the drop target|
|file-select|`(v: File) => void`|Callback after a file is selected; returns the information of the selected file|

### Upload Methods

|Method Name|Type|Description|
|:---|:---|:---|:---|
|submit||Used to manually upload the selected files|
|clearFiles||Used to clear the list of uploaded and selected files (not supported when called inside before-upload)|
|clearFile|`Function(file: File)`|Used to clear a single uploaded and selected file (not supported when called inside before-upload)||
|getFileUploader `2.45.0`|`(file: File) => FileUploader`|Used to get the `uploader` instance corresponding to the file, to modify the file upload state, progress, and other information|

### Upload Slots

|Slot Name|Default|Description|
|:---|:---|:---|:---|
|default|--|Custom default content|
|uploaded-files|--|Optional, used to create a custom template for the uploaded file list; the parameter is `{uploadedFiles, deleteFile}`|

### Upload Type Definitions

#### IUploadOptions

```ts
export class IUploadOptions {
  // Upload API address
  uri: string;
  // HTTP request method
  method?: string;
  // Upload file size limit
  maximumSize?: number;
  // Custom request headers
  headers?: { [key: string]: any };
  // Authentication token
  authToken?: string;
  // Authentication token header key
  authTokenHeader?: string;
  // Additional custom upload parameters
  additionalParameter?: { [key: string]: any };
  // Upload file field name, defaults to file
  fileFieldName?: string;
  // Multi-file upload; whether to check for duplicate file names; if set to true, duplicate-named files will not be overwritten, otherwise they will be overwritten on upload
  checkSameName?: boolean;
  // Indicates whether to use credentials such as cookies, authorization headers, or TLS client certificates to create a cross-site Access-Control request
  withCredentials?: boolean;
  //  Manually set the response data type
  responseType?: 'arraybuffer' | 'blob' | 'json' | 'text';
  // Custom type validation method; returns true to pass, returns false to show a type mismatch prompt
  checkFileType?: (file: any) => Boolean;
}
```

#### FileUploader

```ts
interface FileUploader {
  file: File; // File object
  status: UploadStatus; // Upload status
  percentage: number; // Upload progress
}
```

#### UploadStatus

```ts
enum UploadStatus {
  preLoad = 'preLoad', // Selected, not uploaded
  uploading = 'uploading', // Uploading
  uploaded = 'uploaded', // Upload succeeded
  failed = 'failed', // Upload failed
}
```
