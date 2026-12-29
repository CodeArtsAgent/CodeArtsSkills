# How to Use

Import it in your module:

```ts
import { ProgressModule } from "@avenueui/ng-devui/progress";
```

```html
<d-progress
  [percentage]="percentage"
  [strokeColor]="'#029931'"
  [strokeWidth]="16"
  [showContent]="true"
>
  <ng-template [dPosition]="'outer'" let-percentage="percentage">
    <div>
      <span *ngIf="showSuccess" class="icon-position icon-right"></span>
    </div>
  </ng-template>
</d-progress>
```

```typescript
import { Component, OnInit } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent implements OnInit {
  count = 0;
  percentage = 0;
  showContentConfig = {
    showInnerContent: false,
    showOuterContent: true,
    showCenterContent: false,
  };
  customContentConfig = {
    showInnerContent: false,
    showOuterContent: false,
    showCenterContent: true,
  };
  showSuccess = false;
  text = "This is a progress bar with info.";

  ngOnInit(): void {
    this.progressing(100);
  }

  progressing(time: number) {
    setTimeout(() => {
      if (this.count < time) {
        this.percentage += 1;
        this.count++;
        this.progressing(time);
      } else {
        setTimeout(() => {
          this.showSuccess = true;
        }, 550);
      }
    }, 100);
  }
}
```

## d-progress

### d-progress Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|type|`line \|circle`|line|Optional, the type of progress bar displayed|[Circular Progress Bar](demo#circle-usage)|
|percentage|`number`|0|Optional, the ratio of the progress bar to the container, with a maximum value of 100|[Linear Progress Bar](demo#basic-usage)|
|percentageText|`string`|--|Optional, the text description of the current progress value, for example: '30%' \|'4/5'|[Linear Progress Bar](demo#basic-usage)|
|showContent|`boolean \|ShowContentConfig`|--|Optional, sets whether to display content inside the circular progress bar|[Custom Multi-Color Progress Bar](demo#multiple-usage)|
|strokeColor|`string \|IGradientColor[]`|--|Optional, the color display of the progress bar; defaults to the value of the color variable --devui-brand; supports gradient colors|[Custom Multi-Color Progress Bar](demo#multiple-usage)|
|strokeWidth|`number`|14|Optional, the line width of the progress bar|[Circular Progress Bar](demo#circle-usage)|
|multiProgressConfig|`IProgressItem[]`|[]|Optional, configuration data for a multi-segment progress bar; see the IProgressItem type definition|[Custom Multi-Color Progress Bar](demo#multiple-usage)|
|isDynamic|`boolean`|true|Optional, set to false for a static progress bar. It is dynamic by default; to keep animation rendering, the data source is not reset, which may affect static data refresh.|[Linear Progress Bar](demo#basic-usage)|

## Interfaces & Type Definitions

```typescript
export interface IProgressItem {
  color: string; // Progress bar color value
  percentage: number; // Progress of the progress bar
  percentageText?: string; // Progress bar text information
  template?: TemplateRef<any>; // Custom template inside the progress bar
  [key: string]: any;
}

export interface IGradientColor {
  color: string; // Color value of the gradient color; the line progress bar shows the gradient from left to right; if no color is set, the gradient range is set according to the line-gradient style rules
  percentage: string; // Percentage of the gradient color
}

export interface ShowContentConfig {
  showInnerContent?: boolean; // Whether to show the text information on the progress bar; disabled by default
  showOuterContent?: boolean; // Whether to show the text information to the right of the progress bar; disabled by default
  showCenterContent?: boolean; // Whether to show the text information in the middle of the progress bar container; needs to be manually enabled for line, enabled by default for circle
}
```
