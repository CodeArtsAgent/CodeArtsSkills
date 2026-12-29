# NavSprite Nav Sprite

Nav sprite component

#### How to Use



## Basic Usage

Use `target` to specify the directory node to traverse, get the component instance via `ref`, and call the `getNavData()` method to initialize the menu.



```vue
<template>
  <div>
    <div id="page1">
      <h1>Getting Started</h1>
      <p>Guides: How to use DevUI in your project</p>
      <h2>1. Create a project</h2>
      <p>It is recommended to use @angular/cli to create your project.</p>
      <p>$ ng new New-Project</p>
      <h2>2. Installation</h2>
      <p>Go to your project folder and use npm to install DevUI.</p>
      <h2>3. Import Modules</h2>
      <p>BrowserModule BrowserAnimationsModule NgModule DevUIModule AppComponent.</p>
      <h2>4. Import Styles</h2>
      <p>Add the devui style sheet to the angular.json file.</p>
      <h2>5. Start Development and Debugging</h2>
      <p>$ ng serve --open</p>
      <h1>DevUI Design</h1>
      <h2>Introduction</h2>
      <p>DevUI Design allows developers to focus exclusively on thinking about.</p>
      <h2>Purpose & Rules</h2>
      <h3>Design Resource</h3>
      <p>DevUI Design provides comprehensive design principles, best practices, design resource documents.</p>
      <h3>Who's using DevUI Design</h3>
      <p>DevUI Design provides comprehensive design principles, best practices, design resource documents.</p>
    </div>

    <div>
      <d-nav-sprite title="Getting Started" target="#page1" ref="navSprite"></d-nav-sprite>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

let navSprite = ref();
onMounted(() => {
  navSprite.value.getNavData();
});
</script>
```



### NavSprite Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|target|`string`|--|Required. The CSS selector of the directory to crawl. Using an id selector is recommended|
|scroll-target|`string`|--|Optional. The CSS selector of the scroll container. Using an id selector is recommended. Defaults to the same as target|
|view|[OffsetOptions](#offsetoptions)|{top:0,bottom:0}|Optional. Used to adjust the visible area of the scroll container. The values correspond to the top or bottom offset|
|hash-support|`boolean`|false|Optional. Whether to support anchors|
|mode|[SpriteMode](#spritemode)|'default'|Optional. Display mode of the navigation directory|
|max-level|`number`|3|Optional. The maximum level of the generated directory|
|title|`string`|--|Optional. Title of the directory|
|indent|`number`|2|Optional. Indentation placeholder, 2em by default|
|width|`number`|300|Optional. Width of the navigation directory|
|height|`number`|400|Optional. Height of the navigation directory|
|is-open|`boolean`|true|Optional. In sprite mode, whether the directory is expanded. Expanded by default|
|sprite-option|[SpriteOption](#spriteoption)|{top: '30%', left: '80%', zIndex: 1}|Optional. Initial position of the navigation in sprite mode|
|ignore-elements `2.37.0`|`string[]`|--|Optional. CSS selectors of elements to be ignored. Using id or class selectors is recommended|

### NavSprite Methods

|Method Name|Type|Description|
|:---|:---|:---|
|getNavData|`() => void`|Crawl directory data|

### NavSprite Slots

|Slot Name|Description|Scope Type|
|:---|:---|:---|
|default|Navigation menu template|[NavMenu](#navmenu)|

### NavSprite Type Definitions

#### OffsetOptions

```ts
type OffsetOptions = { top: number; bottom: number };
```

#### SpriteMode

```ts
type SpriteMode = 'default' | 'sprite';
```

#### SpriteOption

```ts
interface SpriteOption {
  top: string;
  left: string;
  zIndex: number;
}
```

#### NavMenu

```ts
interface NavMenu {
  originEle: HTMLElement;
  label: string;
  level: number;
  href: string;
  element: HTMLElement;
  scrollPosition: {
    top: number;
    startLine: number;
  };
}
```
