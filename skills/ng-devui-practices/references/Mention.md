# How to Use

Import it in your module:

```ts
import { MentionModule } from "@avenueui/ng-devui/mention";
```

```html
<textarea
  dTextarea
  placeholder="Please Enter"
  id="textArea"
  dMention
  [mentionSuggestions]="suggestions"
  (selected)="selectHandler($event)"
  (afterMentionInit)="afterMentionInit($event)"
></textarea>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-mention-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  suggestions = [
    "C#",
    "C",
    "C++",
    "CPython",
    "Java",
    "JavaScript",
    "Go",
    "Python",
    "Ruby",
    "F#",
    "TypeScript",
    "SQL",
    "LiveScript",
    "CoffeeScript",
  ];

  selectHandler(e) {
    console.log(e);
  }

  afterMentionInit(e) {
    console.log(e);
  }
}
```

## mention

### mention Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|mentionSuggestions|`[]`|--|Required, suggestion data source|[Basic Usage](demo#basic-usage)|
|mentionPosition|`'top' \|'bottom'`|`bottom`|Optional, suggestion box position|--|
|mentionNotFoundContent|`string`|`'No suggestion matched'`|Optional, hint shown when no data matches|--|
|mentionLoading|`boolean`|`false`|Optional, whether to show a loading effect while the data source is loaded asynchronously|[Asynchronous Usage](demo#async-usage)|
|mentionHeaderTemplate|`TemplateRef`|--|Optional, custom template for the header of the suggestion list|[Custom Template](demo#custom-template)|
|mentionItemTemplate|`TemplateRef`|--|Optional, custom template for suggestion items|[Custom Template](demo#custom-template)|
|dmValueParse|`(value: string) => string = (value) => value;`|--|Optional, the value accessor for suggestion items|[Custom Template](demo#custom-template)|
|mentionTrigger|`string[]`|`['@']`|Optional, the prefix characters that trigger the component|[Custom Prefix](demo#custom-prefix)|
|mentionSeparator|`string`|--|Optional, used to separate the component trigger content from other content; defaults to a half-width space|[Whether to Use a Separator](demo#use-separator)|
|mentionSeparatorToggle|`{ prefix: boolean,`<br>`suffix: boolean }`|`{ prefix: false, suffix: false }`|Optional, controls whether a space separates the component from other content|[Whether to Use a Separator](demo#use-separator)|
|showGlowStyle|`boolean`|true|Optional, whether to show the hover glow effect|
|endWithCursorPos|`boolean`|false|Optional, whether to use the cursor position as the end point of the inserted content instead of replacing the content after it|

### mention Events

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|mentionSelectItem|`any`|--|Optional, triggers when a suggestion is selected|[Basic Usage](demo#basic-usage)|
|mentionAfterMentionInit|---|---|Optional, returns the directive instance after the directive is initialized|[Basic Usage](demo#basic-usage)|
|mentionSearchChange|[`EventEmitter<MentionOnSearchTypes>`](#MentionOnSearchTypes)|--|Optional, input box change event|[Custom Prefix](demo#custom-prefix)|

## Interfaces & Type Definitions

### MentionOnSearchTypes

```ts
export interface MentionOnSearchTypes {
  value: string;
  trigger: string;
}
```
