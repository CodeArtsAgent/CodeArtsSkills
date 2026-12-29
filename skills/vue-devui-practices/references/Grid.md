# Grid Grid

24-column grid system.

#### How to Use



## Basic Usage

Basic Grid

  Using the Row and Col components, you can create a basic grid system. Col must be placed inside Row.

```vue
<template>
  <d-row>
    <d-col :span="12">col-12</d-col>
    <d-col :span="12">col-12</d-col>
  </d-row>
  <d-row>
    <d-col :span="8">col-8</d-col>
    <d-col :span="8">col-8</d-col>
    <d-col :span="8">col-8</d-col>
  </d-row>
  <d-row>
    <d-col :span="6">col-6</d-col>
    <d-col :span="6">col-6</d-col>
    <d-col :span="6">col-6</d-col>
    <d-col :span="6">col-6</d-col>
  </d-row>
  <d-row>
    <d-col :span="4">col-4</d-col>
    <d-col :span="4">col-4</d-col>
    <d-col :span="4">col-4</d-col>
    <d-col :span="4">col-4</d-col>
    <d-col :span="4">col-4</d-col>
    <d-col :span="4">col-4</d-col>
  </d-row>
</template>
```



### d-row Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|align|`string`|`'top'`|Vertical alignment in flex layout: `'top'`, `'middle'`, `'bottom'`|
|justify|`string`|`'start'`|Horizontal alignment in flex layout: `'start'`, `'end'`, `'center'`, `'around'`, `'between'`|
|gutter|`number\|array\|object`|0|Grid gutter. Numeric form: horizontal spacing. Object form supports responsiveness: { xs: 8, sm: 16, md: 24}. Array form: [horizontal spacing, vertical spacing].|
|wrap|`boolean`|false|Whether to wrap automatically|
|no-outer|`boolean`|false|Sets whether to eliminate the margin on the outer layer of the overall layout caused by the padding of child elements|

### d-col Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|span|`number`|-|Number of grid columns occupied; 0 is equivalent to display: none|
|flex|`string\|number`|-|flex layout fill|
|offset|`number`|-|Number of grid columns of spacing on the left of the grid; no grid is allowed within the spacing|
|pull|`number`|-|Number of grid columns to move the grid to the left|
|push|`number`|-|Number of grid columns to move the grid to the right|
|order|`number`|-|Grid order; takes effect in flex layout mode|
|xs|`number\|object`|-|<576px responsive grid; can be a number of grid columns or an object containing other properties|
|sm|`number\|object`|-|>=576px responsive grid; can be a number of grid columns or an object containing other properties|
|md|`number\|object`|-|>=768px responsive grid; can be a number of grid columns or an object containing other properties|
|lg|`number\|object`|-|>=992px responsive grid; can be a number of grid columns or an object containing other properties|
|xl|`number\|object`|-|>=1200px responsive grid; can be a number of grid columns or an object containing other properties|
|xxl|`number\|object`|-|>=1600px responsive grid; can be a number of grid columns or an object containing other properties|
