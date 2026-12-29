# CategorySearch

Search by type. Currently supported types include: `radio`, `checkbox`, `label`, `textInput`, `numberRange`, `dateRange`, `date(2.41.0+)`, `treeSelect`, `keyword`.

## Basic Usage



```vue
<template>
  <d-button @click="onClearSearchKey">Clear search keyword</d-button>
  <d-button @click="onClear">Clear selected tags</d-button>
  <dp-category-search
    ref="categoryEl"
    :category="category"
    :selected-tags="selectedTags"
    :search-key="searchKey"
    :default-search-field="defaultSearchField"
    :filter-name-rules="rules"
    placeholder="Click here to choose a filter condition"
    @search="onSearch"
    @selectedTagsChange="onSelectedTagsChange"
    @clearAll="onClearAll"
    @createFilter="onCreateFilter"
    @searchKeyChange="onSearchKeyChange"
    @selectedCategory="onSelectedCategory"
    @selectedTagClick="onSelectedTagClick"
  ></dp-category-search>
</template>

<script>
import { defineComponent, ref } from 'vue';

export default defineComponent({
  setup() {
    const categoryEl = ref();
    const category = ref([
      {
        label: 'status',
        field: 'status',
        type: 'radio',
        group: 'Basic',
        filterKey: 'status',
        options: [{ status: 'new' }, { status: 'developing' }, { status: 'completed' }, { status: 'under acceptance' }, { status: 'closed-loop' }],
      },
      { label: 'checker', field: 'checker', type: 'checkbox', group: 'Personnel-related', filterKey: 'name', options: [] },
      {
        label: 'module',
        field: 'module',
        type: 'treeSelect',
        group: 'User-defined',
        searchable: true,
        searchPlaceholder: 'Search Input',
        options: [
          { label: 'parent 1', id: 1 },
          {
            id: 5,
            label: 'parent 2',
            children: [
              { id: 2, label: 'leaf 2-1' },
              { id: 3, label: 'leaf 2-2' },
            ],
          },
        ],
      },
      { label: 'create time', field: 'createTime', type: 'dateRange', group: 'Time-related', showTime: true },
      { label: 'modify time', field: 'modifyTime', type: 'date', group: 'Time-related', showTime: false },
      {
        label: 'tag',
        field: 'tag',
        type: 'label',
        group: 'Basic',
        filterKey: 'label',
        colorKey: 'color',
        options: [
          { label: 'Bug', color: '#f66f6a' },
          { label: 'Epic', color: '#5e7ce0' },
          { label: 'Story', color: '#50d4ab' },
        ],
      },
      {
        label: 'release version',
        field: 'releaseVersion',
        type: 'textInput',
        group: 'Basic',
        maxLength: 10,
        validateRules: [
          { required: true, message: 'Cannot be empty', trigger: 'change' },
          { min: 3, max: 10, message: 'No less than 3 characters and no more than 6 characters', trigger: 'change' },
        ],
      },
      {
        label: 'commit number',
        field: 'commitNumber',
        type: 'numberRange',
        group: 'User-defined',
        min: { left: 0 },
        max: { left: 30, right: 50 },
        step: { left: 2, right: 3 },
        placeholder: { left: 'min', right: 'max' },
      },
    ]);
    const selectedTags = ref([
      {
        label: 'status',
        field: 'status',
        disabled: true,
        value: { status: 'developing', value: 'developing' },
      },
      {
        label: 'tag',
        field: 'tag',
        value: {
          value: [
            { label: 'Bug', color: '#f66f6a' },
            { label: 'Epic', color: '#5e7ce0' },
          ],
        },
      },
    ]);
    const searchKey = ref('basic');
    const defaultSearchField = ['creator', 'status'];
    const rules = [
      { required: true, message: 'Cannot be empty', trigger: 'change' },
      { min: 3, max: 16, message: 'No less than 3 characters and no more than 6 characters', trigger: 'change' },
    ];

    const onClearSearchKey = () => {
      categoryEl.value.clearSearchKey();
    };
    const onClear = () => {
      selectedTags.value = [];
    };
    const onSearch = e => {
      console.log('search items:', e);
    };
    const onSelectedTagsChange = e => {
      console.log('selected tags change', e);
    };
    const onClearAll = e => {
      console.log('clear all:', e);
    };
    const onCreateFilter = e => {
      console.log('create filter', e);
    };
    const onSearchKeyChange = e => {
      console.log('search key change:', e);
    };
    const onSelectedTagClick = (status, item) => {
      console.log('selected tag click', status, item);
    };
    const onSelectedCategory = ({ tag }) => {
      if (tag.field === 'checker' && !tag.options.length) {
        setTimeout(() => {
          tag.options = [
            { name: 'Jack', value: 'Jack' },
            { name: 'Tom', value: 'Tom' },
            { name: 'Jerry', value: 'Jerry' },
          ];
        }, 200);
      }
    };

    return {
      categoryEl,
      category,
      selectedTags,
      defaultSearchField,
      rules,
      searchKey,
      onClear,
      onSelectedTagsChange,
      onClearAll,
      onCreateFilter,
      onSearchKeyChange,
      onSearch,
      onSelectedCategory,
      onSelectedTagClick,
      onClearSearchKey,
    };
  },
});
</script>
```



### CategorySearch Parameters

|Parameter|Type|Default|Description|Jump|
|:---|:---|:---|:---|:---|
|category|[ICategorySearchTagItem[]](#icategorysearchtagitem)|[]|Required. Pass in the category search source data.|[Basic Usage](#basic-usage)|
|default-search-field|`String[]`|[]|Optional. Configures which categories can be filtered when a keyword is entered.|[Basic Usage](#basic-usage)|
|selected-tags|[ICategorySearchTagItem[]](#icategorysearchtagitem)|[]|Optional. Pass in the category data to be selected by default.|[Basic Usage](#basic-usage)|
|search-key|`string`|''|Optional. The default value displayed in the search box.|[Basic Usage](#basic-usage)|
|placeholder|`string`|''|Optional. Custom placeholder text for the search input box.|[Basic Usage](#basic-usage)|
|input-read-only|`boolean`|false|Optional. Whether keywords can be searched by entering them in the search box. If `true`, keywords cannot be entered, and filtering can only be done based on the provided category data.||
|before-tag-change|`(tag: ICategorySearchTagItem, searchKey: string, operation: string) => boolean \|Promise<boolean>`|--|Optional. Method called before a tag changes; returning false prevents the category value from changing.||
|show-search-category|`boolean \|SearchConfig`|true|Optional. Whether to show the search keyword dropdown menu.||
|filter-name-rules|`Record<string, any>[]`|--|Optional. Configures the validation rules for the saved filter title. For detailed rules, see the form component of the vue-devui library.|[Basic Usage](#basic-usage)|
|extend-config|[ExtendConfig](#extendconfig)|--|Optional. Configures the function of the extended buttons on the right.|[Custom Extended Buttons](#custom-extended-buttons)|
|tag-max-width|`number`|--|Optional. The maximum width of a single filter condition; an ellipsis is shown when exceeded. No limit if not set.|[Custom Display Templates](#custom-display-templates)|
|append-to-body|`boolean`|true|Optional. Whether to render the popup layer under body.||
|overlay-class|`string`|''|Optional. Customizes the style of the dropdown panel for the input box and tags.||
|auto-trim `1.27.0`|`boolean`|false|Optional. Whether to automatically trim leading and trailing spaces in the textInput category and the save input box.||
|toggle-scroll-to-tail `1.29.0`|`boolean`|true|Optional. When there is a scrollbar and after initialization or selecting filter content, if the input box is not in the visible area, automatically scroll to the far right so users can select new filter content.||
|input-autofocus `1.29.0`|`boolean`|true|Optional. Whether to allow the search box to auto-focus, avoiding displacement caused by auto-focus in scenarios with a scrollbar.||
|enable-shortcut-keys `1.33.0`|`boolean`|false|Optional. Whether to enable shortcut keys. When enabled, you can use the up/down keys to select and the Enter key to confirm.||

### CategorySearch Events

|Event|Callback Parameters|Description|
|:---|:---|:---|
|search|`Function(SearchEvent)`|Triggered when the search button is clicked; the return value is the currently selected category data and the keyword in the search box.|
|selectedTagsChange|`Function(SelectedTagsEvent)`|Triggered when the category data changes; the return value is the currently selected category data.|
|createFilter|`Function(CreateFilterEvent)`|Triggered when the save button is clicked; the return value is the currently selected category data and the keyword in the search box.|
|clearAll|`Function(e: Event)`|Triggered when the clear button is clicked; the return value is the Event object.|
|searchKeyChange|`Function(val: string)`|Triggered when the search keyword changes; the return value is the bound value of the input box.|
|selectedCategory|`Function(SelectedCategoryEvent)`|Optional. Triggered when a category is clicked; the return value is the currently selected category data.|
|selectedTagClick|`Function(status: Boolean, item: ICategorySearchTagItem)`|Optional. Triggered when a selected tag in the input box is clicked; the parameters are the expanded/collapsed state of the dropdown corresponding to the tag and the clicked tag.|
|validateTextInputError|`Function()`|Optional. For the `textInput` category, if validation rules are set, the event triggered when the keyword is entered and then search is clicked but validation fails.|

### CategorySearch Slots

|Slot|Description|Parameters|Jump|
|:---|:---|:---|:---|
|${field}Menu|Customizes the dropdown panel of different categories. `field` is the field name of the category, the tagOption parameter is the data of the current category, and the close parameter is the method to close the current dropdown panel.|`{ tagOption: ICategorySearchTagItem, close: () => void }`|[Custom Display Templates](#custom-display-templates)|
|${field}Tag|Customizes the selected tag of different categories. `field` is the field name of the category, and the tag parameter is the data of the current category.|`{ tag: ICategorySearchTagItem }`|[Custom Display Templates](#custom-display-templates)|
|clear|Custom clear icon.|||
|save|Custom save icon.|||
|more|Custom more icon.|||
|operation|Custom icons other than `clear`, `save`, and `more`.||[Custom Extended Buttons](#custom-extended-buttons)|

### CategorySearch Methods

|Method|Description|Parameters|
|:---|:---|:---|
|chooseItem|Calls the component method to process the selected data. For the `radio` type, the parameters are the current tag and the selected item.|(tag: ICategorySearchTagItem, chooseItem: ITagOption) => void|
|chooseItems|Calls the component method to process the selected data. For the `checkbox \|label` type, the parameter is the current tag.|(tag: ICategorySearchTagItem) => void|
|getTextInputValue|Calls the component method to process the selected data. For the `textInput` type, the parameters are the current tag and the input content.|(tag: ICategorySearchTagItem, inputValue: string) => void|
|getNumberRangeValue|Calls the component method to process the selected data. For the `numberRange` type, the parameters are the current tag and the input content.|(tag: ICategorySearchTagItem, rangeValue: number[]) => void|
|closeInputMenu|Closes the input box dropdown panel.|`() => void`|
|clearSearchKey `1.31.0`|Clears the search keyword.|`() => void`|
|removeTag `1.38.0`|Removes the specified selected data; the parameter is the specified tag.|(tag: ICategorySearchTagItem, event?: Event) => void|

### Type Definitions

#### ICategorySearchTagItem

```ts
interface ICategorySearchTagItem {
  /**
   * Search field, the key of the tag, used to distinguish different categories; must be unique
   */
  field: string;
  /**
   * Display value of the tag key
   */
  label: string;
  /* Disable the selected tag in the input box */
  disabled?: boolean; // 1.38.0+
  /**
   * Tag type that the configuration item can produce
   */
  type?: CategorySearchTagType;
  /**
   * Group the configuration item belongs to
   */
  group?: string;
  /**
   * Selection option data of the tag value
   */
  options?: Array<ITagOption>;
  /**
   * Key of the tag value used for display; if not set, defaults to label
   */
  filterKey?: string | 'label';
  /**
   * Key of the color value in the label type used for display; if not set, defaults to color
   */
  colorKey?: string | 'color';
  /**
   * Selected value
   */
  value?: {
    label?: string;
    value?: string | ITagOption | Array<ITagOption | number | string | Date>;
    cache?: string | ITagOption | Array<ITagOption | number | string | Date>;
    [propName: string]: any;
  };
  /**
   * Whether the dateRange and date types show hours, minutes, and seconds
   */
  showTime?: boolean;
  /**
   * Sets the maximum length for the textInput type
   */
  maxLength?: number;
  /**
   * Sets the placeholder for the textInput | numberRange type; for numberRange, pass an object to set left and right separately
   */
  placeholder?: string | { left: string; right: string };
  /**
   * Step value for numberRange; pass an object to set left and right separately
   */
  step?: { left?: number; right?: number };
  /**
   * Maximum value for numberRange; pass an object to set left and right separately
   */
  max?: { left?: number; right?: number };
  /**
   * Minimum value for numberRange; pass an object to set left and right separately
   */
  min?: { left?: number; right?: number };
  /**
   * Form validation rules for textInput
   */
  validateRules?: any[];
  /*
   * Whether to show the clear icon in the dropdown panel for the dateRange, date, and textInput types, 2.41.0+
   */
  clearable?: boolean;
  /**
   * Whether the treeSelect type is multiple selection and shows the selected list
   */
  multiple?: boolean;
  /**
   * Whether the treeSelect type shows a search box
   */
  searchable?: boolean;
  /**
   * Sets the search box placeholder for the treeSelect type
   */
  searchPlaceholder?: string;
  /**
   * Custom search method for the treeSelect type; the parameters are the search keyword and the d-tree component instance
   */
  searchFn?: (value: string, treeData: Array<Record<string, any>>) => void;
  /**
   * Configuration related to the treeSelect type; please refer to the configuration of the same name in the treeSelect component API
   */
  checkableRelation?: 'upward' | 'downward' | 'both' | 'none';
  leafOnly?: boolean;
  keyMap?: KeyMap;
  treeHeight?: number;
  treeNodeHeight?: number;
  indent?: string;
  [propName: string]: any;
}
```

#### CategorySearchTagType

```ts
type CategorySearchTagType = 'radio' | 'checkbox' | 'label' | 'textInput' | 'numberRange' | 'dateRange' | 'treeSelect' | 'keyword';
```

#### ITagOption

```ts
interface ITagOption {
  /**
   * Option. By default, label and color take the corresponding filterKey and colorKey; if not set, the default values are used.
   */
  label?: string; // Common default property, used to set the category name
  color?: string; // Specific to label, used to set the tag color
  [propName: string]: any;
}
```

#### SearchEvent

```ts
interface SearchEvent {
  selectedTags: Array<ICategorySearchTagItem>;
  searchKey: string;
}
```

#### SelectedTagsEvent

```ts
type SelectedTagsEvent =
  | {
      selectedTags: Array<ICategorySearchTagItem>;
      currentChangeTag: ICategorySearchTagItem;
      operation: 'add' | 'delete';
    }
  | {
      selectedTags: Array<ICategorySearchTagItem>;
      currentChangeTag: undefined;
      operation: 'clear';
    };
```

#### CreateFilterEvent

```ts
interface CreateFilterEvent {
  name: string;
  selectedTags: Array<ICategorySearchTagItem>;
  keyword: string;
}
```

#### SelectedCategoryEvent

```ts
interface SelectedCategoryEvent {
  tag: ICategorySearchTagItem;
}
```

#### ExtendConfig

```ts
interface ExtendConfig {
  show?: boolean;
  clear?: {
    show?: boolean;
    disabled?: boolean;
  };
  save?: {
    show?: boolean;
    disabled?: boolean;
  };
  more?: {
    show?: boolean;
    disabled?: boolean;
  };
}
```
