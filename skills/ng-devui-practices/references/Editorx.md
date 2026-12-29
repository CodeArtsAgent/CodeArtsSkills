# How to Use

Install the component library and third-party dependencies:

```JavaScript
npm i @quill
```

Note: Due to reasons such as few application scenarios and expired dependencies, the screenshot feature is deprecated. Please remove the related APIs screenshotOnStaticPage, screenshot, and the third-party dependency html2Canvas

Import it in the module:

```JavaScript
import { FormsModule } from '@angular/forms';
import { EditorModule } from '@avenueui/ng-devui/add-ons/editorx';
```

Import the global styles:

```CSS
@import "@avenueui/ng-devui/devui.min.css";
```

```html
<d-editor [(ngModel)]="content" [disabled]="disabled"></d-editor>
```

```typescript
import { Component, OnInit } from "@angular/core";

@Component({
  selector: "d-editor-demo-default",
  templateUrl: "./editor-demo-default.component.html",
})
export class EditorDemoDefaultComponent implements OnInit {
  content = "";
  disabled = true;

  ngOnInit() {
    this.content = "Asynchronous data loading";
    setTimeout(() => {
      this.disabled = false;
      this.content = "Initialize data";
    }, 3000);
  }
}
```

## d-editor

### d-editor Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|additionalTools|`IAdditionalToolItemData[]`|--|Optional. Extended toolbar|[Extended Toolbar](demo#expand-toolbar)|
|autoFocus|`boolean`|true|Optional. Whether the editor automatically gains focus|[Custom Toolbar](demo#custom-toolbar)|
|~~autoProtocol~~|`boolean`|false|Optional. Whether links in the editor automatically get an http protocol prefix|
|linkModule|`object`|--|Optional. Customizes whether links automatically get an http protocol prefix and the link content validation method|[Custom Toolbar](demo#custom-toolbar)|
|counterModule|`object` \|`boolean`|false|Optional. Customizes the character count module|[Character Count](demo#char-statistics)|
|customToolbarPosition|`string`|'top'|Optional. The position of the editor toolbar; options are 'top' \|'bottom'|
|emojiModule|`boolean`|false|Optional. Customizes the emoji module|[Custom Toolbar](demo#custom-toolbar)|
|disabled|`boolean`|false|Optional. Whether the editor is disabled|[Default Example](demo#default-example)|
|format|`string`|'html'|Optional. The format of the initialized rich text content, used with ngModel; options are 'object' \|'html' \|'text' \|'json'|
|fullscreenModule|`boolean`|built-in|Optional. Sets the full screen property|[Extended Toolbar](demo#expand-toolbar)|
|globalLinkModule|`boolean`|false|Optional. Customizes the global link module|
|imageModule|`object`|built-in|Optional. Sets the image property|
|imageUploadToServer|`boolean`|false|Optional. Sets whether to upload images to the server|[Image and File Upload](demo#upload)|
|mentionModule|`boolean` \|`object`|false|Optional. Sets the @mention property|[Read-only Mode](demo#read-only-mode)|
|syntaxModule|`ISyntaxModule`|--|Optional. Sets the code highlighting configuration. For the configuration format, see the description of `ISyntaxModule`|[Custom Toolbar](demo#custom-toolbar)|
|modules|`EditorModules`|built-in|Optional. Configures custom editor modules|[Custom Toolbar](demo#custom-toolbar)|
|ngModel|`object` \|`string`|--|Optional. Two-way binding of the editor content|
|placeholder|`string`|''|Optional. The hint information when there is no content in the editor|[Custom Toolbar](demo#custom-toolbar)|
|quickmenuModule|`boolean`|false|Optional. Customizes the quick menu module|[Custom Toolbar](demo#custom-toolbar)|
|readOnly|`boolean`|false|Optional. Whether the editor is in read-only mode|[Read-only Mode](demo#read-only-mode)|
|styles|`object`|--|Optional. Editor styles|
|toolbarStyle|`object`|--|Optional. Toolbar styles|[Read-only Mode](demo#read-only-mode)|
|uploadOption|`object`|--|Optional. Custom upload format; the default configuration is used if not set. For the configuration format, see the description of UploadOption|[Image and File Upload](demo#upload)|
|~~screenshotOnStaticPage~~|`boolean`|false|Optional. Whether to use the svg screenshot mode. IE browsers do not support this mode. If some styles are inaccurate in screenshots, consider using this mode. Note that in this mode, the screenshot position may be inaccurate when the page scrolls, especially local scrolling; compare and then choose whether to use it.|[Extended Toolbar](demo#expand-toolbar)|
|helpModule|`boolean`|false|Optional. Sets the help property.|[Custom Toolbar](demo#custom-toolbar)|
|enableMultiUpload|`{ file?: boolean; image?: boolean; } \|boolean`|false|Optional. Whether to allow multiple selection for upload.|[Image and File Upload](demo#upload)|
|loadOnDemandModule|`ILoadOnDemandModule`|--|Optional. The on-demand loading module.|[Read-only Mode](demo#read-only-mode)|
|showIETips|`boolean`|true|Optional. Whether to display the browser switch prompt in IE browsers.|[Default Example](demo#default-example)|
|fontConfig|`IFontConfig`|--|Optional. Custom default font configuration.|[Extended Toolbar](demo#expand-toolbar)|
|iconsConfig|`IIconsConfig`|--|Optional. Custom toolbar icons.|[Custom Toolbar](demo#custom-toolbar)|
|closeListAutoFill|`boolean`|false|Optional. Whether to disable generating list formats by entering characters and pressing the space key; list formats can then only be added via the toolbar.||
|toolbarContentStyle|`object`|--|Optional. Customizes the toolbar content style.||
|disableDelay|`boolean`|false|Optional. Whether to cancel the operation delay of replacing spaces with `&nbsp;` to avoid being merged and replaced; recommended to enable in environments such as English input where the cursor moves quickly||

### d-editor Events

|Event|Type|Description|
|---|---|---|
|contentChanged|`EventEmitter`|Optional. The callback when the editor content changes|[Read-only Mode](demo#read-only-mode)|
|contentSave|`EventEmitter`|Optional. Triggered when Ctrl+S is pressed while the editor has focus (the current editor must have focus for Ctrl+S to trigger this event)|[Read-only Mode](demo#read-only-mode)|
|editorBlur|`EventEmitter`|Optional. The callback when the editor loses focus|
|editorCreated|`EventEmitter`|Optional. The callback when editor creation is complete|[Read-only Mode](demo#read-only-mode)|
|fullscreenChange|`EventEmitter`|The full screen change event||
|editorFocus|`EventEmitter`|Optional. The callback when the editor gains focus|
|editorPaste|`EventEmitter`|Optional. The paste event, used for scenarios where images and files in pasted rich text content are uploaded to the server. files are the image files in the rich text content output by the component; callback(&##123;code, message, data: &##123;imageUrls: string[]&##125;&##125;) is used to pass the image urls into the component after uploading|[Image and File Upload](demo#upload)|
|imageUpload|`EventEmitter`|Optional. The callback for uploading images, used for scenarios where images are uploaded to the server. file is the file output by the component; callback(&##123;code, message, data: &##123;imageUrl&##125;&##125;) is used to pass the image url into the component after uploading|[Image and File Upload](demo#upload)|
|fileChange|`EventEmitter`|Optional. The callback for file operations, used for uploading, downloading, and deleting files. operation defaults to 'upload', 'download', and 'delete', corresponding to the three operations; fileId is the ID of the file to operate on; file is the uploaded file; callback(&##123;code, message, data: &##123;imageUrl&##125;&##125;) is used to pass the image url into the component after uploading|[Image and File Upload](demo#upload)|
|selectionChanged|`EventEmitter`|Optional. The callback when the selected text changes|

## How to Customize the Toolbar

### Toolbar Categories

```JavaScript
  'undo' - Undo
  'redo' - Redo
  'clean' - Clear formatting

  'bold' - Bold
  'italic' - Italic
  'underline' - Underline
  'strike' - Strikethrough

  'header' - Header
  'font' - Font
  'size' - Font size
  'lineheight' - Line height

  'color' - Color
  'background' - Background color

  'align' - Align
  'list' - Ordered list, unordered list, task list
  'script' - Superscript/subscript

  'code' - Inline code
  'code-block' - Block code
  'blockquote' - Quote

  'image' - Image
  'file' - File
  'better-table' - Table
  'link' - Hyperlink

  'emoji' - Emoji
  'global-link' - Global link

  'fullscreen' - Full screen
  'help' - Help
```

### Customizing via the toolbar Module

```HTML
<d-editor
    [modules]="{ toolbar: [
      ['bold', 'italic'],
      ['header', 'list'],
      ['link', 'better-table']
    ] }"
></d-editor>
```

Hide the toolbar

```HTML
<d-editor
    [toolbarStyle]="{ display: 'none' }"
></d-editor>
```

## Using TS Interface Types

For parameters of type `object`, the contained content can be automatically recognized by importing the TS type. The specific steps are as follows:

### Step 1 Import the Interface Type

For example, for the `counterModule` character count module, its type can be imported as follows:

```JavaScript
import { ICounterOption } from '@avenueui/ng-devui/add-ons/editorx';
```

### Step 2 Use the Interface Type

```JavaScript
counterModule: ICounterOption = {
  format: 'html',
  count: 10240
};
```

### Step 3 Automatically Recognize the Parameters Contained in the Type via Dot Notation

When typing `this.counterModule.`, all parameters under counterModule are automatically recognized, and you can choose the properties you need to set.

## Interface & Type Definitions

### ILoadOnDemandModule

Used for on-demand loading modules.

```JavaScript
{
  mode?: 'line' | 'text';
  limit: number;
  lazy?: boolean;
  readonly?: boolean;
}
```

### IFontConfig

Used for custom default font settings. Currently only the default text size can be set, and the value can only be taken from the following list, e.g. {fontSize: '14'}

```JavaScript
'9' // 12px
'10' // 13px
'11' // 14px default
'12' // 16px
'14' // 16px
'16' // 22px
'18' // 24px
'22' // 29px
'24' // 32px
'30' // 40px
'36' // 48px
```

```JavaScript
export interface IFontConfig {
  fontFamily: string;
  fontSize: string;
}
```

### IIconsConfig

Used for custom toolbar icons.

```JavaScript
{
  // history
  undo?: string;
  redo?: string;
  // format
  clean?: string;
  bold?: string;
  italic?: string;
  underline?: string;
  strike?: string;
  // color
  color?: string;
  backgroundColor?: string;
  triangleDown?: string;
  // align
  left?: string;
  center?: string;
  right?: string;
  // list
  listBullet?: string;
  listOrdered?: string;
  listCheck?: string;
  // other
  code?: string;
  codeBlock?: string;
  blockquote?: string;
  image?: string;
  file?: string;
  table?: string;
  link?: string;
  globalLink?: string;
  fullscreen?: string;
  emoji?: string;
  help?: string;
}
```

### IAdditionalToolItemData

Used for the extended toolbar.

```JavaScript
{
  name: string;
  content: string;
  icon: string;
  handler: Function;
}
```

### IContentChange

The parameter of the editor content change event contentChanged.

```JavaScript
{
  content: any;
  delta: any;
  editor: any;
  html: string | null;
  oldDelta: any;
  source: string;
  text: string;
  textCount: number;
  wordCount: number;
  htmlCount: number;
  isChanged?: boolean;
}

```

### IContentSave

The parameter of the Ctrl+S content save event.

```JavaScript
{
  editor: any;
  content: any;
  html: string | null;
  text: string;
}
```

### ILinkOption

The parameter for defining link content. `Link content has an XSS injection risk; use checkLink to validate and return trusted values`

```JavaScript
 {
  autoProtocol?: boolean;
  autofill?: boolean;
  whiteList?: string[]; // Configures the link protocol whitelist; illegal content is replaced with 'about:blank'
  checkLink?: (value: string) => string; // Custom check of whether the entered link is legal
  customJumping?: (value: string) => void; // Custom link jump method
}
```

### ICounterOption

The parameter for the character count module. `template and errorTemplate have an XSS injection risk; do not enter untrusted content`

```JavaScript
{
  format?: 'text' | 'html';
  unit?: 'word' | 'char';
  count?: number;
  template?: string | (count, restCount, data?) => string; // Custom character count display template
  errorTemplate?: string | (count, restCount, data?) => string; // Custom error prompt template when exceeding the limit
  keepSpaces?: boolean;
  customCounter?: (text: string, html: string) => number | {
    count: number;
    [propName: string]: any;
  };
}
```

### IFocusChange

The parameter of the editorFocus editor focus event.

```JavaScript
{
  editor: any;
  source: string;
}
```

### IFullscreenModule

The parameter for the full screen module.

```JavaScript
{
  mode?: 'normal' | 'immersive';
  zIndex: number;  // Note that the built-in z-index of most devui components is around 1050; it is recommended to set a value smaller than that
}
```

### ImageModule

The parameter for the image module.

```JavaScript
{
  zIndex: number;
}
```

### ImageUpload

The parameter of the imageUpload image upload event.

```JavaScript
{
  file: File; // The uploaded image; empty if it fails validation
  hasRejectedImage?: boolean; // Whether it passes type validation
  callback: Function; // The information returned to the rich text after the file is uploaded. If not uploading, return a code not equal to 0 to close the prompt
}
```

### FileOperation

The parameter of the fileChange file operation event.

```JavaScript
{
  operation: string; // The operation on the file: upload, download, delete
  hasRejectedFile?: boolean; // Whether there are files that failed type validation
  data: {
    fileId?: string, // The file ID required for download and delete operations
    file?: File // Single file upload
    files?: Array<File> // Multiple file upload
  };
  callback?: Function; // The information returned to the rich text after the file is uploaded; please refer to the example in the demo
}
```

### UploadOption

pasteImageDisabled: whether to prohibit pasting images

ignoreImageExisted: ignores images that have been uploaded or inserted via a network address, reads the file using fetch and re-uploads it (note that due to cross-origin or other reasons, images that can be displayed via a network address may fail to be fetched and uploaded)

imageAccept and fileAccept are used to define the file types allowed to be submitted via image and file upload. They can be file extensions or standard MIME types. If not set, the default configuration is used.
For example { imageAccept: ['image/gif','.tiff'], fileAccept: '.mp4' } or { imageAccept: '.gif,.png,.tiff' }

videoPlay is used to allow uploaded video files to be displayed as a player via the HTML5 video tag, e.g. { imageAccept: '.gif,.png,.tiff', isVideoPlay: true }

dropAtCursor: when dragging files into rich text, whether to place them at the current cursor position; otherwise they are placed at the end of the line closest to where the mouse is released

scrollElement: when the scroll container is not window, sets the scroll container so that upload prompts are positioned along with scrolling

```JavaScript
{
  pasteImageDisabled?: boolean;
  imageAccept?: Array<string>[] | string;
  fileAccept?: Array<string>[] | string;
  ignoreImageExisted?: boolean;
  isVideoPlay?: boolean;
  dropAtCursor?: boolean;
  scrollElement?: Element;
}
```

### IMentionModule

The parameter for the @mention module.

```JavaScript
{
  data: object[];
  itemKey: string;
  searchKey: string;
  mentionSearchFn: (term: string) => Promise<any[]>;
  mentionSelect: any;
  mentionRemove: any;
}
```

### IPasteChange

The parameter of the editorPaste image paste event.

```JavaScript
{
  files: File[];
  callback: Function;
}
```

### IQuickMenuModule

The parameter for the quick menu module.

```JavaScript
{
  zIndex: number;
}
```

### IRange

Used for the editor cursor.

```JavaScript
 {
  index: number;
  length: number;
}
```

### ISelectionChange

The parameter of the selectionChanged editor selection change event.

```JavaScript
{
  editor: any;
  oldRange: IRange | null;
  range: IRange | null;
  source: string;
}
```

### ILangItem

```JavaScript
{
  key: string;
  label: string;
}
```

### ISyntaxModule

```JavaScript
{
  hljs: any; // Imported from the third-party dependency highlight.js. Users must import this third-party dependency themselves; it is not provided by the component by default
  languages?: ILangItem[]; // Appends other optional languages; configured as SYNTAX_DEFAULT_LANGUAGES by default
}
```

### SYNTAX_DEFAULT_LANGUAGES

```JavaScript
[
  {
    key: 'plain',
    label: 'Plain',
  },
  {
    key: 'bash',
    label: 'Bash',
  },
  {
    key: 'cpp',
    label: 'C++',
  },
  {
    key: 'cs',
    label: 'C#',
  },
  {
    key: 'css',
    label: 'CSS',
  },
  {
    key: 'diff',
    label: 'Diff',
  },
  {
    key: 'xml',
    label: 'HTML/XML',
  },
  {
    key: 'java',
    label: 'Java',
  },
  {
    key: 'javascript',
    label: 'Javascript',
  },
  {
    key: 'markdown',
    label: 'Markdown',
  },
  {
    key: 'php',
    label: 'PHP',
  },
  {
    key: 'python',
    label: 'Python',
  },
  {
    key: 'ruby',
    label: 'Ruby',
  },
  {
    key: 'sql',
    label: 'SQL',
  },
  {
    key: 'typescript',
    label: 'Typescript',
  },
];
```
