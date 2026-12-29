# DevUI Design Tokens

This document defines all design variables of the DevUI component library

## Background Color System

Used to define the background colors of pages and components.

|Variable Name|Usage Description|
|---|---|
|`$devui-global-bg`|Global tinted background|
|`$devui-glass-morphism-bg`|Frosted glass style background color|
|`$devui-global-bg-normal`|Global white background|
|`$devui-base-bg`|Base block background white|
|`$devui-base-bg-dark`|Base block background dark (fixed value)|
|`$devui-block`|Background color of large non-collapsible blocks (e.g. top navigation)|
|`$devui-area`|Background color of collapsible blocks (expanded area)|

## Brand Color System

Defines the product brand primary color and its interaction states.

|Variable Name|Usage Description|
|---|---|
|`$devui-brand`|Brand primary color|
|`$devui-brand-foil`|Brand secondary color, supporting color|
|`$devui-brand-hover`|Brand color highlight (lighter)|
|`$devui-brand-active`|Brand color active color (darker)|
|`$devui-brand-active-focus`|Brand color focus color (much darker)|
|`$devui-contrast`|Brand color contrast color, contrasting color, foil color, second brand color|


## Text Color System

Defines text colors at different levels.

|Variable Name|Usage Description|
|---|---|
|`$devui-text`|Body text|
|`$devui-text-weak`|Weakened body information (accordion child items, table headers)|
|`$devui-aide-text`|Auxiliary text, help information (breadcrumbs)|
|`$devui-aide-text-hover`|Auxiliary text hover color (label text hover)|
|`$devui-aide-text-stress`|Emphasis color in auxiliary text|
|`$devui-placeholder`|Placeholder text|
|`$devui-light-text`|Font color on colored dark backgrounds (fixed)|
|`$devui-dark-text`|Font color on colored light backgrounds (fixed)|

**Hierarchy relationship:**
```
Body (text) → Weakened (text-weak) → Auxiliary (aide-text) → Placeholder (placeholder)
Dark → Medium dark → Medium light → Light
```

## Link Color System

Defines the color states of link text.

|Variable Name|Usage Description|
|---|---|
|`$devui-link`|Link text color|
|`$devui-link-active`|Link text hover/active color|
|`$devui-link-light`|Link text color on dark backgrounds|
|`$devui-link-light-active`|Link hover/active color on dark backgrounds|

## Borders and Dividers

Defines the colors of borders and dividers.

|Variable Name|Usage Description|
|---|---|
|`$devui-line`|Border divider (only for borders)|
|`$devui-dividing-line`|Content divider (divides between content)|

## Status Color System

Defines color identifiers for different statuses.

|Variable Name|Usage Description|
|---|---|
|`$devui-danger`|Failure, error, alarm|
|`$devui-warning`|Warning, type prompt requiring attention|
|`$devui-waiting`|Waiting|
|`$devui-success`|Success, correct|
|`$devui-info`|Notification, general prompt, in progress|
|`$devui-initial`|Initialized, not executed|
|`$devui-unavailable`|Unavailable, disabled state|

## Shadow System

Defines shadow colors for different scenarios.

|Variable Name|Usage Description|
|---|---|
|`$devui-shadow`|Standard shadow color|
|`$devui-light-shadow`|Weakened shadow color|
|`$devui-connected-overlay-shadow`|Shadow color for dropdown menu layers|
|`$devui-feedback-overlay-shadow`|Shadow color for information display layers|
|`$devui-feedback-overlay-backdrop`|Background color of the popup mask layer|
|`$devui-feedback-overlay-light-backdrop`|Background color of the loading mask layer in dark theme|
|`$devui-hover-shadow`|Shadow color for hover layers|
|`$devui-table-column-shadow-color`|Shadow color of fixed columns|

## Constant Blue Series

A fixed blue series unaffected by themes.

|Variable Name|Usage Description|
|---|---|
|`$devui-constant-blue`|Constant blue|
|`$devui-constant-blue-hover`|Constant blue hover state|
|`$devui-constant-blue-active`|Constant blue active state|
|`$devui-constant-blue-disabled`|Constant blue disabled state|
|`$devui-constant-blue-rippling`|Constant blue ripple effect|


## Icon Color System

Defines the color states of SVG icons.

### Line Icons

|Variable Name|Usage Description|
|---|---|
|`$devui-icon-text`|Text icon color (same as body color)|
|`$devui-icon-bg`|SVG icon background color|
|`$devui-icon-fill`|SVG icon gray fill color|
|`$devui-icon-fill-weak`|SVG weakened icon gray fill color|
|`$devui-icon-fill-hover`|SVG icon gray fill hover feedback color|
|`$devui-icon-fill-active`|SVG icon highlight fill color (active state)|
|`$devui-icon-fill-active-hover`|SVG icon highlight fill hover feedback color|

### Shape Icons

|Variable Name|Usage Description|
|---|---|
|`$devui-shape-icon-fill`|SVG shape icon color|
|`$devui-shape-icon-fill-active`|SVG shape icon active color|
|`$devui-shape-icon-fill-hover`|SVG shape icon hover color|
|`$devui-shape-icon-fill-disabled`|SVG shape icon disabled color|

## Form Controls

Defines the styles of form input controls.

|Variable Name|Usage Description|
|---|---|
|`$devui-form-control-line`|Form control border color|
|`$devui-form-control-bg`|Form control background color|
|`$devui-form-control-line-hover`|Form control border hover feedback color|
|`$devui-form-control-line-active`|Form control border active color (focused)|
|`$devui-form-control-interactive-outline`|Form control border active outline shadow color|
|`$devui-form-control-line-active-hover`|Form control border active and hover color|

## List Item Styles

Defines the styles of list items in lists, tables, and so on.

|Variable Name|Usage Description|
|---|---|
|`$devui-list-item-active-bg`|List single-select selected background|
|`$devui-list-item-active-text`|List single-select selected text color|
|`$devui-list-item-active-hover-bg`|List single-select selected hover background (pagination, etc.)|
|`$devui-list-item-hover-bg`|List normal option hover background|
|`$devui-list-item-hover-text`|List normal option hover text color|
|`$devui-list-item-selected-bg`|List multiple-select selected row color (tables, trees)|
|`$devui-list-item-strip-bg`|List zebra stripe color (tables)|

## Disabled State

Defines the styles of the disabled state.

|Variable Name|Usage Description|
|---|---|
|`$devui-disabled-bg`|Disabled background color|
|`$devui-disabled-line`|Disabled border color|
|`$devui-disabled-text`|Disabled text color|
|`$devui-primary-disabled`|Primary button disabled text color|
|`$devui-icon-fill-active-disabled`|SVG icon active state disabled color|

## Special Background Colors

Defines background colors for special scenarios.

|Variable Name|Usage Description|
|---|---|
|`$devui-label-bg`|Default labelized option background color|
|`$devui-connected-overlay-bg`|Background color of the connected popup menu layer|
|`$devui-connected-overlay-line`|Border color of the connected popup menu layer|
|`$devui-fullscreen-overlay-bg`|Background color of the fullscreen popup content layer (modal dialog)|
|`$devui-feedback-overlay-bg`|Background color of the feedback floating layer (toast, popover)|
|`$devui-feedback-overlay-text`|Text color of the feedback floating layer|
|`$devui-embed-search-bg`|Background color of the embedded borderless search box|
|`$devui-embed-search-bg-hover`|Hover background color of the embedded borderless search box|
|`$devui-float-block-shadow`|Special floating layer background color (to be corrected)|
|`$devui-highlight-overlay`|Background color of the partial semi-transparent global overlay|
|`$devui-range-item-hover-bg`|DatePicker range date hover background color|
|`$devui-gray-form-control-bg`|Default background color of the gray-mode input box|
|`$devui-gray-form-control-hover-bg`|Hover background color of the gray-mode input box|
|`$devui-nav-expand-bg`|Background color of the menu expanded area|


## Detailed Status Styles

Defines the border, background, and text color combinations of each status.

### Failure Status

|Variable Name|Usage Description|
|---|---|
|`$devui-danger-line`|Failure border color|
|`$devui-danger-bg`|Failure background color|
|`$devui-danger-text`|Failure text color|

### Warning Status

|Variable Name|Usage Description|
|---|---|
|`$devui-warning-line`|Warning border color|
|`$devui-warning-bg`|Warning background color|
|`$devui-warning-text`|Warning text color|

### Info Status

|Variable Name|Usage Description|
|---|---|
|`$devui-info-line`|Info border color|
|`$devui-info-bg`|Info background color|

### Success Status

|Variable Name|Usage Description|
|---|---|
|`$devui-success-line`|Success border color|
|`$devui-success-bg`|Success background color|
|`$devui-success-text`|Success text color|

### Primary Status

|Variable Name|Usage Description|
|---|---|
|`$devui-primary-line`|Primary border color|
|`$devui-primary-bg`|Primary background color|

### Default Status

|Variable Name|Usage Description|
|---|---|
|`$devui-default-line`|Default border color|
|`$devui-default-bg`|Default background color|

## Border Radius System

|Variable Name|Usage Description|
|---|---|
|`$devui-border-radius`|General border radius|
|`$devui-border-radius-feedback`|Feedback border radius|
|`$devui-border-radius-card`|Card border radius|
|`$devui-border-radius-full`|Full border radius (switches, progress bars, etc.; not yet available externally)|

## Font System

Defines font sizes, weights, and line heights.

### Title Font Sizes

|Variable Name|Usage Description|
|---|---|
|`$devui-font-size-h1-title`|H1 title font size|
|`$devui-font-size-h2-title`|H2 title font size|
|`$devui-font-size-h3-title`|H3 title font size|
|`$devui-font-size-h4-title`|H4 title font size|
|`$devui-font-size-h5-title`|H5 title font size|

### Functional Font Sizes

|Variable Name|Usage Description|
|---|---|
|`$devui-font-size`|Body text, card subtitle|
|`$devui-font-size-card-title`|Card title|
|`$devui-font-size-page-title`|Page title|
|`$devui-font-size-modal-title`|Dialog title, numbers|
|`$devui-font-size-price`|Purchase price|
|`$devui-font-size-data-overview`|Data overview|

### Component Size Font Sizes

|Variable Name|Usage Description|
|---|---|
|`$devui-font-size-icon`|Icon size|
|`$devui-font-size-sm`|Font size when component size='sm'|
|`$devui-font-size-md`|Font size when component size=''|
|`$devui-font-size-lg`|Font size when component size='lg'|

### Font Weights and Line Heights

|Variable Name|Usage Description|
|---|---|
|`$devui-font-title-weight`|Title text weight|
|`$devui-font-content-weight`|Content text weight|
|`$devui-line-height-base`|Standard line height|

## Layer System

**Note:** If a mask exists, the mask is based on the corresponding z-index value - 1.

|Variable Name|Usage Description|
|---|---|
|`$devui-z-index-framework`|Framework elements (header, sideMenu, etc.)|
|`$devui-z-index-drawer`|Drawer panel|
|`$devui-z-index-modal`|Dialog|
|`$devui-z-index-dropdown`|Dropdown menu (compatible; value to be redefined)|
|`$devui-z-index-pop-up`|Prompt information (popover, tooltip, etc.)|
|`$devui-z-index-full-page-overlay`|Full-page overlay elements|

## Common Classes

### devui-link For a-tag text links

```html
<a class="devui-link" href="/get-start" target="_blank">link</a>
```

## Usage Guide

**Using in SCSS:**
   ```scss
   @import '@avenueui/ng-devui/styles-var/devui-var.scss';
   .my-component {
     background-color: $devui-brand;
     color: $devui-text;
    padding: 12px;
     border: 1px solid $devui-line;
   }
   ```

## Best Practices

- Do not arbitrarily add custom border or background styles to layout structures
