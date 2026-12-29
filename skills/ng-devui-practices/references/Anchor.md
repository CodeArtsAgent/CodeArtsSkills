# How to Use

Import it in the module:

```ts
import { AnchorModule } from "@avenueui/ng-devui/anchor";
```

```html
<div>
  <div
    dAnchorBox
    [view]="{ top: 180, bottom: 0 }"
    [defaultAnchor]="'base-info'"
  >
    <div>
      <d-sticky [view]="{ top: 180, bottom: 0 }">
        <ul>
          <li [dAnchorLink]="'base-info'" anchorActive="active">
            Basic Infomation
          </li>
          <li [dAnchorLink]="'issue-list'" anchorActive="active">
            Demand List
          </li>
          <li [dAnchorLink]="'case-list'" anchorActive="active">Case List</li>
          <li [dAnchorLink]="'quarlity-result'" anchorActive="active">
            Quality Assessment
          </li>
        </ul>
      </d-sticky>
    </div>
    <div>
      <div [dAnchor]="'base-info'">
        <h3>Basic Infomation</h3>
        Show basic infomation here.
      </div>
      <div [dAnchor]="'issue-list'">
        <h3>Demand List</h3>
        Show demand list here.
      </div>
      <div [dAnchor]="'case-list'">
        <h3>Case List</h3>
        Show case list here.
      </div>
      <div [dAnchor]="'quarlity-result'">
        <h3>Quality Assessment</h3>
        Show quality assessment here.
      </div>
    </div>
  </div>
</div>
```

## dAnchor

Defines an anchor.

## dAnchor Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|dAnchor|`string`|--|Required. Sets the name of an anchor|[Basic Usage](demo#basic-usage)|
|anchorActive|`string`|--|Optional. The CSS class name applied to the module when the anchor is active|[Basic Usage](demo#basic-usage)|

## dAnchor Activation Events

The following classes are automatically added to the anchor to correspond to different activated objects.

|CSS Class Name|Meaning|
|---|---|
|anchor-active-by-anchor-link|Activated by clicking the anchor link|
|anchor-active-by-scroll|Activated when the container scrolls to the anchor position|
|anchor-active-by-click-inside|Activated by clicking content inside the anchor|
|anchor-active-by-initial|Activated by the initial scroll bar position|

## dAnchorLink

Defines a link to an anchor. Clicking the link slides to the anchor, and the link's class is also activated when the anchor is at the top of the page.

### dAnchorLink Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|dAnchorLink|`string`|--|Required. The name of the target anchor to slide to on click|[Basic Usage](demo#basic-usage)|
|anchorActive|`string`|--|Optional. The CSS class name applied to the link when the anchor is active|[Basic Usage](demo#basic-usage)|

## dAnchorBox

There must be a container, otherwise the functionality cannot be used.

Defines a container that scans anchors. Place it on the common parent node of dAnchor and dAnchorLink so that anchors and links can communicate.

### dAnchorBox Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|view|`{top?:number,bottom?:number}`|{top:0,bottom:0}|Optional. Used to adjust the visible area, for example when there is a fixed header at the top. The values correspond to the height of the obscured top or bottom area|[Basic Usage](demo#basic-usage)|
|defaultAnchor|`string`|--|Optional. The anchor link activated by default after entering the page, usually set to the first anchor. If not set, the link of the first anchor can only be activated when it scrolls to the top|[Basic Usage](demo#basic-usage)|
|scrollTarget|`HTMLElement`|document.documentElement(document.body)|Optional. Sets the container where scrolling occurs, usually the container that owns the scroll bar. It can be left unset when the scroll bar belongs to the main page|[Change Scroll Container](demo#scroll-target)|

## dAnchorHashSupport

An auxiliary directive for dAnchorBox.

### dAnchorHashSupport Parameters

The following parameters are advanced configuration parameters and generally do not need to be used; you only need to use dAnchorHashSupport directly.

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|updateUrlWhenAnchorActive|`boolean`|true|Optional. Updates the URL when an anchor becomes active, used to handle complex scenarios. The default value true is sufficient|[Support URL Anchor](demo#support-hash)|
|scrollToAnchorByHashOnlyInit|`boolean`|false|Optional. When true, the fragment field changes from the route are only received during initialization, used to handle complex scenarios|[Support URL Anchor](demo#support-hash)|

The dAnchorHashSupport directive is used together with dAnchorBox and can bind to the hash fragment of the route, for example xxx.xxx/xxx#foo, where foo is the hash field.
You can jump to a hash field by using the anchor component, route navigate, the fragment field of routerLink, etc.

## Notes

Note that it cannot be used together with RouterScoller built into the routing module in ng6.1 and above; routerlScroller scrolls to traditional id anchors.
You can configure the routing module to use RouterScroller on its own.

```ts
@NgModule({
  // ......
  imports: [
    // ......
    RouterModule.forRoot(routes, {
      anchorScrolling: "enabled", // This strategy conflicts with the dAnchorHashSupport directive of the anchor component
    }),
  ],
  // ......
})
export class DemoModule {}
```
