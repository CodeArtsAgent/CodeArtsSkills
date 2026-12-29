# How to Use Drawer

Import it in the module:

```ts
import { DrawerModule } from "@avenueui/ng-devui/drawer";
```

```html
<section>
  <d-button (click)="openDrawer()">click me!</d-button>
</section>
```

```typescript
import { Component } from "@angular/core";
import { DrawerService, IDrawerOpenResult } from "@avenueui/ng-devui/drawer";
import { DialogService } from "@avenueui/ng-devui/modal";
import { DrawerContentComponent } from "../drawerContent/drawer-content.component";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  results: IDrawerOpenResult;

  constructor(
    private drawerService: DrawerService,
    private dialogService: DialogService
  ) {}

  openDrawer() {
    this.results = this.drawerService.open({
      drawerContentComponent: DrawerContentComponent,
      width: "780px",
      zIndex: 1000,
      isCover: true,
      fullScreen: true,
      backdropCloseable: true,
      escKeyCloseable: true,
      position: "right",
      onClose: () => {
        console.log("on drawer closed");
      },
      data: {
        text: "hello",
        name: "tom1",
        items: [
          "This is item 1",
          "This is item 2",
        ],
        close: (event) => {
          this.results.drawerInstance.hide();
        },
        fullScreen: (event) => {
          this.results.drawerInstance.toggleFullScreen();
        },
      },
    });
    console.log(this.results.drawerContentInstance);
  }
}
```

drawer-content.component.html

```html
<div class="drawer-container">
  <div class="drawer-header">
    <span class="drawer-header-name" [title]="data?.name">
      {{ data?.name }}
    </span>
    <d-icon-group id="drawer_iconGroup">
        <d-icon
          id="drawer_exit_full_screen_icon"
          [icon]="isFullScreen ? 'icon-zoom-screen' : 'icon-full-screen'"
          [operable]="true"
          [title]="(!isFullScreen ? 'full_screen' : 'exit_full_screen') | translate"
          (click)="toggleFullScreen()"
        ></d-icon>
        <d-icon
          id="drawer_close_icon"
          [icon]="'icon-ipd-close1'"
          [operable]="true"
          [title]="'close' | translate"
          (click)="closeDrawer()"
        ></d-icon>
      </d-icon-group>
  </div>
  <div class="drawer-content"></div>
  <div class="drawer-footer">
    <d-button bsStyle="common" (btnClick)="onCancel()">
      {{ 'Cancel' | translate }}
    </d-button>
    <d-button bsStyle="primary" (btnClick)="onSubmit()">
      {{ 'OK' | translate }}
    </d-button>
  </div>
</div>
```

drawer-content.component

```ts
import { Component, Input } from "@angular/core";

@Component({
  templateUrl: "./drawer-content.component.html",
})
export class DrawerContentComponent {
  @Input() items;
  @Input() fullScreen;
  @Input() close;
  @Input() changeWidth;
  isFullScreen = false;
  constructor() {}
  toggleFullScreen() {
    this.isFullScreen = !this.isFullScreen;
    this.fullScreen();
  }
}
```

```scss
.drawer-container {
  display: flex;
  flex-direction: column;
  height: 100%;
}
.drawer-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 20px 0 20px;

  .drawer-header-title {
    font-size: $devui-font-size-modal-title;
    font-weight: $devui-font-title-weight;
    color: $devui-text;
  }

  .drawer-header-actions {
    display: flex;
    gap: 8px;
  }
}
.drawer-content {
  flex: 1;
  overflow-y: auto;
  padding: 20px 16px;
}
.drawer-footer {
  display: flex;
  justify-content: center;
  gap: 8px;
  padding: 20px;
}
```

Note: The component passed to drawerContentComponent in the API must be registered in the `declarations` and `entryComponents` properties of the current Module.

## Drawer

### IDrawerOptions Parameters

|Property|Type|Default|Description|
|---|---|---|---|
|drawerContentComponent|`Type<any>`|--|Optional. Pass in a custom component|
|contentTemplate|`TemplateRef<any>`|--|Optional. Custom template; incompatible with drawerContentComponent|
|componentFactoryResolver|`ComponentFactoryResolver`|Built-in|Optional. Generally does not need to be set|
|width|`string`|'300px'|Optional. Sets the width of the drawer|
|zIndex|`number`|1000|Optional. Sets the z-index value of the drawer|
|isCover|`boolean`|true|Optional. Whether there is a mask layer|
|data|`any`|--|Optional. Any object can be passed in for use by drawerContentComponent|
|backdropCloseable|`boolean`|true|Optional. Sets whether the drawer layer can be closed by clicking the background|
|escKeyCloseable|`boolean`|true|Optional. Sets whether the drawer layer can be closed by pressing the esc key|
|onClose|`Function`|--|Optional. Called when the drawer is closed|
|afterOpened|`Function`|--|Optional. Called after the drawer is opened|
|beforeHidden|`Function\|Promise\|()=> Observable<boolean>`|--|Optional. Called before the drawer is closed. Returns a boolean; returning false prevents the drawer layer from closing|
|clickDoms|`array`|[]|Optional. When isCover is false, clicking the Dom closes the drawer|
|destroyOnHide|`boolean`|true|Optional. Whether to destroy DrawerComponent when the drawer is closed; destroyed by default|
|bodyScrollable|`boolean`|true|Optional. Whether body can scroll after the drawer is opened. Scrollable by default; when false, scrolling is hidden. Hiding the scroll bar may cause jitter; you can set the outer layer to fixed to avoid both scrolling and jitter. Refer to the modal solution|
|id|`string`|--|Optional. The id of the window|
|resizable|`boolean`|false|Optional. Whether the drawer width can be adjusted dynamically|
|appendToElement|`HTMLElement`|--|Optional. Adds the drawer to the specified container|

### IDrawerOpenResult Parameters

|Property|Type|Description|
|---|---|---|
|drawerInstance|`DrawerComponent`|Returns the Drawer object|
|drawerContentInstance|`Type<any>`|Returns the object hosting the Drawer content, including the passed-in data|

### drawerInstance API

- **Toggle the full screen state of the drawer**: drawerInstance.**toggleFullScreen**(): void

- **Set the full screen state of the drawer**: drawerInstance.**setFullScreen**(fullScreen: boolean): void

- **Trigger opening the drawer layer**: drawerInstance.**show**(): void

- **Trigger closing the drawer layer**: drawerInstance.**hide**(): void. This function first checks beforeHidden and only closes if it returns true

- **Trigger destroying the drawer layer**: drawerInstance.**destroy**(): void. When destroyOnHide is false and the drawer layer is closed, the destroy method can be called to destroy it
