# How to Use

Import it in the module:

```ts
import { FullscreenModule } from "@avenueui/ng-devui/fullscreen";
```

```html
<d-fullscreen (fullscreenLaunch)="launchFullscreen($event)" [zIndex]="1052">
  <div fullscreen-target>
    <d-button fullscreen-launch> {{ btnContent }} </d-button>
  </div>
</d-fullscreen>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-fullscreen-demo-immersive",
  templateUrl: "./immersive.component.html",
})
export class FullscreenDemoImmersiveComponent {
  btnContent = "FullScreen";

  launchFullscreen({ isFullscreen }) {
    if (isFullscreen) {
      this.btnContent = "Exit";
    } else {
      this.btnContent = "FullScreen";
    }
  }
}
```

## d-fullscreen

### d-fullscreen Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|mode|`'immersive' \|'normal'`|'immersive'|Optional. Sets the full screen mode|[General Full Screen](demo#general-full-screen)|
|zIndex|`number`|10|Optional. Sets the full screen level|[General Full Screen](demo#general-full-screen)|
|beforeChange|`Function\|Promise\|Observable`|--|Optional. The callback before full screen toggling is triggered. Returns a boolean; returning false prevents the full screen toggle. Note that exiting immersive full screen via the ESC or F11 key cannot be prevented|[Custom Full Screen](demo#custom-full-screen)|
|container|`HTMLElement`|--|Optional. Full screen based on the specified container; only usable in normal mode|[Custom Full Screen](demo#custom-full-screen)|

### d-fullscreen Events

|Event|Type|Description|
|---|---|---|
|fullscreenLaunch|`EventEmitter<boolean>`|Optional. The callback after full screen is entered|[Immersive Full Screen](demo#immersive-full-screen)|

### fullscreen-target Selector

A required directive for content projection, setting the element that needs to be full screen [Immersive Full Screen](demo#immersive-full-screen).

### fullscreen-launch Selector

A required directive for content projection, setting the button that triggers entering full screen [Immersive Full Screen](demo#immersive-full-screen).
