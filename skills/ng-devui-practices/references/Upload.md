# How to Use

Import in your module:

```ts
import { UploadModule } from "@avenueui/ng-devui/upload";
```

```html
<d-single-upload
  #singleUpload
  [fileOptions]="fileOptions"
  [uploadedFiles]="uploadedFiles"
  [uploadOptions]="uploadOptions"
  [filePath]="'name'"
  [beforeUpload]="beforeUpload"
  [dynamicUploadOptionsFn]="dynamicUploadOptionsFn"
  (successEvent)="onSuccess($event)"
  (errorEvent)="onError($event)"
  (deleteUploadedFileEvent)="deleteUploadedFile($event)"
></d-single-upload>
<d-multiple-upload
  #multipleupload
  [fileOptions]="fileOptions2"
  [uploadedFiles]="uploadedFiles2"
  [uploadOptions]="uploadOptions2"
  [filePath]="'name'"
  [showTip]="true"
  (fileSelect)="fileSelect($event)"
  (successEvent)="onSuccess($event)"
  (errorEvent)="onError($event)"
  (deleteUploadedFileEvent)="deleteUploadedFile($event)"
></d-multiple-upload>
```

```typescript
/* Note that you need to import { HttpClientModule  } from '@angular/common/http'; in the NgModule used */
import { DOCUMENT } from "@angular/common";
import { HttpClient } from "@angular/common/http";
import { Component, Inject, OnInit, ViewChild } from "@angular/core";
import {
  IFileOptions,
  IUploadOptions,
  SingleUploadComponent,
} from "@avenueui/ng-devui/upload";
import { Observable } from "rxjs";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent implements OnInit {
  @ViewChild("singleUploadDrag", { static: true })
  singleUploadDrag: SingleUploadComponent;
  public beforeUploadFn: (
    file: any
  ) => boolean | Observable<boolean> | Promise<boolean>;
  additionalParameter = {
    name: "tom",
    age: 11,
  };
  additionalParameter2 = {
    name: "tom",
    age: 11,
  };
  /* accept all file types */
  fileOptions: IFileOptions = {
    multiple: false,
  };
  fileOptions2: IFileOptions = {
    multiple: false,
    accept: ".png,.zip",
  };
  uploadedFiles: Array<Object> = [];
  uploadedFiles2: Array<Object> = [];
  uploadOptions: IUploadOptions = {
    uri: "/upload",
    headers: {},
    additionalParameter: this.additionalParameter,
    maximumSize: 0.5,
    method: "POST",
    fileFieldName: "dFile",
    withCredentials: true,
    responseType: "json",
  };
  uploadOptions2: IUploadOptions = {
    uri: "/upload",
    method: "post",
    additionalParameter: this.additionalParameter2,
    maximumSize: 0.5,
    maximumCount: 3,
    checkSameName: true,
  };
  selectedFiles: any;

  constructor(private http: HttpClient, @Inject(DOCUMENT) private doc: any) {
    this.beforeUploadFn = this.beforeUpload.bind(this);
  }

  ngOnInit() {
    this.doc.getElementById("fileInput").addEventListener("change", (event) => {
      this.selectedFiles = (event.target as HTMLInputElement).files;
    });
  }

  dynamicUploadOptionsFn(file, options) {
    let uploadOptions = options;
    if (file.type === "application/pdf") {
      uploadOptions = {
        uri: "/upload",
        headers: {},
        additionalParameter: this.additionalParameter,
        maximumSize: 50,
        method: "POST",
        fileFieldName: "dFile",
        withCredentials: true,
        responseType: "json",
      };
    }
    return uploadOptions;
  }

  onSuccess(result) {
    console.log(result);
  }

  beforeUpload(file) {
    /* this points to SingleUploadComponent */
    console.log(this);
    console.log(file);
    return true;
  }

  onError(error) {
    console.log(error);
  }

  deleteUploadedFile(filePath: string) {
    this.http.delete(`/files/${filePath}`).subscribe(() => {
      console.log(`delete ${filePath}`);
    });
    setTimeout(() => {
      console.log(this.selectedFiles);
    });
  }

  fileSelect(files) {
    console.log(files);
    console.log(this.selectedFiles);
  }
}
```

## d-single-upload

### d-single-upload Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|fileOptions|[`IFileOptions`](#ifileoptions)|--|Required. Configuration of files to be uploaded|[Basic Usage](demo#basic-usage)|
|filePath|`string`|--|Required. File path|[Basic Usage](demo#basic-usage)|
|uploadOptions|[`IUploadOptions`](#iuploadoptions)|--|Required. Upload configuration|[Basic Usage](demo#basic-usage)|
|autoUpload|`boolean`|false|Optional. Whether to upload automatically|[Basic Usage](demo#basic-usage)|
|placeholderText|`string`|'Select File'|Optional. Placeholder text in the upload input box|[Basic Usage](demo#basic-usage)|
|preloadFilesRef|`TemplateRef<any>`|--|Optional. Used to create a custom template for the list of selected files|[Customization](demo#custom)|
|uploadText|`string`|'Upload'|Optional. Text of the upload button|[Basic Usage](demo#basic-usage)|
|uploadedFiles|`Array<Object>`|[]|Optional. Gets the list of uploaded files|[Basic Usage](demo#basic-usage)|
|uploadedFilesRef|`TemplateRef<any>`|--|Optional. Used to create a custom template for the list of uploaded files|[Customization](demo#custom)|
|withoutBtn|`boolean`|false|Optional. Whether to omit the button|[Basic Usage](demo#basic-usage)|
|enableDrop|`boolean`|false|Optional. Whether to support dragging|[Basic Usage](demo#basic-usage)|
|beforeUpload|`boolean \|Promise<boolean> \|Observable<boolean>`|--|Optional. Callback before upload. Control whether the file is uploaded by returning `true` or `false`. Parameters are the file information and the upload configuration|[Basic Usage](demo#basic-usage)|
|dynamicUploadOptionsFn|[`IUploadOptions`](#iuploadoptions)|--|Dynamically sets custom upload parameters for files. Parameters are the currently selected file and the value of `uploadOptions`|[Basic Usage](demo#basic-usage)|
|disabled|`boolean`|false|Optional. Whether to disable the upload component|[Basic Usage](demo#basic-usage)|
|showTip|`boolean`|false|Optional. Whether to display upload tip information|[Auto Upload](demo#auto-upload)|
|showGlowStyle|`boolean`|true|Optional. Whether to display the hover glow effect|

### d-single-upload Events

|Parameter|Type|Description|
|---|---|---|
|fileOver|`EventEmitter<boolean>`|When drag-and-drop upload is supported, triggered when a file moves into the droppable area. Returns `false` when a draggable element leaves the drop target and `true` when an element is being dragged over the drop target|[Basic Usage](demo#basic-usage)|
|fileDrop|`EventEmitter<any>`|When drag-and-drop upload is supported, callback for the currently dragged file list. Single file upload returns the first file by default|[Basic Usage](demo#basic-usage)|
|successEvent|`EventEmitter<Array<{file: File; response: any}>>`|Callback when upload succeeds; returns the file and the xhr response information|[Basic Usage](demo#basic-usage)|
|errorEvent|`EventEmitter<{ file: File; response: any}>`|Callback when an upload error occurs; returns the upload failure error information|[Basic Usage](demo#basic-usage)|
|errorChunkEvent|`EventEmitter<{ file: File; response: any }>`|Callback when a chunked upload error occurs; returns the upload failure error information|[Chunked Upload](demo#upload-slice)|
|deleteUploadedFileEvent|`EventEmitter<string>`|Callback for deleting an uploaded file; returns the path information of the deleted file|[Basic Usage](demo#basic-usage)|
|fileSelect|`EventEmitter<File>`|Callback after a file is selected; returns the selected file information|[Basic Usage](demo#basic-usage)|

## d-multiple-upload

### d-multiple-upload Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|fileOptions|[`IFileOptions`](#ifileoptions)|--|Required. Configuration of files to be uploaded|[Multiple File Upload](demo#multi-files)|
|filePath|`string`|--|Required. File path|[Multiple File Upload](demo#multi-files)|
|uploadOptions|[`IUploadOptions`](#iuploadoptions)|--|Required. Upload configuration|[Multiple File Upload](demo#multi-files)|
|autoUpload|`boolean`|false|Optional. Whether to upload automatically|[Auto Upload](demo#auto-upload)|
|placeholderText|`string`|'Select multiple files'|Optional. Placeholder text in the upload input box|[Basic Usage](demo#basic-usage)|
|preloadFilesRef|`TemplateRef<any>`|--|Optional. Used to create a custom template for the list of selected files|[Customization](demo#custom)|
|uploadText|`string`|'Upload'|Optional. Text of the upload button|[Basic Usage](demo#basic-usage)|
|uploadedFiles|`Array<Object>`|[]|Optional. Gets the list of uploaded files|[Multiple File Upload](demo#multi-files)|
|uploadedFilesRef|`TemplateRef<any>`|--|Optional. Used to create a custom template for the list of uploaded files|[Customization](demo#custom)|
|withoutBtn|`boolean`|false|Optional. Whether to omit the button|[Customization](demo#custom)|
|enableDrop|`boolean`|false|Optional. Whether to support dragging|[Multiple File Upload](demo#multi-files)|
|beforeUpload|`boolean \|Promise<boolean> \|Observable<boolean>`|--|Callback before upload. Control whether the file is uploaded by returning `true` or `false`. Parameters are the file information and the upload configuration|[Dynamic Upload Parameters](demo#dynamic-upload-options)|
|setCustomUploadOptions|[`IUploadOptions`](#iuploadoptions)|--|Sets custom upload parameters for each file. Parameters are the currently selected file and the value of `uploadOptions`|[Customization](demo#custom)|
|oneTimeUpload|`boolean`|false|Optional. Whether to call the API only once to upload all files|[Multiple File Upload](demo#multi-files)|
|disabled|`boolean`|false|Optional. Whether to disable the upload component|[Multiple File Upload](demo#multi-files)|
|showTip|`boolean`|false|Optional. Whether to display upload tip information|[Multiple File Upload](demo#multi-files)|

### d-multiple-upload Events

|Parameter|Type|Description|
|---|---|---|
|fileOver|`EventEmitter<boolean>`|When drag-and-drop upload is supported, triggered when a file moves into the droppable area. Returns `false` when a draggable element leaves the drop target and `true` when an element is being dragged over the drop target|[Multiple File Upload](demo#multi-files)|
|fileDrop|`EventEmitter<any>`|When drag-and-drop upload is supported, callback for the currently dragged file list. Single file upload returns the first file by default|[Multiple File Upload](demo#multi-files)|
|successEvent|`EventEmitter<Array<{file: File; response: any}>>`|Callback when upload succeeds; returns the file and the xhr response information|[Multiple File Upload](demo#multi-files)|
|errorEvent|`EventEmitter<Array<{file: File; response: any}>>`|Callback when an upload error occurs; returns the upload failure error information|[Multiple File Upload](demo#multi-files)|
|errorChunkEvent|`EventEmitter<{ file: File; response: any }>`|Callback when a chunked upload error occurs; returns the upload failure error information|[Chunked Upload](demo#upload-slice)|
|deleteUploadedFileEvent|`EventEmitter<string>`|Callback for deleting an uploaded file; returns the path information of the deleted file|[Multiple File Upload](demo#multi-files)|
|fileSelect|`EventEmitter<File>`|Callback after a file is selected; returns the selected file information|[Multiple File Upload](demo#multi-files)|

## dUpload

### dUpload Directive

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|fileOptions|[`IFileOptions`](#ifileoptions)|--|Required. Configuration of files to be uploaded|[Upload in Any Area](demo#customize-area-upload)|
|uploadOptions|[`IUploadOptions`](#iuploadoptions)|--|Required. Upload configuration|[Upload in Any Area](demo#customize-area-upload)|
|uploadedFiles|`Array<Object>`|[]|Optional. Gets the list of uploaded files|[Upload in Any Area](demo#customize-area-upload)|
|fileUploaders|`Array<Object>`|[]|Optional. Gets the list of selected files|[Upload in Any Area](demo#customize-area-upload)|
|enableDrop|`boolean`|false|Optional. Whether to support dragging|[Upload in Any Area](demo#customize-area-upload)|
|dynamicUploadOptionsFn|[`IUploadOptions`](#iuploadoptions)|--|Dynamically sets custom upload parameters for files. Parameters are the currently selected file and the value of `uploadOptions`|[Upload in Any Area](demo#customize-area-upload)|
|beforeUpload|`boolean \|Promise<boolean> \|Observable<boolean>`|--|Optional. Callback before upload. Control whether the file is uploaded by returning `true` or `false`. Parameters are the file information and the upload configuration|

### dUpload Events

|Parameter|Type|Description|
|---|---|---|
|fileOver|`EventEmitter<boolean>`|When drag-and-drop upload is supported, triggered when a file moves into the droppable area. Returns `false` when a draggable element leaves the drop target and `true` when an element is being dragged over the drop target|[Upload in Any Area](demo#customize-area-upload)|
|fileDrop|`EventEmitter<any>`|When drag-and-drop upload is supported, callback for the currently dragged file list. Single file upload returns the first file by default|[Upload in Any Area](demo#customize-area-upload)|
|successEvent|`EventEmitter<Array<{file: File; response: any}>>`|Callback when upload succeeds; returns the file and the xhr response information|[Upload in Any Area](demo#customize-area-upload)|
|errorEvent|`EventEmitter<{file: File; response: any}>`|Callback when an upload error occurs; returns the upload failure error information|[Upload in Any Area](demo#customize-area-upload)|
|alertMsgEvent|`EventEmitter<Message[]>`|Callback when the uploaded file does not comply with the upload configuration uploadOptions; returns the error tip information|[Upload in Any Area](demo#customize-area-upload)|
|fileSelect|`EventEmitter<File>`|Callback after a file is selected; returns the selected file information|[Upload in Any Area](demo#customize-area-upload)|

### preloadFilesRef Template Parameters

```xml
<ng-template
  let-fileUploaders="fileUploaders"
  let-UploadStatus="UploadStatus"
  let-deleteFile="deleteFile">
</ng-template>
```

Each value represents:

`fileUploaders`: An array of FileUploader type. FileUploader contains the send() and cancel() methods

`UploadStatus`: Upload status. Four states exist: preLoad, uploading, uploaded, failed

`deleteFile`: Passes the uploaded file to be deleted

### uploadedFilesRef Template Parameters

```xml
<ng-template
  let-uploadedFiles="uploadedFiles"
  let-filePath="filePath"
  let-deleteFile="deleteFile">
</ng-template>
```

Each value represents:

`uploadedFiles`: List of uploaded files

`filePath`: File path

`deleteFile`: Passes the uploaded file to be deleted

## Interfaces & Type Definitions

### IUploadOptions

```ts
export class IUploadOptions {
  // Whether to enable chunked upload (single file). Disabled by default
  isChunked?: boolean;
  // Chunk size (single file). Default chunk size is 20 MB.
  chunkSize?: number;
  // Upload API address
  uri: string;
  // HTTP request method
  method?: string;
  // Upload file size limit
  maximumSize?: number;
  // Limit on the number of uploaded files, available for multiple file upload
  maximumCount?: number;
  // Custom request headers
  headers?: { [key: string]: any };
  // Authentication token
  authToken?: string;
  // Authentication token header identifier
  authTokenHeader?: string;
  // Additional custom upload parameters
  additionalParameter?: { [key: string]: any };
  // Name of the uploaded file field. Defaults to file
  fileFieldName?: string;
  // For multiple file upload, whether to check for duplicate file names. When set to true, duplicate-named files will not be overwritten; otherwise they will be overwritten
  checkSameName?: boolean;
  // Indicates whether to use credentials such as cookies, authorization headers, or TLS client certificates to create a cross-site Access-Control request
  withCredentials?: boolean;
  //  Manually set the response data type
  responseType?: "arraybuffer" | "blob" | "json" | "text";
}
```

### IFileOptions

```ts
export class IFileOptions {
  // Specifies the file types that can be submitted through file upload, e.g. accept: '.xls,.xlsx,.pages,.mp3,.png'
  accept?: string;
  // The input field can select multiple values
  multiple?: boolean;
  // Whether to allow users to select a file directory rather than files
  webkitdirectory?: boolean;
}
```
