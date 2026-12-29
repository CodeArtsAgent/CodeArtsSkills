# How to Use

Import in your module:

```ts
import { TimeAxisModule } from "@avenueui/ng-devui/time-axis";
```

```html
<d-time-axis [data]="dataHorizontal"></d-time-axis>
<d-time-axis [data]="dataVertical"></d-time-axis>
<d-time-axis [data]="dataBottom" [mode]="'bottom'"> </d-time-axis>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-demo-time-axis-direction",
  templateUrl: "./time-axis-direction.component.html",
})
export class TimeAxisDirectionComponent {
  dataHorizontal = {
    direction: "horizontal",
    model: "",
    list: [
      {
        text: "Download",
        time: "2021/07/28",
      },
      {
        text: "Check",
        time: "2021/07/29",
        dotColor: "var(--devui-success)",
      },
      {
        text: "Build",
        time: "2021/07/30",
        dotColor: "var(--devui-danger)",
      },
      {
        text: "Deploy",
        time: "2021/07/31",
        dotColor: "var(--devui-warning)",
      },
      {
        text: "End",
        time: "2021/08/01",
        dotColor: "var(--devui-waiting)",
      },
    ],
  };
  dataVertical = {
    direction: "vertical",
    model: "",
    list: [
      {
        text: "Download",
        time: "2021/07/28",
      },
      {
        text: "Check",
        time: "2021/07/29",
        position: "right",
        dotColor: "var(--devui-success)",
      },
      {
        text: "Build",
        time: "2021/07/30",
        position: "right",
        dotColor: "var(--devui-danger)",
      },
      {
        text: "Deploy",
        time: "2021/07/31",
        position: "right",
        dotColor: "var(--devui-warning)",
      },
      {
        text: "End",
        time: "2021/08/01",
        position: "right",
        dotColor: "var(--devui-waiting)",
        lineStyle: { style: "none" },
      },
    ],
  };
  dataBottom = {
    direction: "horizontal",
    model: "",
    horizontalAlign: "left",
    list: [
      {
        text: "Post",
      },
      {
        text: "Check",
        dotColor: "var(--devui-success)",
      },
      {
        text: "Build",
        dotColor: "var(--devui-danger)",
      },
      {
        text: "Patch",
        dotColor: "var(--devui-warning)",
      },
      {
        text: "End",
        dotColor: "var(--devui-waiting)",
      },
    ],
  };
}
```

## d-time-axis Component

### d-time-axis Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|data|[`TimeAxisData`](#data)|--|Optional. Configures the time axis and time point data|[Set Direction](demo#direction)|
|contentTemplate|`TemplateRef`|--|Optional. Content template. Defaults to empty. Must be set when model is `template`|[Content Customized with Template](demo#content-with-template)|
|mode|[`TimeAxisMode`](#timeaxismode)|`'normal'`|Optional. `normal` is the default layout, `alternative` is the alternating layout, `top` \|`bottom` \|`left` \|`right` lays out the content on a single side at the specified position|[Customize Direction of Time Node Content](demo#content-with-alternative-mode)|

## data

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|direction|`'vertical'\|'horizontal'`|''|Optional. Sets the time axis direction|[Set Direction](demo#direction)|
|position|`'left'\|'bottom'`|''|Optional. Defines the position of the time parameter only when direction is `vertical`|[Set Time Position](demo#basic-usage)|
|widthMode|`'fitContent'\|'fitWidth'`|`'fitContent'`|Optional. Only when direction is `horizontal`. With `widthMode='fitContent'`, the time axis width adapts to the content width; with `widthMode='fitWidth'`, the time axis width fills the container|[Customize Time Point](demo#custom-dot)|
|horizontalAlign|`'center'\|'left'`|`'center'`|Optional. Only when direction is `horizontal`. Sets the content alignment|[Content Customized with Template](demo#content-with-template)|
|model|`'text'\|'html'\|'template'`|''|Optional. Model|[Content Using html](demo#content-with-html)|
|list|[`array`](#list)|[]|Optional. List data|[Set Direction](demo#direction)|

## list

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|time|`string`|--|Optional. Time|[Set Direction](demo#direction)|
|text|`string`|--|<font color="red"> Carries an XSS injection risk and will be deprecated soon. Consumers must protect themselves according to their own scenarios.</font> Optional. Text content|[Set Direction](demo#direction)|
|type|`'primary' \|'success' \|'danger' \|'warning'`|`'primary'`|Optional. Time point type|[Set Time Position](demo#basic-usage)|
|~~status~~|`'runned'\|'running'\|''`|--|Optional. Status (`Deprecated, lineStyle is recommended`)|[Set Time Position](demo#basic-usage)|
|data|`array`|--|Optional. Template data, effective when model is set to template|[Content Customized with Template](demo#content-with-template)|
|position|`'top'\|'bottom'\|'left'\|'right'`|--|Optional. Position of text or data. If time exists, time is at the opposite position|[Customize Direction of Time Node Content](demo#content-with-alternative-mode)|
|lineStyle|`{style: 'solid' \|'dashed' \|'dotted' \|'none', color: string}`|`{style: 'solid'}`|Optional. Sets the time axis line style|[Customize Time Point](demo#custom-dot)|
|dotColor|`string`|--|Optional. Custom time dot color|[Content Customized with Template](demo#content-with-template)|
|customDot|`string\|HTMLElement\|TemplateRef`|--|<font color="red"> Carries an XSS injection risk and will be deprecated soon. Consumers must protect themselves according to their own scenarios.</font> Optional. Custom time point|[Customize Time Point](demo#custom-dot)|
|extraElement|`string\|HTMLElement\|TemplateRef`|--|<font color="red"> Carries an XSS injection risk and will be deprecated soon. Consumers must protect themselves according to their own scenarios.</font> Optional. Custom additional element between two time points|[Content Customized with Template](demo#content-with-template)|
|iconClass|`string`|--|Optional. Additional style class name for the time point|[Set Direction](demo#direction)|

## TimeAxisData

```ts
interface TimeAxisData {
  direction?: "vertical" | "horizontal" | "";
  position?: "bottom" | "left" | "";
  widthMode?: "fitContent" | "fitWidth";
  horizontalAlign?: "center" | "left";
  model: "text" | "html" | "template" | "";
  list: Array<{
    time?: string;
    text?: string;
    lineStyle?: object;
    dotColor?: string;
    customDot?: string | HTMLElement | TemplateRef<any>;
    type?: "primary" | "success" | "danger" | "warning";
    status?: "runned" | "running" | "";
    position?: "top" | "bottom" | "left" | "right";
    extraElement?: string | HTMLElement | TemplateRef<any>;
    iconClass?: string;
    data?: any;
  }>;
}
```

## TimeAxisMode

```ts
export type TimeAxisMode =
  | "normal"
  | "alternative"
  | "top"
  | "bottom"
  | "left"
  | "right";
```

## Using Time Nodes Individually as HTML Tags

### d-time-axis

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|direction|`'vertical'\|'horizontal'`|--|Required. Sets the time axis direction|[Using Time Nodes Individually](demo#seperate-way)|
|mode|[`TimeAxisMode`](#timeaxismode)|`'normal'`|Optional. `normal` is the default layout, `alternative` is the alternating layout, `top` \|`bottom` \|`left` \|`right` lays out the content on a single side at the specified position|[Using Time Nodes Individually](demo#seperate-way)|
|widthMode|`'fitContent'\|'fitWidth'`|`'fitContent'`|Optional. Only when direction is `horizontal`. With `widthMode='fitContent'`, the time axis width adapts to the content width; with `widthMode='fitWidth'`, the time axis width fills the container|[Using Time Nodes Individually](demo#seperate-way)|

### d-time-axis-item

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|direction|`'vertical'\|'horizontal'`|--|Required. Sets the direction of the time axis point|[Using Time Nodes Individually](demo#seperate-way)|
|model|`'text'\|'html'\|'template'`|''|Optional. Model|[Using Time Nodes Individually](demo#seperate-way)|
|time|`string`|--|Optional. Time|[Using Time Nodes Individually](demo#seperate-way)|
|text|`string`|--|Optional. Text content|[Using Time Nodes Individually](demo#seperate-way)|
|type|`'primary' \|'success' \|'danger' \|'warning'`|`'primary'`|Optional. Time point type|[Using Time Nodes Individually](demo#seperate-way)|
|data|`array`|--|Optional. Template data, effective when model is set to template|[Using Time Nodes Individually](demo#seperate-way)|
|contentTemplate|`TemplateRef`|--|Optional. Content template. Defaults to empty. Must be set when model is `template`|[Using Time Nodes Individually](demo#seperate-way)|
|lineStyle|`{style: 'solid' \|'dashed' \|'dotted' \|'none', color: string}`|`{style: 'solid'}`|Optional. Sets the time axis line style|[Using Time Nodes Individually](demo#seperate-way)|
|dotColor|`string`|--|Optional. Custom time dot color|[Using Time Nodes Individually](demo#seperate-way)|
|customDot|`string\|HTMLElement\|TemplateRef`|--|Optional. Custom time point|[Using Time Nodes Individually](demo#seperate-way)|
|extraElement|`string\|HTMLElement\|TemplateRef`|--|Optional. Custom additional element between two time points|[Using Time Nodes Individually](demo#seperate-way)|
|position|`'top'\|'bottom'\|'left'\|'right'`|--|Optional. Position of text or data. If time exists, time is at the opposite position|[Using Time Nodes Individually](demo#seperate-way)|
|timePosition|`'left'\|'bottom'`|--|Optional. Defines the position of the time parameter only when direction is `vertical`|[Using Time Nodes Individually](demo#seperate-way)|
|iconClass|`string`|--|Optional. Additional style class name for the time point|[Using Time Nodes Individually](demo#seperate-way)|
|horizontalAlign|`'center'\|'left'`|`'center'`|Optional. Only when direction is `horizontal`. Sets the content alignment|[Using Time Nodes Individually](demo#seperate-way)|
