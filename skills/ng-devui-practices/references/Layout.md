# How to Use

Use it in your module:

```ts
import { LayoutModule } from "@avenueui/ng-devui";
```

In the global styles, import:

```css
@import "@avenueui/ng-devui/devui-layout.css";
```

```html
<h3>Basic</h3>
<d-row>
  <d-col [dSpan]="12">col-12</d-col>
  <d-col [dSpan]="12">col-12</d-col>
</d-row>

<d-row>
  <d-col [dSpan]="8">col-8</d-col>
  <d-col [dSpan]="8">col-8</d-col>
  <d-col [dSpan]="8">col-8</d-col>
</d-row>

<d-row>
  <d-col [dSpan]="6">col-6</d-col>
  <d-col [dSpan]="6">col-6</d-col>
  <d-col [dSpan]="6">col-6</d-col>
  <d-col [dSpan]="6">col-6</d-col>
</d-row>

<h3>Responsive</h3>
<d-row>
  <d-col [dSpan]="{ ss: 12, xs: 6 }">col-12, col-xs-6</d-col>
  <d-col [dSpan]="{ ss: 12, xs: 6 }">col-12, col-xs-6</d-col>
  <d-col [dSpan]="{ ss: 12, xs: 6 }">col-12, col-xs-6</d-col>
  <d-col [dSpan]="{ ss: 12, xs: 6 }">col-12, col-xs-6</d-col>
</d-row>
```

```typescript
import { Component, OnInit } from "@angular/core";

@Component({
  selector: "d-grid-basic",
  templateUrl: "./grid-basic.component.html",
})
export class GridBasicComponent {}
```

## d-row

Grid layout row container. The `dFlex` directive is bound by default, and it is set as a row container. You can use the `dFlex (bound by default), dPace, dGutter, dClass, dStyle` directives for further layout settings.

## d-col

Grid layout column container. It is expected to be a child of `d-row` and has the `dFlex` directive bound by default. You can use the `dFlex (bound by default), dPace, dGutter, dClass, dStyle` directives for further layout settings.

### d-col Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|dSpan|[`DResponseParameter`](#dresponseparameter)`<[0 - 24] \|'auto'>`|--|Sets the number of grid columns occupied (0 - 24)|[Grid Basic Usage](demo#basic-usage)|
|dOffset|[`DResponseParameter`](#dresponseparameter)`<[0 - 24]>`|--|Sets the number of grid columns for element offset (0 - 24)|[Left/Right Offset](demo#offset)|

## dFlex

A directive for quickly setting `Flex` layout properties. It is bound to the `d-row` and `d-col` containers by default, and can also be used on any other element that needs a `flex` layout.

### dFlex Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|dFlex|[`DResponseParameter`](#dresponseparameter)`<number \|string>`|--|Sets the element's flex property|[Flex Usage](demo#flex)|
|dFlexContainer|`'row' \|'column'`|--|Sets whether the element is a flex container and sets the child element arrangement direction|[Flex Usage](demo#flex)|
|dAlign|[`DResponseParameter`](#dresponseparameter)`<`[`DAlign`](#dalign)`>`|--|Sets the cross-axis alignment of child elements|[Alignment](demo#align-justify)|
|dJustify|[`DResponseParameter`](#dresponseparameter)`<`[`DJustify`](#djustify)`>`|--|Sets the main-axis alignment of child elements|[Alignment](demo#align-justify)|
|dAlignSelf|[`DResponseParameter`](#dresponseparameter)`<`[`DAlignSelf`](#dalignself)`>`|--|Sets the element's own cross-axis alignment|[Alignment](demo#align-justify)|
|dOrder|[`DResponseParameter`](#dresponseparameter)`<[0 - 24]>`|--|Sets the element order (0 - 24)|[Order](demo#order)|

## dSpace

Controls the spacing between child elements by setting their margin values.

### dSpace Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|dSpace|[`DResponseParameter`](#dresponseparameter)`<number \|[number, number]>`|--|Sets the spacing value between child elements|[Grid Spacing (Space)](demo#space)|
|dSpaceDirection|[`DResponseParameter`](#dresponseparameter)`<'vertical' \|'horizontal'>`|'vertical'|Sets the default spacing direction|[Grid Spacing (Space)](demo#space)|

## dGutter

Controls the spacing between child elements by setting their padding values.

### dGutter Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|dGutter|[`DResponseParameter`](#dresponseparameter)`<number \|[number, number]>`|--|Sets the spacing value between child elements|[Grid Spacing (Gutter)](demo#gutter)|
|dGutterDirection|[`DResponseParameter`](#dresponseparameter)`<'vertical' \|'horizontal'>`|'horizontal'|Sets the default spacing direction|[Grid Spacing (Gutter)](demo#gutter)|
|dGutterNoOuter|[`DResponseParameter`](#dresponseparameter)`<boolean>`|false|Sets whether to eliminate the outer margin produced on the overall layout by the padding set on child elements|[Spacing (Common)](demo#space-gutter)|

## dClass

You can use [dClass] to bind `class` names to elements; it supports responsive mode and `class` merging across different breakpoints.

### dClass Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|dClass|[`DResponseParameter`](#dresponseparameter)`<string[]>`|--|Sets the required array of class names|[Responsive Class](demo#class)|

## dStyle

You can use [dStyle] to bind `style` names to elements; it supports responsive mode and `style` merging across different breakpoints.

### dStyle Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|dStyle|[`DResponseParameter`](#dresponseparameter)`<styleObject>`|--|Sets the required array of class names|[Responsive Style](demo#style)|

## d-layout

Layout container; it can be combined with `d-header`, `d-content`, `d-footer`, and `d-aside` to implement a layout;
The following elements can be nested under `d-layout`: `d-header`, `d-content`, `d-aside`, `d-layout`.

## d-header

Top layout; it can only be placed inside a `d-layout` container and serves as the top part of the `d-layout` container.
Default height: 40px.

## d-footer

Bottom layout; it can only be placed inside a `d-layout` container and serves as the bottom part of the `d-layout` container.

## d-content

Content container; it can only be placed inside a `d-layout` container and serves as the content between `d-header` and `d-footer` of the `d-layout` container.

## d-aside

Sidebar; it can only be placed inside a `d-layout` container and serves as the sidebar part of the `d-layout` container.

## Interfaces & Type Definitions

### DJustify

```ts
export type DJustify = "start" | "end" | "center" | "around" | "between";
```

### DAlign

```ts
export type DAlign = "start" | "center" | "end" | "baseline" | "stretch";
```

### DAlignSelf

```ts
export type DAlignSelf = "start" | "center" | "end" | "baseline" | "stretch";
```

### DBreakpointsMap

```ts
export const DBreakpointsMap = {
  ss: 0,
  ms: 360,
  mm: 768,
  ml: 1024,
  xs: 1280,
  sm: 1440,
  md: 1600,
  lg: 1760,
  xl: 1920,
};
```

### DResponseParameter

```ts
export type DResponseParameter<T> =
  | T
  | {
      ss?: T;
      ms?: T;
      mm?: T;
      ml?: T;
      xs?: T;
      sm?: T;
      md?: T;
      lg?: T;
      xl?: T;
    };
```
