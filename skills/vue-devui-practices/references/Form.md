# Form

A form with data collection, validation and submission capabilities, including checkboxes, radio buttons, input boxes, drop-down select boxes and other elements.

## Basic Usage

A horizontal layout is provided by default, and the `data` parameter is used to set the form data.

```vue
<template>
  <d-form :data="formModel">
    <d-form-item field="name" label="Name" help-tips="This is the plan name." extra-info="Enter a short name that meets reading habits.">
      <d-input v-model="formModel.name" />
    </d-form-item>
    <d-form-item field="description" label="Description">
      <d-textarea v-model="formModel.description" />
      <template #helpTips>This is the description.</template>
    </d-form-item>
    <d-form-item field="select" label="Select">
      <d-select v-model="formModel.select" :options="selectOptions" />
    </d-form-item>
    <d-form-item field="radio" label="Radio">
      <d-radio-group direction="row" v-model="formModel.radio">
        <d-radio value="0">Manual execution</d-radio>
        <d-radio value="1">Daily execution</d-radio>
        <d-radio value="2">Weekly execution</d-radio>
      </d-radio-group>
    </d-form-item>
    <d-form-item field="switch" label="Switch">
      <d-switch v-model="formModel.switch"></d-switch>
    </d-form-item>
    <d-form-item field="executionDay" label="Execution day">
      <d-checkbox-group v-model="formModel.executionDay" label="Execution day" direction="row">
        <d-checkbox label="Mon" value="Mon" />
        <d-checkbox label="Tue" value="Tue" />
        <d-checkbox label="Wed" value="Wed" />
        <d-checkbox label="Thur" value="Thur" />
        <d-checkbox label="Fri" value="Fri" />
        <d-checkbox label="Sat" value="Sat" />
        <d-checkbox label="Sun" value="Sun" />
      </d-checkbox-group>
    </d-form-item>
    <d-form-operation>
      <d-button variant="solid">Submit</d-button>
      <d-button>Cancel</d-button>
    </d-form-operation>
  </d-form>
</template>

<script setup>
import { reactive } from 'vue';

let formModel = reactive({
  name: '',
  description: '',
  select: 'Options2',
  radio: '0',
  switch: true,
  executionDay: [],
});
const selectOptions = reactive(['Options1', 'Options2', 'Options3']);

</script>
```

### Form Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|data|`object`|{}|Required, form data|
|layout|`'horizontal' \|'vertical'`|'horizontal'|Optional, sets the form arrangement|
|label-size|`'sm' \|'md' \|'lg'` \|`number`|'md'|Optional, sets the width of the label; defaults to 100px, sm corresponds to 80px, lg corresponds to 150px; other widths beyond the built-in sizes can be set, in px|
|label-align|`'start' \|'center' \|'end'`|'start'|Optional, sets the label alignment in horizontal layout|
|rules|[FormRules](#formrules)|--|Optional, sets the form validation rules|
|message-type|[MessageType](#messagetype)|'popover'|Optional, sets the display mode of validation messages|
|pop-position|[PopPosition](#popposition)|['right','bottom']|Optional, when messages are displayed as a popover, the popover expand direction|
|pop-class|`string`|''|Optional, the class added to the popover when messages are shown as a popover|
|pop-append-to-body|`boolean`|true|Optional, when messages are displayed as a popover, whether to render the popup layer in the body|
|validate-on-rule-change|`boolean`|false|Optional, whether to trigger validation immediately after rules change|
|show-feedback|`boolean`|false|Optional, whether to show the validation result feedback icon|
|disabled|`boolean`|false|Optional, whether to disable all components in the form.|
|size|`'sm' \|'md' \|'lg'`|--|Optional, used to control the size of the components in the form|
|style-type|`'default' \|'gray'`|'default'|Optional, sets the form to gray form|
|append-to-body-scroll-strategy|`'close' \|'reposition'`|'reposition'|Optional, when messages are displayed as a popover, the popover handling strategy when scrolling; the default strategy follows the host to move; the `close` strategy closes when scrolling|
|scroll-to-error|`boolean`|false|Optional, whether to automatically scroll to the first validation failure position after validation fails|
|hide-beyond-view-tip|`boolean`|true|Optional, whether not to show the tooltip when a form item fails validation and is not in the visible area|

### Form Events

|Event|Callback Parameters|Description|
|:---|:---|:---|
|validate|`Function(field: string, isValid: boolean, message: string) => void`|Triggered after a form item is validated|

### Form Methods

|Method|Type|Description|
|:---|:---|:---|
|validate|`(callback?: FormValidateCallback) => Promise`|Form validation function|
|validateFields|`(fields?: string[], callback?: FormValidateCallback) => Promise`|Validates the specified fields|
|resetFields|`(fields?: string[]) => void`|Resets the form item values and removes the validation results|
|clearValidate|`(fields?: string[]) => void`|Clears the validation results; the parameter is the `field` of the form item to clear, all by default|
|getValidateState|`(fields?:string[]) => FormValidateResult`|Gets the validation result of the specified form items, all form items by default|

### Form Slots

|Slot|Description|
|:---|:---|
|default|Wraps the entire form content|

### FormItem Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|label|`string`|--|Optional, the name of the form item|
|field|`string`|''|Optional, specifies the field to validate when validating the form; this property is required when validating the form|
|required|`boolean`|false|Optional, whether the form option is required|
|rules|[FormRuleItem \|FormRuleItem[]](#formruleitem)|--|Optional, validation rules of the form item|
|message-type|`'popover' \|'text' \|'none'`|--|Optional, same usage as the parent component's `message-type` parameter; takes precedence over the parent component and inherits the parent component's value by default|
|pop-position|[PopPosition](#popposition)|--|Optional, same usage as the parent component's `pop-position` parameter; takes precedence over the parent component and inherits the parent component's value by default|
|pop-class|`string`|''|Optional, same usage as the parent component's `pop-class` parameter; takes precedence over the parent component and inherits the parent component's value by default|
|show-feedback|`boolean`|--|Optional, whether to show the validation result feedback icon; takes precedence over the parent component and inherits the parent component's value by default|
|help-tips|`string \|`[HelpTips](#helptips)|''|Optional, help guidance tooltip content of the form item; an empty string means no tooltip content is set; an object type parameter can be passed to customize the style, expand direction, etc. of the tooltip content.|
|extra-info|`string`|''|Optional, additional information, generally used to supplement the description of the form option|
|feedback-status|`'success' \|'error' \|'pending'`|--|Optional, manually specifies the current control state feedback|

### FormItem Properties & Methods

|Method|Type|Description|
|:---|:---|:---|
|validateState|`'' \|'error' \|'pending' \|'success'`|Validation state of the form item|
|validate|`(trigger: string) => Promise`|Form validation function|
|resetField|`() => void`|Resets the form item value and removes the validation results|
|clearValidate|`() => void`|Clears the validation results|

### FormItem Slots

|Slot|Description|
|:---|:---|
|default|Wraps the input control of a single form item|
|label|Customizes the name of the form item|
|extraInfo|Customizes the additional information of the form item|
|helpTips|Customizes the tooltip of the form item|
|errorMessage|Customizes the content when form validation fails|

### Form Type Definitions

#### FormRules

```ts
type FormRules = Partial<Record<string, Array<FormRuleItem>>>;
```

#### PopPosition

```ts
type PopPosition =
  | 'top'
  | 'right'
  | 'bottom'
  | 'left'
  | 'top-start'
  | 'top-end'
  | 'right-start'
  | 'right-end'
  | 'bottom-start'
  | 'bottom-end'
  | 'left-start'
  | 'left-end';
```

#### FormValidateCallback

For the `ValidateFieldsError` type, refer to [async-validator](https://github.com/yiminghe/async-validator).

```ts
type FormValidateCallback = (isValid: boolean, invalidFields?: ValidateFieldsError) => void;
```

#### FormValidateResult

```ts
type FormValidateResult = Array<{
  field: string;
  validateState: '' | 'error' | 'pending' | 'success';
}>;
```

### FormItem Type Definitions

#### FormRuleItem

For the `RuleItem` type, refer to [async-validator](https://github.com/yiminghe/async-validator).

```ts
interface FormRuleItem extends RuleItem {
  trigger?: Array<string>;
}
```

#### HelpTips

```ts
interface HelpTips {
  content: string; // Tooltip content
  position?: PopPosition[]; // Expand direction
  trigger?: 'hover' | 'click'; // Trigger mode
  popType?: string; // Tooltip type
  maxWidth?: number; // Maximum width, in px
}
```

## Best Practices

- The validation error tooltip should be centered above or centered on the right; the principle for choosing is the area with the most free space
