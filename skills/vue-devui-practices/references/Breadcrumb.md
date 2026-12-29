# Breadcrumb

A component that displays the hierarchy of the current page.

## Basic Breadcrumb

```vue
<template>
  <d-breadcrumb>
    <d-breadcrumb-item to="{ path: '/' }">Homepage</d-breadcrumb-item>
    <d-breadcrumb-item>
      <a href="/">DevUI</a>
    </d-breadcrumb-item>
    <d-breadcrumb-item>
      <span>Breadcrumb</span>
    </d-breadcrumb-item>
  </d-breadcrumb>
</template>
```

### Breadcrumb Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|separator-icon|`string`|'/'|Optional. Custom separator style.|
|source|[SourceConfig\[\]](#sourceconfig)|[]|Optional. The breadcrumb is rendered in the default way according to the configured source.|

### Breadcrumb Slots

|Slot|Description|
|:---|:---|
|default|Content.|
|separatorIcon|Separator.|

### BreadcrumbItem Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|to|`string/object`|—|The route navigation object, the same as the to of vue-router.|
|replace|`boolean`|false|When using to for route navigation, enabling replace will not add a new record to the history.|

### BreadcrumbItem Slots

|Slot|Description|
|:---|:---|
|default|Content.|

### Type Definitions

#### SourceConfig

```ts
export interface SourceConfig {
  title: string; // Name displayed
  link?: string; // Navigation path
  target?: string; // Specifies where to open the linked document
  noNavigation?: boolean; // Whether the link cannot be navigated; generally used for the configuration of the current location, which cannot be navigated
  linkType?: 'hrefLink' | 'routerLink'; // Link type; defaults to 'hrefLink'. Can be 'hrefLink' or 'routerLink'.
  replace: Boolean; // When using to for route navigation, enabling replace will not add a new record to the history
}
```
