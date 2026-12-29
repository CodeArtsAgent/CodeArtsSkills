---
name: ng-devui-practices
description: Use when developing frontend Angular projects, to build frontend pages with ng-devui components. Trigger this skill when the user needs DevUI components, asks how to use components, needs component API documentation, or needs a UI component solution in an Angular project.
---

# Angular DevUI

## Overview

This skill provides complete documentation support for the ng-devui component library when developing Angular projects. By reading the component docs in the references directory, it gives users accurate component APIs, usage examples, and best practices.

## Quick Start

### 1. Identify the component needs

Identify the DevUI components to use based on the user's requirements:

| Component category | Component list |
|---|---|
| **Basic components** | Button, Input, Checkbox, Radio, Select, Switch, Slider, Rate, ColorPicker, Upload |
| **Form components** | Form, DatePicker, TimePicker, RangeTimePicker, InputNumber, Textarea, Cascader, TreeSelect, Transfer |
| **Navigation components** | Menu, Tabs, Breadcrumb, Steps, Anchor |
| **Data display** | DataGrid, Tree, Card, List, Tag, Badge, Avatar, Popover, Progress, Statistic |
| **Feedback components** | Modal, Drawer, Notification, Alert, Loading |
| **Layout components** | Layout, Splitter, Collapse |
| **Chart components** | LineChart, BarChart, PieChart, RadarChart, GaugeChart, FunnelChart |
| **Plus components** | RuledPagination, NoData, CategorySearch, BatchOp, TableToolbar |

### 2. Get the component documentation

Use the Read tool to read the corresponding component doc as needed:

```
references/{component-name}.md
```

For example:
- Button component: `references/Button.md`
- Modal component: `references/Modal.md`
- Table component: `references/DataGrid.md`

**Important**: If no matching component doc is found in the references directory, refer to the design spec in `references/designTokens.md` and implement the component yourself.

### 3. Get the design spec and variables

When developing pages, you must follow the DevUI design spec. Read `references/designTokens.md` to get the complete design spec and style variables.

```scss
@import '@avenueui/ng-devui/styles-var/devui-var.scss';
```

### 4. Generate the page based on component docs and best practices

Provide based on the docs:
- Component introduction and applicable scenarios
- Basic usage examples
- Props parameter descriptions
- Events descriptions
- Slots descriptions
- Methods descriptions
- Component best practices

## Component Usage

### Basic conventions

**Component import**
Import in the module:
```ts
import { ButtonModule } from '@avenueui/ng-devui/button';
@NgModule({
  imports: [
    CommonModule,
    ButtonModule,
    TranslateModule,
  ],
  exports: [],
  declarations: [],
})
export class YourComponentModule {}
```

```html
<template>
  <d-button>{{ 'Button' }}</d-button>
  <input dTextInput placeholder="Please Enter" id="textInput" />
</template>
```

**Naming conventions**:
- Component tags: `d-` prefix (e.g. `<d-button>`)
- Directive components: dPopover, dTextInput, etc.
- Props: Camel Case (e.g. `[showLoading]="false"`)
- Events: bracket binding, e.g. `(click)="handleClick($event)"`

**Common Props**:
- `size`: component size (lg/md/sm/xs)
- `disabled`: disabled state
- `loading`: loading state
- `ngModel`: two-way binding

## Core coding principles
- Core behavior is effective and meets requirements
- All mandatory references have been read and applied
- Follow SFC structure and template rules
- Clear data flow: in most cases data flows down (Props down) and events flow up (Events up)
- Modular feature design; split out functions or manage in separate files when necessary to improve maintainability
- CSS follows BEM naming; property values use devui scss variables; do not override component styles
- Prefer implementing icons with the Icon component; see `references/Icon.md` (except the Button component, use the icon parameter)
- Prefer implementing UI interactions; when a feature is not implemented, use console.log to print placeholder info

## Resources

### references/

**Component docs**: each doc contains:
- Component introduction and usage
- Props parameter descriptions
- Events descriptions
- Slots descriptions
- Methods descriptions
- TypeScript type definitions
- Best practices

When using, read the corresponding doc by component name, e.g. read `references/Button.md` when you need Button component info.

**Design spec docs (1)**:
- `references/designTokens.md`: DevUI design spec, including design variables such as font size, color, shadow, and corner radius

## Best Practices

- Only read the component docs the user actually needs, and read the designTokens file
- Use existing scss variables for fonts and colors; do not construct non-existent variables; do not use variables for margins
- When no off-the-shelf component exists, refer to the design spec and implement it yourself, ensuring a consistent style
- When a button action is disabled, use the `Popover` component to show the reason for disabling on hover
- When displaying data text, use styles to handle text overflow
- Use the search component for search boxes, not Input
- Do not add background colors arbitrarily
- When describing copy, use the translate pipe and import the TranslateModule module;
