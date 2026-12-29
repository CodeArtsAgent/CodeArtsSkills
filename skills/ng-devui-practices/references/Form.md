# Form

## How to Use

Import it in the module:

```ts
import { FormModule } from "@avenueui/ng-devui/form";
```

If you need to use NgForm, import:

```ts
import { FormsModule } from "@angular/forms";
```

```html
<div>
  <form dForm [layout]="layoutDirection" ngForm>
    <d-form-item>
      <d-form-label
        [required]="true"
        [hasHelp]="true"
        [helpTips]="'This is the plan name.'"
        >Name</d-form-label
      >
      <d-form-control>
        <div>
          <input dTextInput autocomplete="off" name="userName" />
        </div>
      </d-form-control>
    </d-form-item>
    <d-form-item>
      <d-form-label [required]="true">Select</d-form-label>
      <d-form-control>
        <d-select
          [options]="selectOptions"
          name="select1"
          [filterKey]="'label'"
          [(ngModel)]="formData.selectValue"
        ></d-select>
      </d-form-control>
    </d-form-item>
    <d-form-item>
      <d-form-label>Radio</d-form-label>
      <d-form-control>
        <d-radio-group
          name="schedule"
          [direction]="'row'"
          [(ngModel)]="formData.radioValue"
        >
          <d-radio
            *ngFor="let option of radioOptions"
            [name]="'schedule'"
            [value]="option.id"
          >
            {{ option.label }}
          </d-radio>
        </d-radio-group>
      </d-form-control>
    </d-form-item>
    <d-form-operation>
      <d-button
        bsStyle="primary"
        circled="true"
        >Submit</d-button
      >
      <d-button bsStyle="common" circled="true">Cancel</d-button>
    </d-form-operation>
  </form>
</div>
```

```typescript
import { Component, OnInit } from "@angular/core";
import { FormLayout } from "@avenueui/ng-devui/form";

@Component({
  selector: "d-form-demo-base",
  templateUrl: "./basic.component.html",
})
export class BasicComponent implements OnInit {
  layoutDirection: FormLayout = FormLayout.Vertical;

  constructor() {}
  disabled: false;
  labelList = [
    {
      id: 1,
      label: "Option1",
    },
  ];
  addedLabelList = [];
  selectOptions = [
    {
      id: 1,
      label: "Option1",
    },
  ];
  radioOptions = [
    {
      id: 10,
      label: "Manual execution",
    },
  ];
  checkboxOptions = [
    { id: "1", label: "Mon", checked: true },
    { id: "2", label: "Tue" },
  ];
  formData = {
    inputValue: "",
    textareaValue: "",
    selectValue: this.selectOptions[1],
    multipleSelectValue: [this.selectOptions[1], this.selectOptions[2]],
    multipleSelect2Value: [this.selectOptions[1], this.selectOptions[2]],
    radioValue: {},
    toggleValue: false,
    singDateValue: "",
    multiDateValue: {
      startDate: "",
      endDate: "",
    },
    inputValue2: "",
    singDateValue2: "",
  };

  ngOnInit() {
    this.multipleSelect2DemoConfig = {
      key: "multipleSelect-demo2",
      label: "Options(Multiple selection with delete)",
      isSearch: true,
      multiple: "true",
      labelization: { enable: true, labelMaxWidth: "120px" },
      options: this.selectOptions,
    };
  }

  transferToTarget(data) {
    console.log(data);
  }

  transferToSource(data) {
    console.log(data);
  }

  onChange(event) {
    this.disabled = event;
  }
}
```

## dForm

### dForm Parameters

| Parameter    | Type                                  | Default      | Description                                                                                              |
| ------------ | ------------------------------------- | ------------ | -------------------------------------------------------------------------------------------------------- |
| layout       | `'horizontal'\|'vertical'\|'columns'` | 'horizontal' | Optional. Sets the arrangement of the form                                                               |
| labelSize    | `'sm' \|'' \|'lg'`                    | ''           | Optional. Sets the width occupied by the label; 100px by default; 'sm' corresponds to 80px and 'lg' to 150px |
| labelAlign   | `'start' \|'center' \|'end'`          | 'start'      | Optional. Sets the label alignment in horizontal layout                                                  |
| dHasFeedback | `boolean`                             | false        | Optional. Sets whether the current form displays feedback icons                                          |
| formSpacing  | `'compact' \|''`                      | ''           | Optional. Sets the spacing and size of elements in the current form                                      |

### dForm Events

| Parameter | Type                                                                                                                                                                       | Description                                                                |
| ------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| dSubmit | `EventEmitter<{valid: boolean, directive:`[`DFormGroupRuleDirective`](#dformgroupruledirective) `\|AbstractControlDirective}, errors: {[key: string]: ValidationErrors}>` | Optional. The response event when submission is triggered by an element bound with dFormSubmit |

## d-form-item

### d-form-item Parameters

| Parameter    | Type      | Default | Description                                                        |
| ------------ | --------- | ------- |
| dHasFeedback | `boolean` | false   | Optional. Sets whether the current formControl displays feedback icons |

## d-form-label

### d-form-label Parameters

| Parameter             | Type               | Default | Description                                                                                     |
| --------------------- | ------------------ | ------- | ----------------------------------------------------------------------------------------------- |
| required              | `boolean`          | false   | Optional. Whether the form option is required                                                   |
| hasHelp               | `boolean`          | false   | Optional. Whether the form item needs a help guide                                              |
| helpTips              | `string`           | ''      | Optional. The help guide hint content of the form item; must be used with `hasHelp`             |
| customHelpTipTemplate | `TemplateRef<any>` | ''      | Optional. Custom hint template; must be used with `hasHelp`                                     |

## d-form-control

### d-form-control Parameters

| Parameter      | Type                                | Default | Description                                                                  |
| -------------- | ----------------------------------- | ------- | ---------------------------------------------------------------------------- |
| extraInfo      | `string \|TemplateRef<any>`         | --      | Optional. Additional information, generally used to supplement the description of form options |
| feedbackStatus | `"error" \| "pending" \| "success"` | --      | Optional. Manually specifies the current control status feedback             |
| suffixTemplate | `TemplateRef<any>`                  | --      | Optional. An icon template can be passed in as the input box suffix          |

## dFormSubmit

- Specifies, in `<form>` (which must be bound with dForm), the element that triggers `submit`.
- The trigger event can be set (defaults to 'click'), e.g. `dFormSubmit="dblclick"` sets the element to trigger `submit` on double-click.

### dFormSubmit Parameters

| Parameter       | Type     | Default | Description                                                                        |
| --------------- | -------- | ------- | ----------------------------------------------------------------------------------- |  |
| dFormSubmit     | `string` | 'click' | Optional. Configures the event name used to trigger submit                          |
| dFormSubmitData | `any`    | --      | Optional. Configures the data to pass with the dSubmit callback event, which can be used in scenarios where multiple buttons need to be distinguished |

## dValidateRules Form Validation

### Positioning

- DevUI form validation is based on Angular Form and is fully compatible with reactive forms and template-driven forms. It aims to encapsulate and simplify form validation logic; you only need to configure simple rules, and validation messages and validation state management are handled automatically by DevUI Form.

### How to Use Form Validation

- Bind `dValidateRules` on your element and pass in the rules you need to configure:

```html
<input [(ngModel)]="name" [dValidateRules]="yourRules" />
```

### dValidateRules Parameters

| Parameter          | Type                                | Description                            |
| ------------------ | ----------------------------------- | -------------------------------------- |
| dValidateRules     | [`DValidateRules`](#dvalidaterules) | Required. Configures your validation rules |
| dValidatePopConfig | [`DPopConfig`](#dpopconfig)         | Optional. popover hint configuration    |

### dValidateSyncKey Parameters

Coordinated form validation.

| Parameter        | Type     | Default | Description                                                                                                                       |
| ---------------- | -------- | ------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| dValidateSyncKey | `string` | --      | Required. Configures a unique key. Form elements with the same key trigger validation at the same time when the value of one of them changes. Supports reactive and template-driven forms |

## Packaged Validation Rules

### Usage

```typescript
import { DValidators } from '@avenueui/ng-devui/form/validator-directive/validators';
import { DValidateRules } from '@avenueui/ng-devui/form/validator-directive/validate.type';

const validateRules: DValidateRules = {
  errorStrategy: 'dirty',
  validators: [
      {
        required: true,
        message: this.translate.instant('notice_url_empty'),
      },
      {
        maxlength: WEBHOOK_ADDR_MAX,
        message: this.translate.instant('notice_url_length', { num: WEBHOOK_ADDR_MAX }),
      },
      {
        pattern: WEBHOOK_ADDR_REG, // Regular expression validation
        message: this.translate.instant('notice_url_rule'),
      },
      {
        validator: (value: string) => {
          return this.userIdValidator(value);// Custom validation function
        },
      },
    ],
};

  // Returning a string means validation fails and that message is displayed; returning null means validation passes
  userIdValidator(value): string | null {
    if (!value) {
      return null;
    }
    if (userIdArray.length > 100) {
      return this.translate.instant('notification_userid_num');
    }
    return null;
  }
```

```html
<!-- Can be used with any form component -->
<input dTextInput [(ngModel)]="name" [dValidateRules]="validateRules"/>
```

## Interface & Type Definitions

### DValidateRules

```ts
export type DValidateRules =
  | {
      validators?: DValidateRule[]; // Synchronous validation rules

      asyncValidators?: DAsyncValidateRule[]; // Asynchronous validation rules

      asyncDebounceTime?: number; // debounceTime of the asynchronous validator (in ms), default 300

      errorStrategy?: DValidationErrorStrategy; // error update strategy, default 'dirty'

      message?: string | { [key: string]: string } | templateRef<any>; // Uniformly configured message; if a validation rule does not configure a message, the uniform message is used. The message template is only effective under popover

      messageShowType?: "popover" | "text" | "none";

      // When the message is displayed as a popover, sets the popup direction of the popover content, default ['right', 'bottom']
      popPosition?:
        | "top"
        | "right"
        | "bottom"
        | "left"
        | ("top" | "right" | "bottom" | "left")[];
    }
  | DValidateRule[]; // If only synchronous validation rules are needed, an array of synchronous validation rules can be passed
```

### DValidateRule

```TS
export interface DValidateRule { // Defines synchronous validation rules

  id ?: string; // The current rule id, uniquely identifying the current rule; the form message mechanism uses it as the key

  validator ?: DValidatorFn | ValidatorFn; // The validator; compatible with Angular native validators (isNgValidator must be set to true)

  message ?: string | { [key: string]: string }  | templateRef<any>;  // The hint message returned when validation fails. An internationalization entry object can be returned, where the key is the corresponding language key and the default key is 'default'. The message template is only effective under popover

  errorStrategy ?: DValidationErrorStrategy;  // The error update strategy of the current rule, default 'dirty'

  priority ?: number;  // The priority of the current rule. When several validations fail at the same time, the message of the higher priority rule is displayed first; default 0

  isNgValidator ?: boolean; // Indicates whether the current validator is an Angular native validator

  // This is a universal matching key. You can use the validator keys provided by default, or quickly set your custom rule key (one that does not conflict with default keys & reserved words is recognized as your current id)
  [id: string]: [id: string]: boolean | number | string | { [key: string]: string } | RegExp | DValidatorFn | ValidatorFn | undefined;
}
```

### DAsyncValidateRule

```TS
export interface DAsyncValidateRule { // Defines asynchronous validation rules
  id ?: string;
  validator ?: DAsyncValidatorFn | AsyncValidatorFn;
  message ?: string | { [key: string]: string };
  errorStrategy ?: DValidationErrorStrategy;
  priority ?: number;
  isNgValidator ?: boolean;
  [id: string]: boolean | number | string | { [key: string]: string } | RegExp | DAsyncValidatorFn | AsyncValidatorFn | undefined;
}
```

### DValidationErrorStrategy

- pristine: an error message is thrown whenever a validation rule fails; dirty: an error message is thrown only when a validation rule fails and the state is dirty

```TS
export type DValidationErrorStrategy = 'pristine' | 'dirty';
```

### DValidatorFn

- Defines a DevUI Form synchronous validator: returning a boolean indicates whether the current rule passes
- If string|null is returned, null means pass; if the current rule does not set a message, the returned string is used as the current rule message

```TS
export type DValidatorFn = (value: any) => boolean | string | { [key: string]: string } | null;
```

### DAsyncValidatorFn

- Defines a DevUI Form asynchronous validator: similar to synchronous rules, except that your function needs to return an Observable object

```TS
export type DAsyncValidatorFn = (value: any) => Observable<boolean | string | { [key: string]: string } | null>;
```

### DPopConfig

```TS
export type DPopConfig = {
  popMaxWidth?: number;
  scrollElement?: Element;
  zIndex?: number;
  showAnimation?: boolean;
  offsetX?: number;
  offsetY?: number;
  autoHideCoefficient?: number;
}
```

## Best Practices

- When clicking form save triggers an asynchronous API, the save button should be disabled and show a loading state
- The validation error prompt is centered at the top or centered on the right; the choice is based on where there is the most free space
- Except for required and max/min length validations, all other form validations use custom functions for validation with custom prompts
- Use regular expressions for validation
