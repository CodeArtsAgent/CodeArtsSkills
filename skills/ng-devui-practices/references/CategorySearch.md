# How to Use

Import it in the module:

```ts
import { CategorySearchModule } from "@avenueui/ng-devui/category-search";
```

```html
<d-category-search
  [category]="category"
  [selectedTags]="selectedTags"
  [searchKey]="'basic'"
  [defaultSearchField]="defaultSearchField"
  [toggleEvent]="toggleEvent"
  [filterNameRules]="rules"
  [placeholderText]="'Click here to choose a filter condition'"
  (searchEvent)="searchEvent($event)"
  (createFilterEvent)="createFilter($event)"
  (searchKeyChange)="searchKeyChange($event)"
  (selectedTagsChange)="selectedTagsChange($event)"
  (clearAllEvent)="clearAllEvent($event)"
></d-category-search>
```

```typescript
import { Component } from "@angular/core";
import { ICategorySearchTagItem } from "@avenueui/ng-devui/category-search";
import { cloneDeep } from "@baize/wdk";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  category: ICategorySearchTagItem[] = [
    {
      label: "status",
      field: "status",
      type: "radio",
      group: "Basic",
      filterKey: "status",
      options: [
        {
          status: "new",
        },
        {
          status: "developing",
        },
        {
          status: "completed",
          disabled: true,
        },
        {
          status: "under acceptance",
        },
        {
          status: "closed-loop",
        },
      ],
    },
    {
      label: "creator",
      field: "creator",
      type: "radio",
      group: "Personnel-related",
      filterKey: "name",
      options: [
        {
          name: "Jack",
        },
        {
          name: "Tom",
        },
        {
          name: "Jerry",
        },
      ],
    },
    {
      label: "create time",
      field: "creatTime",
      type: "dateRange",
      group: "Time-related",
      showTime: true,
    },
    {
      label: "modified time",
      field: "modifiedTime",
      type: "dateRange",
      group: "Time-related",
      showTime: false,
    },
    {
      label: "role",
      field: "role",
      type: "radio",
      group: "User-defined",
      filterKey: "role",
      options: [
        {
          role: "Admin",
        },
        {
          role: "User",
        },
        {
          role: "Guest",
        },
      ],
    },
    {
      label: "checker",
      field: "checker",
      type: "checkbox",
      group: "Personnel-related",
      filterKey: "name",
      showSelectAll: true,
      options: [
        {
          name: "Jack",
        },
        {
          name: "Tom",
          disabled: true,
        },
        {
          name: "Jerry",
        },
      ],
    },
    {
      label: "committer",
      field: "committer",
      type: "checkbox",
      group: "Personnel-related",
      filterKey: "name",
      options: [
        {
          name: "Jack",
        },
        {
          name: "Tom",
        },
        {
          name: "Jerry",
        },
      ],
    },
    {
      label: "tag",
      field: "tag",
      type: "label",
      group: "Basic",
      filterKey: "label",
      colorKey: "color",
      options: [
        {
          label: "Bug",
          color: "#f66f6a",
          disabled: true,
        },
        {
          label: "Epic",
          color: "#5e7ce0",
        },
        {
          label: "Story",
          color: "#50d4ab",
        },
      ],
    },
    {
      label: "release version",
      field: "releaseVersion",
      type: "textInput",
      group: "Basic",
      maxLength: 10,
      validateRules: [
        { required: true },
        { whitespace: true },
        { minlength: 3 },
        { maxlength: 10 },
        {
          pattern: /^[0-9.]+$/,
          message: {
            "zh-cn": "Only digits are allowed",
            "en-us": "The value can contain only digits.",
            default: "Only digits are allowed",
          },
        },
      ],
    },
    {
      label: "commit number",
      field: "commitNumber",
      type: "numberRange",
      group: "User-defined",
      min: {
        left: 0,
      },
      max: {
        left: 30,
        right: 50,
      },
      step: {
        left: 2,
        right: 3,
      },
      placeholder: {
        left: "min",
        right: "max",
      },
    },
    {
      label: "module",
      field: "module",
      type: "treeSelect",
      group: "User-defined",
      searchable: true,
      searchPlaceholder: "Search Input",
      options: [
        {
          title: "parent 1",
          id: 1,
        },
        {
          title: "parent 2",
          children: [
            {
              title: "parent 2-1",
              children: [
                {
                  title: "leaf 2-1-1",
                  id: 3,
                },
                {
                  title: "leaf 2-1-2",
                  id: 4,
                },
              ],
              id: 2,
            },
            {
              title: "parent 2-2",
              children: [
                {
                  title: "leaf 2-2-1",
                  id: 6,
                },
                {
                  title: "leaf 2-2-2",
                  id: 7,
                },
              ],
              id: 5,
            },
          ],
          id: 18,
        },
        {
          title: "parent 3",
          open: true,
          children: [
            {
              title: "leaf 3-1",
              id: 9,
            },
            {
              title: "leaf 3-2",
              id: 10,
            },
            {
              title: "leaf 3-3",
              id: 11,
            },
          ],
          id: 8,
        },
        {
          title: "parent 4",
          children: [
            {
              title: "leaf 4-1",
              id: 13,
            },
            {
              title: "leaf 4-2",
              id: 14,
            },
          ],
          id: 12,
        },
        {
          title: "parent 5",
          children: [
            {
              title: "leaf 5-1",
              id: 16,
            },
            {
              title: "leaf 5-2",
              id: 17,
            },
          ],
          id: 15,
        },
      ],
    },
  ];
  defaultSearchField = ["creator", "status"];
  selectedTags: ICategorySearchTagItem[] = [
    {
      label: "status",
      field: "status",
      value: {
        status: "developing",
        value: "developing",
      },
    },
  ];
  rules = [
    { required: true },
    { whitespace: true },
    { minlength: 3 },
    { maxlength: 16 },
    {
      pattern: /^[a-zA-Z]+(\s+[a-zA-Z]+)*$/,
      message:
        "The value cannot contain characters except uppercase and lowercase letters.",
    },
  ];

  searchEvent(event) {
    console.log("search items:", event);
    const { selectedTags, searchKey } = event;
  }

  createFilter(event) {
    console.log("create filter:", event);
  }

  searchKeyChange(event) {
    console.log("search key change:", event);
  }

  selectedTagsChange(event) {
    console.log("selected tags Change:", event);
  }

  clearAllEvent(event) {
    console.log("clear all:", event);
  }

  toggleEvent = (dropdown, tag, currentSelectTag) => {
    if (dropdown.isOpen) {
      console.log("selected and clicked tag:", tag);
      console.log("unassigned tag:", currentSelectTag);
    }
  };
}
```

## d-category-search Parameters

|Parameter|Type|Default|Description|Link|
|---|---|---|---|---|
|category|`ICategorySearchTagItem`|--|Required. Pass in the category search source data|[Basic Usage](demo#basic-usage)|
|defaultSearchField|`String[]`|[]|Optional. Configures which categories can be filtered by when a keyword is entered|[Basic Usage](demo#basic-usage)|
|selectedTags|`ICategorySearchTagItem`|--|Optional. Pass in the category data to be selected by default|[Basic Usage](demo#basic-usage)|
|placeholderText|`string`|--|Optional. Custom placeholder text for the search input box|[Basic Usage](demo#basic-usage)|
|~~allowSave~~|`boolean`|true|Optional. Whether to display the button for saving the current filter|[Basic Usage](demo#basic-usage)|
|~~allowClear~~|`boolean`|true|Optional. Whether to display the button for clearing the current filter|[Basic Usage](demo#basic-usage)|
|~~allowShowMore~~|`boolean`|<span style="white-space:nowrap">false</span>|Optional. Whether to display the dropdown list button for the current filter|[Optimized Display for Large Data](demo#auto-scroll)|
|extendedConfig|`ExtendedConfig`|--|Optional. Configures the function of the extended buttons on the right|[Custom Display Template](demo#custom-template)|
|showSearchCategory|`boolean \|SearchConfig`|true|Optional. Whether to display the search keyword dropdown menu|[Custom Display Template](demo##custom-template)|
|searchKey|`string`|''|Optional. The default value displayed in the search box|[Basic Usage](demo#basic-usage)|
|beforeTagChange|`(tag, searchKey, operation) => boolean \|Promise<boolean> \|Observable<boolean>`|--|Optional. The method called before a tag is changed. Returns a boolean; returning false prevents the category value from changing||
|toggleEvent|`(dropdown, tag?, currentSelectTag?) => void`|--|Optional. The method called when the dropdown menu of a selected category is opened or closed. Use return to prevent the default method from executing afterwards|[Basic Usage](demo#basic-usage)|
|inputReadOnly|`boolean`|false|Optional. Restricts whether keywords can be entered in the search box for searching. When `true`, keywords cannot be entered and filtering can only be based on the provided category data||
|inputAutofocus|`boolean`|true|Optional. Whether to allow automatic focusing of the search box, avoiding displacement caused by auto-focusing in scenarios with scroll bars||
|disabled|`boolean`|false|Optional. Whether to disable category search||
|dropdownBoundary|`boolean`|false|Optional. Restricts the left and right boundaries of the dropdown menu of selected categories, preventing the dropdown menu from appearing outside the component range when categories are too long||
|tagMaxWidth|`number`|--|Optional. The maximum width of a single filter condition; anything longer shows an ellipsis. Not limited if not set|[Optimized Display for Large Data](demo#auto-scroll)|
|textConfig|`{keywordName: string, createFilter: string, filterTitle: string}`|--|Optional. Configures the keyword category name and the text content of the save filter dropdown window|[Custom Display Template](demo##custom-template)|
|toggleScrollToTail|`boolean`|false|Optional. When a scroll bar exists, automatically scrolls to the far right after initial loading or after selecting filter content, so that users can select new filter content|[Optimized Display for Large Data](demo#auto-scroll)|
|filterNameRules|`DValidateRules`|false|Optional. Configures the validation rules for the filter title to be saved. For detailed rules, see the form component of the ng-devui library|[Basic Usage](demo#basic-usage)|
|categoryInGroup|`boolean`|false|Optional. Whether to display the category dropdown list by group|[Optimized Display for Large Data](demo#auto-scroll)|
|groupOrderConfig|`String[]`|--|Optional. Configures the ordering of groups|[Optimized Display for Large Data](demo#auto-scroll)|
|customGroupNameTemplate|`TemplateRef<any>`|--|Optional. Custom template for displaying the group name|[Optimized Display for Large Data](demo#auto-scroll)|
|customCategoryNameTemplate|`TemplateRef<any>`|--|Optional. Custom template for displaying the category name|[Optimized Display for Large Data](demo#auto-scroll)|
|showGlowStyle|`boolean`|true|Optional. Whether to display the floating glow effect|
|resetOnCancel|`boolean`|false|Optional. Whether to reset the selected data when the cancel button in the dropdown menu is clicked|
|resetCategoryValue|`boolean`|true|Optional. Whether to shallow copy when populating the selected data to avoid affecting external data. This can be turned off when internal and external data need to be linked|

### d-category-search Events

|Event|Type|Description|
|---|---|---|
|selectedTagsChange|`EventEmitter<SelectedTagsEvent>`|Triggered when the category data changes; the return value is the currently selected category data|
|searchKeyChange|`EventEmitter<String>`|Triggered when the search keyword changes; the return value is the bound value of the input box|
|searchEvent|`EventEmitter<SearchEvent>`|Triggered when the search button is clicked; the return value is the currently selected category data and the keyword in the search box|
|createFilterEvent|`EventEmitter<CreateFilterEvent>`|Triggered when the save button is clicked; the return value is the currently selected category data and the keyword in the search box|
|clearAllEvent|`EventEmitter<MouseEvent>`|Triggered when the clear button is clicked; the return value is the currently selected category data and the keyword in the search box|

```ts
export type CategorySearchTagType = 'radio' | 'checkbox' | 'dateRange' | 'label' | 'textInput' | 'numberRange' | 'treeSelect';
/**
 * Configuration items for candidate tag data
 */
export interface ICategorySearchTagItem {
  /**
   * The search field, the tag key, used to distinguish different categories and must be unique
   */
  field: string;
  /**
   * The display value of the tag key
   */
  label: string;
  /**
   * The tag types that the configuration item can produce. Seven types are currently supported. If no type is set, only a custom template can be used. See the 'Access Source' custom example
   */
  type?: CategorySearchTagType;
  /**
   * The group to which the configuration item belongs
   */
  group?: string;
  /**
   * The option data of the tag value
   */
  options?: Array<ITagOption>;
  /**
   * The key of the tag value used for display; defaults to label if not set
   */
  filterKey?: string | 'label';
  /**
   * The key of the color value in the label type used for display; defaults to color if not set
   */
  colorKey?: string | 'color';
  /**
   * The content displayed by the custom dropdown template
   */
  customTemplate?: TemplateRef<any>;
  /**
   * Whether the current category can be deleted after it is selected
   */
  deletable?: boolean;
  /**
   * The selected value
   */
  value?: {
    label: string; // Used to display the selected value. If filterKey is specified, this value is used as the property name, for example the status in the basic demo
    value: string | ITagOption | Array<ITagOption | number | string | Date>; // The selected value of the dropdown list
    cache: string | ITagOption | Array<ITagOption | number | string | Date>; // The cached data used to reset the selected value when the dropdown list is expanded
  };
  /**
   * Whether to display select-all for the checkbox | label type
   */
  showSelectAll?: boolean;
  /**
   * Whether to display hours, minutes, and seconds for the dateRange type
   */
  showTime?: boolean;
  /**
   * The start or end date activated by default for the dateRange type
   */
  activeRangeType?: 'start' | 'end';
  /**
   * Sets the maximum length for the textInput | numberRange type. For numberRange, an object must be passed to set the left and right separately
   */
  maxLength?: number | { left?: number; right?: number };
  /**
   * Sets the placeholder for the textInput | numberRange type. For numberRange, an object must be passed to set the left and right separately
   */
  placeholder?: string | { left?: string; right?: string };
  /**
   * The step value for numberRange. An object must be passed to set the left and right separately
   */
  step?: { left?: number; right?: number };
  /**
   * The maximum value for numberRange. An object must be passed to set the left and right separately
   */
  max?: { left?: number; right?: number };
  /**
   * The minimum value for numberRange. An object must be passed to set the left and right separately
   */
  min?: { left?: number; right?: number };
  /**
   * The regular expression or regular expression string for restricting input in numberRange. An object must be passed to set the left and right separately
   */
  reg?: { left?: RegExp | string; right?: RegExp | string };
  /**
   * The number of digits after the decimal point for numberRange. An object must be passed to set the left and right separately
   */
  decimalLimit?: { left?: number; right?: number };
  /**
   * The validation method for numberRange, executed when OK is clicked; returns true to pass
   */
  validateFunc?: (start: number, end: number, tag: ICategorySearchTagItem) => boolean;
  /**
   * Whether the treeSelect type is multi-select and displays the selected list
   */
  multiple?: boolean;
  /**
   * Whether the treeSelect type displays a search box
   */
  searchable?: boolean;
  /**
   * Sets the search box placeholder for the treeSelect type
   */
  searchPlaceholder?: string;
  /**
   * Custom search method for the treeSelect type. The parameters are the search keyword and the d-operable-tree component instance
   */
  searchFn?: (value: string, treeInstance: OperableTreeComponent) => boolean | Array<any>;
  /**
   * Configuration related to the treeSelect type; refer to the configuration of the same name in the treeSelect component API
   */
  checkableRelation?: 'upward' | 'downward' | 'both' | 'none';
  treeNodeIdKey?: string;
  treeNodeChildrenKey?: string;
  treeNodeTitleKey?: string;
  disabledKey?: string;
  leafOnly?: boolean;
  iconParentOpen?: string;
  iconParentClose?: string;
  iconLeaf?: string;
  virtualScroll?: boolean;
  virtualScrollItemSize?: number;
  virtualScrollHeightPx?: number;
  virtualScrollMinBufferPx?: number;
  virtualScrollMaxBufferPx?: number;
  [propName: string]: any;
}

export interface ITagOption {
  /**
   * The option. Both label and color default to the corresponding filterKey and colorKey; if not set, the default values are used
   */
  label?: string; // Common default property, used to set the category name
  color?: string; // Only for label, used to set the tag color
  disabled?: boolean; // Disables a single option in radio, checkbox, and label
  [propName: string]: any;
}

export interface SelectedTagsEvent = {
  selectedTags: Array<ICategorySearchTagItem>;
  currentChangeTag: ICategorySearchTagItem;
  operation: 'add' | 'delete' | 'clear';
};

export interface CreateFilterEvent = {
  name: string;
  selectedTags: Array<ICategorySearchTagItem>;
  keyword: string;
};

export interface SearchEvent = {
  selectedTags: Array<ICategorySearchTagItem>;
  searchKey: string;
};

export interface SearchConfig {
  keyword?: boolean;
  keywordDescription?: ((searchKey: string) => string);
  field?: boolean;
  fieldDescription?: ((label: string) => string);
  category?: boolean;
  categoryDescription?: string;
  noCategoriesAvailableTip?: boolean;
  searchInputMaxLength?: number;
}

export interface TextConfig {
  keywordName?: string;
  createFilter?: string;
  filterTitle?: string;
  labelConnector?: string;
  noCategoriesAvailable?: string;
}

export interface ExtendedConfig {
  show?: boolean;
  clear?: {
    show?: boolean;
    disabled?: boolean;
    template?: TemplateRef<any>;
  };
  save?: {
    show?: boolean;
    disabled?: boolean;
    template?: TemplateRef<any>;
  };
  more?: {
    show?: boolean;
    disabled?: boolean;
    template?: TemplateRef<any>;
  };
  customTemplate?: TemplateRef<any>;
}

export type DValidateRules =
  | {
      validators?: DValidateRule[]; // Synchronous validation rules

      asyncValidators?: DAsyncValidateRule[]; // Asynchronous validation rules

      asyncDebounceTime?: number; // debounceTime of the asynchronous validator (in ms), default 300

      errorStrategy?: DValidationErrorStrategy; // error update strategy, default 'dirty'

      message?: string; // Uniformly configured message; if a validation rule does not configure a message, the uniform message is used

      messageShowType?: 'popover' | 'text' | 'none'; // Automatic message display strategy (currently only effective for a single form component), (popover | displayed inside the d-form-item container | not displayed)

      // When the message is displayed as a popover, sets the popup direction of the popover content, default ['right', 'bottom']
      popPosition?: 'top' | 'right' | 'bottom' | 'left' | ('top' | 'right' | 'bottom' | 'left')[];
    }
  | DValidateRule[]; // If only synchronous validation rules are needed, an array of synchronous validation rules can be passed
```
