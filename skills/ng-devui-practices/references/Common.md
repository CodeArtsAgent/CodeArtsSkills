# How to Use

Import it in the module:

```ts
import { DCommonModule } from '@avenueui/ng-devui/common';
```

If you need to use dLazyLoad, import:

```ts
import { LazyLoadModule } from '@avenueui/ng-devui/utils';
```

If you need to use HelperUtils, import:

```ts
import { HelperUtils } from '@avenueui/ng-devui';
```

If you need to use AutoDestroy and autoDestroyPipe, import:

```ts
import { AutoDestroy, autoDestroyPipe } from '@avenueui/ng-devui/common';
```

```html
<!-- To be completed -->
```

```typescript
// To be completed
```

```css
/* To be completed */
```

## dLazyLoad

### dLazyLoad Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|enableLazyLoad|`boolean`|false|Optional. Whether to use lazy loading|[Lazy Load Directive](demo#lazy-load)|
|target|`HTMLElement`|Host|Optional. The target for scroll listening.|[Lazy Load Directive](demo#lazy-load)|
|direction|`vertical \|horizontal`|'vertical'|Optional. The lazy load scroll direction.||

### dLazyLoad Events

|Parameter|Type|Description|
|---|---|---|
|loadMore|`EventEmitter< HTMLElement >`|Required. The event triggered in response to lazy loading|[Lazy Load Directive](demo#lazy-load)|

## dAutoFocus

Auto focus.

## dDatePipe

Parses dates. Since the date pipe built into angular has some compatibility issues in IE, this component library provides a pipe based on date-fns to offer the greatest compatibility.

The formatting is slightly different from angular's built-in format. The related formats are as follows:

<table>
  <thead>
    <tr>
      <th>Unit</th>
      <th>Token</th>
      <th>Result examples</th>
      <th>Demo link</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td rowspan="4">Year</td>
      <td>y</td>
      <td>2, 20, 201, 2017, 20173</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td>yy</td>
      <td>02, 20, 01, 17, 73</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td>yyy</td>
      <td>002, 020, 201, 2017, 20173</td>
      <td></td>
    </tr>
    <tr>
      <td>yyyy</td>
      <td>0002, 0020, 0201, 2017, 20173</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td rowspan="5">Month</td>
      <td>M</td>
      <td>1, 2, ..., 12</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td>MM</td>
      <td>01, 02, ..., 12</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td>MMM</td>
      <td>Jan, Feb, ..., Dec</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td>MMMM</td>
      <td>January, February, ..., December</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td>MMMMM</td>
      <td>J, F, ..., D</td>
      <td></td>
    </tr>
    <tr>
      <td rowspan="5">Month standalone</td>
      <td>L</td>
      <td>9, 12</td>
      <td></td>
    </tr>
    <tr>
      <td>LL</td>
      <td>09, 12</td>
      <td></td>
    </tr>
    <tr>
      <td>LLL</td>
      <td>Sep</td>
      <td></td>
    </tr>
    <tr>
      <td>LLLL</td>
      <td>September</td>
      <td></td>
    </tr>
    <tr>
      <td>LLLLL</td>
      <td>S</td>
      <td></td>
    </tr>
    <tr>
      <td rowspan="2">Week of year</td>
      <td>w</td>
      <td>1... 53</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td>ww</td>
      <td>01... 53</td>
      <td></td>
    </tr>
    <tr>
      <td>Week of month</td>
      <td>W</td>
      <td>1... 5</td>
      <td></td>
    </tr>
    <tr>
      <td rowspan="2">Day of month</td>
      <td>d</td>
      <td>1, 2, ..., 31</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td>dd</td>
      <td>01, 02, ..., 31</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td rowspan="4">Week day</td>
      <td>E, EE &amp; EEE</td>
      <td>Tue</td>
      <td></td>
    </tr>
    <tr>
      <td>EEEE</td>
      <td>Tuesday</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td>EEEEE</td>
      <td>T</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td>EEEEEE</td>
      <td>Tu</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td rowspan="2">AM/PM</td>
      <td>a</td>
      <td>am, pm</td>
      <td></td>
    </tr>
    <tr>
      <td>aa</td>
      <td>a.m., p.m.</td>
      <td></td>
    </tr>
    <tr>
      <td rowspan="4">Hour</td>
      <td>H</td>
      <td>0, 1, ... 23</td>
      <td></td>
    </tr>
    <tr>
      <td>mm</td>
      <td>00, 01, ..., 59</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td rowspan="2">Second</td>
      <td>s</td>
      <td>0, 1, ..., 59</td>
      <td></td>
    </tr>
    <tr>
      <td>ss</td>
      <td>00, 01, ..., 59</td>
      <td><a href="/components/zh-cn/common/demo#date-pipe">Date Parser</a></td>
    </tr>
    <tr>
      <td>1/10 of second</td>
      <td>S</td>
      <td>0, 1, ..., 9</td>
      <td></td>
    </tr>
    <tr>
      <td>1/100 of second</td>
      <td>SS</td>
      <td>00, 01, ..., 99</td>
      <td></td>
    </tr>
    <tr>
      <td>Millisecond</td>
      <td>SSS</td>
      <td>000, 001, ..., 999</td>
      <td></td>
    </tr>
    <tr>
      <td rowspan="2">Timezone</td>
      <td>Z</td>
      <td>-01:00, +00:00, ... +12:00</td>
      <td></td>
    </tr>
    <tr>
      <td>ZZ</td>
      <td>-0100, +0000, ..., +1200</td>
      <td></td>
    </tr>
    <tr>
      <td>Seconds timestamp</td>
      <td>X</td>
      <td>512969520</td>
      <td></td>
    </tr>
    <tr>
      <td>Milliseconds timestamp</td>
      <td>x</td>
      <td>512969520900</td>
      <td></td>
    </tr>
  </tbody>
</table>

## HelperUtils Static Methods

### getBrowserName() => void

Method description: Gets the name of the current browser (`IE`|`ClassicEdge`|`Firefox`|`Opera`|`Edge`|`Chrome`|`Safari`|`Other`)

### getBrowserVersion() => void

Method description: Gets the current browser version (major version number)

### jumpOuterUrl(url: string, target?: string) => void

Method description: Mainly used to jump to an external url. Solves the problem that router.navigate cannot jump to external urls and that window.open is blocked by browser security. This method simulates the jump of an a tag.

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|url|`string`|--|Required. The url address to jump to.|
|target|[`TargetType`](#targettype)|'\_blank'|Optional. Specifies the target of the navigation hyperlink|[Common Functions](demo#helper-utils)|

### downloadFile(url: string, options?: [DownloadOptionsType](#downloadoptionstype), onError?: (response) => void)

Method description: Mainly used to download files within a page without refreshing or popups. The implementation uses a hidden iframe and form data submission, mainly for post requests. It can also be used for get requests; for get requests, the recommended solution is an a tag with the download attribute.

Note: Browsers handle different types of content differently by default. To trigger download behavior, specify "Content-Disposition: attachment; filename=filename.suffix" in the header of the returned file stream response.

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|url|`string`|--|Required. The address of the file to download, corresponding to the action of the form|
|option|`Object`|--|Optional|
|option.method|`'POST'\|'GET' \|'post' \|'get'`|'post'|Optional|[Common Functions](demo#helper-utils)|
|option.params|`Object`|--|Optional. The left value type of the parameter object is string and the right value type is string. Corresponds to the form fields. When method is GET/get, the parameters are appended to the url; when method is POST/post, the parameters are included in the payload.|[Common Functions](demo#helper-utils)|
|option.enctype|[`EncType`](#enctype)|'application/x-www-form-urlencoded'|Optional. Corresponds to the enctype field of the form|
|option.iframename|`string`|'download'|Optional. Specifies the iframe name to prevent conflicts with other iframe names|
|onError|`(response: any) => void`|--|Optional. The callback for download failure, of type (response) => void. The parameter response is the error information returned by the request; response tries to convert the returned information to json, and if that fails, returns the textContent of the original returned data|

### downloadFileByHttpClient(httpClient: HttpClient, url: string, options?: [ClientDownloadOptions](#clientdownloadoptions), onError?: (response) => void, onSuccess?: (response) => void)

Method description: Mainly used to download files within a page without refreshing or popups. The implementation uses the http client to submit a network request, obtain the binary stream of the downloaded file, and trigger the download, mainly for post requests. It can also be used for get requests; for get requests, the recommended solution is an a tag with the download attribute.

Note: Browsers handle different types of content differently by default. To trigger download behavior, specify "Content-Disposition: attachment; filename=filename.suffix" in the header of the returned file stream response.

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|httpClient|`HttpClient`|--|Required. The injected http client provided; see Note 1|
|url|`string`|--|Required. The address of the file to download|
|option|`Object`|{}|Optional|
|option.method|`'POST'\|'GET' \|'post' \|'get'`|'post'|Optional|
|option.params|`Object`|--|Optional. The left value type of the parameter object is string and the right value type is string. Corresponds to the form fields. When method is GET/get, the parameters are appended to the url; when method is POST/post, the parameters are included in the payload.|
|option.enctype|`enctype`|\'application/x-www-form-urlencoded\'|Optional. Of type [['application/x-www-form-urlencoded' \|'multipart/form-data'\|'text/plain']], corresponding to the enctype field of the form|
|option.header|`Object`|--|Optional. Used to set the request header. Set the header values using a key-value object, where the left value is the key of the header option and the right value is the value of the header option, e.g. `{'X-lang': 'en'}`|
|option.responseOption|`'response' \|'body' \|'json'`|'json'|Optional. Used to specify the default format returned on failure; if format processing fails, it falls back to the raw return|
|option.filename|`string`|--|Optional. Usually does not need to be set. The configuration item takes priority, followed by the filename specified by Content-Type in the response header, and then the access path|
|option.reportProgress|`boolean`|false|Optional. Default false. Whether to monitor download progress; when set to true, the onProgress method can be used to monitor download progress|
|option.withCredentials|`boolean`|false|Optional. Whether to enable xhr.withCredentials when calling the http interface|
|option.downloadWithoutDispositionHeader|`boolean`|false|Optional. By default, the request header must be marked with Content-Disposition: attachment, otherwise it is treated as an error because it is not a file stream. When set to true, the returned response is forcibly used if the http status code of the response header indicates success (2xx)|
|onError|`(res: any) => void`|--|Optional. The callback for download failure, of type (response) => void. The parameter response is the error information returned by the request; response tries to convert the returned information to json, and if that fails, returns the textcontent of the original returned data. This is the same as downloadFile|
|onSuccess|`(res: HttpResponse<ArrayBuffer>) => void`|--|Optional. The callback for download success, of type (response) => void. The parameter response is the entire Http information returned by the request, and the load type of body in response is ArrayBuffer. Since body is the downloaded file stream, body is not converted to json or parsed as text, which differs from onError|
|onProgress|`(res: HttpProgressEvent) => void`|--|Optional. The callback for the download progress event, of type (response) => void. The parameter response is the download progress information returned by the request, and the load type of response is blob.|

How to obtain an httpClient instance:

```typescript
constructor(private httpClient: HttpClient) {}
```

IE 11 has no TextDecoder. If downloadFileByHttpClient is used, failure information must be handled, and to support Chinese and other text not supported by Uint8 encoding under IE 11, include the following code in the polyfill.ts file; otherwise garbled Chinese text appears under IE 11.

```ts
// polyfill for TextDecoder on IE 11
import 'fastestsmallesttextencoderdecoder';
```

### dSimulateATag

Directive description: Uses the jumpOuterUrl method of HelperUtils to simulate an a tag.

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|href|`string`|--|Required. The url address to jump to|
|target|[`TargetType`](#targettype)|'\_blank'|Optional. Specifies the target of the navigation hyperlink|

### dIframeEventPropagate

Usage: Add this directive to an ancestor element of the iframe to pass the iframe's mouse events (the click event by default) to that ancestor element.

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|event|string|'click'|Optional. The value is the type of MouseEvent, specifying the bubbled mouse event|[iframe Bubbling Event](demo#iframe-propagate)|

## dClipboard

Directive description: Used to copy specified text content to the clipboard. A popover prompt is displayed after a successful copy.

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|content|`string`|--|Required. The copied text content|[Copy to Clipboard Directive](demo#clipboard)|
|position|[`PositionType \|PositionType[]`](#positontype)|'top'|Optional. The popup direction of the copy-success prompt. If an array is passed, a direction is adaptively selected according to the order of the passed array|[Copy to Clipboard Directive](demo#clipboard)|
|sticky|`boolean`|false|Optional. Whether the prompt stays after popping up until another place on the page is clicked. By default, it disappears 3 seconds after popping up|[Copy to Clipboard Directive](demo#clipboard)|
|tipContent|`string \|HTMLElement \|TemplateRef`|--|Optional. The display content or template reference of the copy-success prompt|[Copy to Clipboard Directive](demo#clipboard)|

### dClipboard Events

|Event|Type|Description|
|---|---|---|
|copyResultEvent|[`EventEmitter<CopyResult>`](#copyresult)|The event emitted after copying. If the copy operation is not supported, isSupported is false, which can be used to prompt the user to copy manually|[Copy to Clipboard Directive](demo#clipboard)|

## dTextSelection

Directive description: Used to trigger event handling logic after a piece of text is selected

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|emitAfterSelection|`boolean`|true|Optional. Whether to trigger the event after text is selected|[Text Selection Event Directive](demo#text-selection)|
|afterSelectionDelay|`number`|200|Optional. The trigger delay|[Text Selection Event Directive](demo#text-selection)|
|emitHoverSelection|`boolean`|true|Optional. Whether to trigger the event when hovering over selected text|[Text Selection Event Directive](demo#text-selection)|
|hoverSelectionDelay|`number`|400|Optional. The trigger delay|[Text Selection Event Directive](demo#text-selection)|

### dTextSelection Events

|Event|Type|Description|
|---|---|---|
|textSelectionEvent|[`EventEmitter<any>`]|The event emitted after text is selected or when hovering over the selected text again; outputs the currently selected text|[Text Selection Event Directive](demo#text-selection)|

## autoDestroy Decorator

A class decorator that automatically unsubscribes when the component is destroyed:

1. Identifies all properties of the component of type Subscription and unsubscribes them. You can specify an exclusion list of properties to skip processing them;
2. Specifies a property of type Subscription[] in the component and unsubscribes all subscriptions in that array;
3. Observables with the autoDestroyPipe operator automatically reach the completion state, ending all associated subscriptions.

```ts
type AutoDestroy = (option?: AutoDestroyOption) => (target: any) => void;
```

### autoDestroyOption

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|checkProperties|`boolean`|true|Optional. Whether to identify all properties of the component of type Subscription and unsubscribe them|[Automatically Unsubscribe When Component Is Destroyed](demo#auto-destroy)|
|excludeList|`string[]`|[]|Optional. The property exclusion list; when checkProperties is true, properties in the list are not processed|[Automatically Unsubscribe When Component Is Destroyed](demo#auto-destroy)|
|arrayName|`string`|--|Optional. Specifies a property of type Subscription[] in the component and unsubscribes all subscriptions in that array|[Automatically Unsubscribe When Component Is Destroyed](demo#auto-destroy)|

### autoDestroyPipe Operator

In a component decorated with AutoDestroy, adding the autoDestroyPipe operator to an Observable makes it automatically reach the completion state when the component is destroyed. For usage, refer to the Demo: [Automatically Unsubscribe When Component Is Destroyed](demo#auto-destroy)

## Interface & Type Definitions

### DownloadOptionsType

```ts
export interface DownloadOptionsType {
  method?: 'POST' | 'GET' | 'post' | 'get';
  params?: { [property: string]: string };
  enctype?: 'application/x-www-form-urlencoded' | 'multipart/form-data' | 'text/plain';
  iframename?: string;
}
```

### ClientDownloadOptions

```ts
export interface ClientDownloadOptions {
  method?: 'POST' | 'GET' | 'post' | 'get';
  params?: { [property: string]: string };
  enctype?: 'application/x-www-form-urlencoded' | 'multipart/form-data' | 'text/plain';
  header?: {
    [header: string]: string | string[];
  };
  responseOption?: 'response' | 'body' | 'json';
  filename?: string;
  withCredentials?: boolean;
  downloadWithoutDispositionHeader?: boolean;
}
```

### PositionType

```ts
export type PositionType = 'top' | 'right' | 'bottom' | 'left';
```

### TargetType

```ts
export type TargetType = '_blank' | '_self' | '_parent' | '_top' | ;
```

### EncType

```ts
export type EncType = 'application/x-www-form-urlencoded' | 'multipart/form-data' | 'text-plain';
```

### CopyResult

```ts
export interface CopyResult {
  isSupported: boolean;
  isSucceeded: boolean;
  content: string;
}
```

### HttpProgressEvent

```typescript
interface HttpProgressEvent {
  type: HttpEventType.DownloadProgress | HttpEventType.UploadProgress;
  loaded: number;
  total?: number;
}
```
