# How to Use

Import it in your module:

```ts
import { NavSpriteModule } from "@avenueui/ng-devui/nav-sprite";
```

```html
<div>
  <div #targetContainer>
    <h1>Getting Started</h1>
    <p>Guides: How to use DevUI in your project</p>
    <h2>1. Create a project</h2>
    <p>It is recommended to use &#64;angular/cli to create your project.</p>
    <p>$ ng new New-Project</p>
    <h2>2. Installation</h2>
    <p>Go to your project folder and use npm to install DevUI.</p>
    <h2>3. Import Modules</h2>
    <p>
      BrowserModule BrowserAnimationsModule NgModule DevUIModule AppComponent.
    </p>
    <h2>4. Import Styles</h2>
    <p>Add the devui style sheet to the angular.json file.</p>
    <h2>5. Start Development and Debugging</h2>
    <p>$ ng serve --open</p>
    <h1>DevUI Design</h1>
    <h2>Introduction</h2>
    <p>
      DevUI Design allows developers to focus exclusively on thinking about.
    </p>
    <h2>Purpose & Rules</h2>
    <h3>Design Resource</h3>
    <p>
      DevUI Design provides comprehensive design principles, best practices,
      design resource documents.
    </p>
    <h3>Who's using DevUI Design</h3>
    <p>
      DevUI Design provides comprehensive design principles, best practices,
      design resource documents.
    </p>
  </div>
  <d-nav-sprite
    #navSprite
    [target]="targetContainer"
    [title]="'Getting Started'"
    [height]="428"
  ></d-nav-sprite>
</div>
```

```typescript
import { AfterViewInit, Component, ViewChild } from "@angular/core";

@Component({
  selector: "d-demo-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent implements AfterViewInit {
  @ViewChild("navSprite", { static: true }) navSprite;

  ngAfterViewInit() {
    this.navSprite.getNavData();
  }
}
```

## dNavSprite

### dNavSprite Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|target|`HTMLElement`|--|Required, the location where the table of contents is stored|[Basic Usage](demo#basic)|
|scrollTarget|`HTMLElement`|--|Optional, specifies the scroll container|[Specifying a Container Usage](demo#scroll)|
|view|`{top?:number,bottom?:number}`|{top:0,bottom:0}|Optional, used to adjust the visible area, for example a fixed header at the top; the values correspond to the height of the obscured top or bottom|[Specifying a Container Usage](demo#scroll)|
|hashSupport|`boolean`|`false`|Optional, whether to support anchors|--|
|mode|[`SpriteMode`](#spritemode)|'default'|Optional, mode `default \|sprite`|[Sprite Usage](demo#sprite)|
|maxLevel|`number`|3|Optional, the maximum level of the generated table of contents|[Sprite Usage](demo#sprite)|
|title|`string`|--|Optional, table of contents title|[Basic Usage](demo#basic)|
|isOpen|`boolean`|true|Optional, in sprite mode, whether the table of contents is expanded by default|--|
|indent|`number`|2em|Optional, indent of 2 placeholders|--|
|width|`number`|300|Optional, height|[Sprite Usage](demo#sprite)|
|height|`number`|400|Optional, width|[Sprite Usage](demo#sprite)|
|spriteOption|[`SpriteOption`](#spriteoption)|[`defaultOption`](#defaultoption)|Optional, initial navigation position in sprite mode|[Sprite Usage](demo#sprite)|
|navItemTemplate|`TemplateRef<any>`|--|Optional, template for a single table of contents entry|[Sprite Usage](demo#sprite)|
|customMinTemplate|`TemplateRef<any>`|--|Optional, custom template when the sprite mode is minimized|[Sprite Usage](demo#sprite)|

### dNavSprite Events

|Parameter|Type|Description|
|---|---|---|---|
|afterNavInit|`EventEmitter<NavSpriteComponent>`|Optional, navigation sprite component instance|[Sprite Usage](demo#sprite)|
|closeSpriteEvent|`EventEmitter<any>`|Optional, triggered when the expanded table of contents is closed or the component is destroyed; also outputs the positioning data of the last drag; undefined means it was not dragged|[Sprite Usage](demo#sprite)|

## Interfaces & Type Definitions

### SpriteMode

```ts
export type SpriteMode = "default" | "sprite";
```

## SpriteOption

```ts
export interface SpriteOption {
  top: string;
  left: string;
  zIndex: number;
  dragX?: number;
  dragY?: number;
}
```

### defaultOption

```ts
const defaultOption: SpriteOption = {
  top: "30%",
  left: "80%",
  zIndex: 1,
};
```
