# DevUI Design Specification

DevUI is an enterprise-level front-end solution derived from Huawei Cloud practice. Its design style is centered on simplicity, immersion, and flexibility. Through a highly componentized and Token-driven theme system, it is dedicated to solving the consistency and efficiency challenges in mid- and back-office development.

Before using scss variables, import the styles first: `@import '@devui/theme/styles-var/devui-var.scss'`;

## Font Size

|Font-related Variable|Value|Description|
|:---|:---|:---|
|$devui-font-size|14px|Body text, help information, supplementary information|
|$devui-font-size-card-title|16px|Card title|
|$devui-font-size-page-title|16px|Page title|
|$devui-font-size-modal-title|18px|Dialog title, numbers|
|$devui-font-size-icon|16px|Icon size|
|$devui-font-size-sm|12px|Font size of small controls|
|$devui-font-size-md|14px|Font size of medium controls|
|$devui-font-size-lg|14px|Font size of large controls|
|$devui-font-content-weight|normal|Content text weight|
|$devui-line-height-base|1.5|Standard line height|

## Border Radius

|Radius Variable|Radius Value|Description|
|:---|:---|:---|
|$devui-border-radius|6px|General border radius|
|$devui-border-radius-card|8px|Card border radius|

## Spacing

|Spacing (px)|Description|
|:---|:---|
|4|The minimum spacing that should be kept on the desktop, such as between a title and descriptive text, or between vertically arranged radio options.|
|8|Mostly used for spacing between icons and text, between buttons, between checkboxes in a vertical layout, and the vertical spacing between the label text and the text box in a form, etc.|
|12|In DevUI, this is basically only used within built-in component spacing, such as the left and right spacing between the text and the border inside an input box. It is also used for the top padding of the page content area, and the spacing between dividers and the elements before and after them. Rarely used in other self-designed scenarios.|
|16|Mostly used for the top, bottom, left and right spacing between regular cards.|
|20|Mostly used for card padding, the spacing between items in a vertical form layout, as well as the left and right margins of the whole page, and the spacing between content groups.|
|24|Used for tab spacing; rarely used in other self-designed scenarios.|
|32|Mostly used between the individual options of regular tabs.|

## Colors

### Basic Variables

|SCSS Variable|Description|
|:---|:---|
|`$devui-global-bg`|Global background with base color|
|`$devui-glass-morphism-bg`|Frosted glass style background color|
|`$devui-global-bg-normal`|Global white background|
|`$devui-base-bg`|Base block white background|
|`$devui-base-bg-dark`|Base block dark background (fixed)|
|`$devui-brand`|Brand color|
|`$devui-brand-foil`|Brand color auxiliary color, complementary color|
|`$devui-brand-hover`|Brand color highlight (lighter)|
|`$devui-brand-active`|Brand color active (darker)|
|`$devui-brand-active-focus`|Brand color focus (much darker)|
|`$devui-contrast`|Brand color clash color, contrast color, foil color, secondary brand color|
|`$devui-text`|Body text|
|`$devui-text-weak`|Weakened body information (accordion sub-items, table header)|
|`$devui-aide-text`|Auxiliary text, help information (breadcrumb)|
|`$devui-aide-text-hover`|Auxiliary text hover color, used in scenarios such as tag text hover|
|`$devui-aide-text-stress`|Emphasis color within auxiliary text and help information|
|`$devui-placeholder`|Placeholder|
|`$devui-light-text`|Font color on colored dark backgrounds (fixed)|
|`$devui-dark-text`|Font color on colored light backgrounds (fixed)|
|`$devui-link`|Link text color|
|`$devui-link-active`|Link text hover/active color|
|`$devui-link-light`|Link text color on dark backgrounds|
|`$devui-link-light-active`|Link text hover/active color on dark backgrounds|
|`$devui-line`|Border divider, only used for borders|
|`$devui-dividing-line`|Content divider, used to divide content|
|`$devui-block`|Background color of large non-collapsible blocks (e.g. top navigation background color)|
|`$devui-area`|Background color of collapsible blocks (expanded area color)|
|`$devui-danger`|Failure, error, alert|
|`$devui-warning`|Warning, prompts requiring attention|
|`$devui-waiting`|Waiting|
|`$devui-success`|Success, correct|
|`$devui-info`|Notification, general prompt, in progress|
|`$devui-initial`|Initialized, not executed|
|`$devui-unavailable`|Unavailable, disabled state|
|`$devui-shadow`|Shadow color|
|`$devui-light-shadow`|Weakened shadow color|
|`$devui-connected-overlay-shadow`|Shadow color for drop-down menu types|
|`$devui-feedback-overlay-shadow`|Shadow color for information display types|
|`$devui-hover-shadow`|Shadow color for hover types|

### Icons

|SCSS Variable|Description|
|:---|:---|
|`$devui-icon-text`|Text icon color, same as body color|
|`$devui-icon-bg`|svg icon background color|
|`$devui-icon-fill`|svg icon gray fill color|
|`$devui-icon-fill-weak`|svg weakened icon gray fill color|
|`$devui-icon-fill-hover`|svg icon gray fill hover feedback color|
|`$devui-icon-fill-active`|svg icon highlight fill color (active state)|
|`$devui-icon-fill-active-hover`|svg icon highlight fill hover feedback color|
|`$devui-shape-icon-fill`|svg filled icon color|
|`$devui-shape-icon-fill-active`|svg filled icon active color|
|`$devui-shape-icon-fill-hover`|svg filled icon active color|
|`$devui-shape-icon-fill-disabled`|svg filled icon active color|

### Forms

|SCSS Variable|Description|
|:---|:---|
|`$devui-form-control-line`|Form control border color, same as border divider|
|`$devui-form-control-bg`|Form control background color|
|`$devui-form-control-line-hover`|Form control border hover feedback color|
|`$devui-form-control-line-active`|Form control border active color, used for gaining focus|
|`$devui-form-control-interactive-outline`|Outline shadow color of the form control border active color|
|`$devui-form-control-line-active-hover`|Form control border active color, used for focused and hovered states|

### Lists

|SCSS Variable|Description|
|:---|:---|
|`$devui-list-item-active-bg`|Background of the selected single-select list item|
|`$devui-list-item-active-text`|Text used with the background of the selected single-select list item, same as font color on colored dark backgrounds (fixed)|
|`$devui-list-item-active-hover-bg`|Hover feedback color for the background of the selected single-select list item (only used for pagination, etc.)|
|`$devui-list-item-hover-bg`|Hover background of a normal single-select list option|
|`$devui-list-item-hover-text`|Text used with the hover background of a normal single-select list option|
|`$devui-list-item-selected-bg`|Row color for selected multi-select list items, only used for table and tree types|
|`$devui-list-item-strip-bg`|Zebra stripe color for lists, only used for table types|

### Disabled

|SCSS Variable|Description|
|:---|:---|
|`$devui-disabled-bg`|disabled background color|
|`$devui-disabled-line`|disabled border color|
|`$devui-disabled-text`|disabled text color|
|`$devui-primary-disabled`|Disabled state text color of primary buttons|
|`$devui-icon-fill-active-disabled`|Disabled color of the svg icon activated state|

### Special Background Colors

|SCSS Variable|Description|
|:---|:---|
|`$devui-label-bg`|Default background color of label-style options|
|`$devui-connected-overlay-bg`|Background color of popup menu layers with connection points|
|`$devui-connected-overlay-line`|Border color of popup menu layers with connection points|
|`$devui-fullscreen-overlay-bg`|Background color of fullscreen popup content layers (modal dialogs)|
|`$devui-feedback-overlay-bg`|Background color of floating layers of the information feedback type (toast, popover)|
|`$devui-feedback-overlay-text`|Text color used with the background color of floating layers of the information feedback type|
|`$devui-embed-search-bg`|Background color of nested borderless search boxes|
|`$devui-embed-search-bg-hover`|Background color of nested borderless search boxes|
|`$devui-float-block-shadow`|Shadow color of special floating layers (to be corrected)|
|`$devui-highlight-overlay`|Background color of partially translucent global floating layers (e.g. bottom)|
|`$devui-range-item-hover-bg`|Hover feedback background color of dates within a datepicker range|
|`$devui-gray-form-control-bg`|Default background color of input boxes in gray mode|
|`$devui-gray-form-control-hover-bg`|Hover background color of input boxes in gray mode|
|`$devui-nav-expand-bg`|Background color of menu expanded areas|

### Buttons

|SCSS Variable|Description|
|:---|:---|
|`$devui-primary`|Primary button, same as brand color|
|`$devui-primary-hover`|Primary button hover|
|`$devui-primary-active`|Primary button active|
|`$devui-contrast-hover`|Prominent button hover|
|`$devui-contrast-active`|Prominent button active|

### States

|SCSS Variable|Description|
|:---|:---|
|`$devui-danger-line`|Failure border|
|`$devui-danger-bg`|Failure background|
|`$devui-warning-line`|Warning border|
|`$devui-warning-bg`|Warning background|
|`$devui-info-line`|Notification border|
|`$devui-info-bg`|Notification background|
|`$devui-success-line`|Success border|
|`$devui-success-bg`|Success background|
|`$devui-primary-line`|Primary border|
|`$devui-primary-bg`|Primary background|
|`$devui-default-line`|Default border|
|`$devui-default-bg`|Default background|

### Shadow Variables

|SCSS Variable|Description|
|:---|:---|
|`$devui-shadow-length-base $devui-light-shadow;`|Elements directly laid out above the page (card, etc.), the two variables are used together|
|`$devui-shadow-length-slide-left`|Shadow appearing at the right edge when sliding left (dataTable fixed right column sliding left)|
|`$devui-shadow-length-slide-right`|Shadow appearing at the left edge when sliding right (dataTable fixed left column sliding right)|
|`$devui-shadow-length-connected-overlay`|Popup (overlay) layers with connection points (drop-down menus of DatePicker, Cascader, Select, TagsInput, Pagination, etc.)|
|`$devui-shadow-length-hover`|Places involving hover|
|`$devui-shadow-length-feedback-overlay`|Information feedback types (PopOver, Tooltip, Toast, StepsGuide, etc.)|
|`$devui-shadow-length-fullscreen-overlay`|Popup (overlay) layers without connection points (Drawer, Modal, ImagePreview, etc.)|

### Border Radius Variables

|SCSS Variable|Description|
|:---|:---|
|`$devui-border-radius`|General border radius|
|`$devui-border-radius-feedback`|Feedback type border radius|
|`$devui-border-radius-card`|Card border radius|

### Font Variables

|SCSS Variable|Description|
|:---|:---|
|`$font-family`|Font family|
|`$devui-font-size`|Body text, card subtitle|
|`$devui-font-size-card-title`|Card title|
|`$devui-font-size-page-title`|Page title|
|`$devui-font-size-modal-title`|Dialog title, numbers|
|`$devui-font-size-data-overview`|Data overview|
|`$devui-font-size-h1-title`|H1 title font size|
|`$devui-font-size-h2-title`|H2 title font size|
|`$devui-font-size-h3-title`|H3 title font size|
|`$devui-font-size-icon`|Icon size|
|`$devui-font-size-sm`|Used when the component size is 'sm'|
|`$devui-font-size-md`|Used when the component size is ''|
|`$devui-font-size-lg`|Used when the component size is 'lg'|
|`$devui-font-title-weight`|Title text weight|
|`$devui-font-content-weight`|Content text weight|
|`$devui-line-height-base`|Standard line height|

### Z-index Variables

|SCSS Variable|Description|
|:---|:---|
|`$devui-z-index-full-page-overlay`|Fullscreen overlay type elements|
|`$devui-z-index-pop-up`|Prompt type information, popover, tooltip, etc.|
|`$devui-z-index-dropdown`|Drop-down menus, dropdown, etc., kept for compatibility, value to be redefined|
|`$devui-z-index-modal`|Dialog|
|`$devui-z-index-drawer`|Drawer panel|
|`$devui-z-index-framework`|Framework type elements, header, sideMenu, etc.|

### Responsive Behavior

| Device | Resolution | Main Changes |
| --- | --- | --- |
| Mobile phone | < 768px | Standard mobile stacked layout |
| Tablet, foldable screen | 768px - 1023px | Some features hidden/collapsed, horizontal content scrolling adaptation is allowed |
| Tablet | 1024px - 1279px | Basically consistent with the desktop layout; some features hidden/collapsed, horizontal content scrolling adaptation is allowed; some layout margins may need to be adjusted to adapt to screen size changes. |
| Regular PC | 1280px - 1920px and above | Full layout, maximum content width, page-level horizontal content scrolling is not allowed |

## Usage Guide

**Using in SCSS:**

  ```scss
  @import '@devui/theme/styles-var/devui-var.scss';
  .my-component {
    background-color: $devui-brand;
    color: $devui-text;
    padding: 12px;
    border: 1px solid $devui-line;
  }
  ```

## Best Practices

- Do not arbitrarily add custom border or background styles to layout structures
- Prefer using components to reduce custom style implementations
