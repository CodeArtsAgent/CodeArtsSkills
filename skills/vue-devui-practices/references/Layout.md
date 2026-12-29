# Layout Layout

Page layout methods.

#### How to Use



## Basic Usage

  demo

```vue
<template>
  <d-layout>
    <d-header>Header</d-header>
    <d-content>Content</d-content>
    <d-footer>Footer</d-footer>
  </d-layout>
</template>
```





```vue
<template>
  <d-layout>
    <d-header>Header</d-header>
    <d-layout>
      <d-aside>Aside</d-aside>
      <d-content>Content</d-content>
    </d-layout>
    <d-footer>Footer</d-footer>
  </d-layout>
</template>
```





```vue
<template>
  <d-layout>
    <d-header>Header</d-header>
    <d-layout>
      <d-content>Content</d-content>
      <d-aside>Aside</d-aside>
    </d-layout>
    <d-footer>Footer</d-footer>
  </d-layout>
</template>
```





```vue
<template>
  <d-layout>
    <d-aside>Aside</d-aside>
    <d-layout>
      <d-header>Header</d-header>
      <d-content>Content</d-content>
      <d-footer>Footer</d-footer>
    </d-layout>
  </d-layout>
</template>
```



### API

Use in the page:

```html
<d-layout>
  <d-header></d-header>
  <d-content></d-content>
  <d-footer></d-footer>
</d-layout>
```

### d-layout

Layout container, which can be combined with <code>d-header</code>, <code>d-content</code>, <code>d-footer</code>, and <code>d-aside</code> to implement layouts; elements that can be nested under <code>d-layout</code>: <code>d-header</code>, <code>d-content</code>, <code>d-aside</code>, <code>d-layout</code>.

### d-header

Top layout, which can only be placed in the <code>d-layout</code> container as the top implementation of the <code>d-layout</code> container. Default height: 40px.

### d-footer

Bottom layout, which can only be placed in the <code>d-layout</code> container as the bottom implementation of the <code>d-layout</code> container.

### d-content

Content container, which can only be placed in the <code>d-layout</code> container as the content between <code>d-header</code> and <code>d-footer</code> of the <code>d-layout</code> container.

### d-aside

Sidebar, which can only be placed in the <code>d-layout</code> container as the sidebar part of the <code>d-layout</code> container.
