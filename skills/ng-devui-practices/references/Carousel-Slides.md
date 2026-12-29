# How to Use

Import it in the module:

```ts
import { CarouselModule } from "@avenueui/ng-devui/carousel";
```

```html
<d-carousel
  [height]="height"
  [(activeIndex)]="activeIndex"
  (activeIndexChange)="getIndex($event)"
>
  <d-carousel-item *ngFor="let i of array">{{ 'page ' + i }}</d-carousel-item>
</d-carousel>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-carousel-basic",
  templateUrl: "./carousel-basic.component.html",
})
export class CarouselDemoBasicComponent {
  array = [1, 2, 3, 4];
  height = "200px";
  activeIndex = 0;

  getIndex(index) {
    console.log(this.activeIndex);
    console.log(index);
  }
}
```

## d-carousel

### d-carousel Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|arrowTrigger|`'hover'\|'never'\|'always'`|'hover'|Optional. Specifies how the switch arrows are displayed|[Indicator & Switch Arrows](demo#trigger-usage)|
|autoplay|`boolean`|false|Optional. Whether to auto-play the carousel|[Autoplay](demo#autoplay-usage)|
|autoplaySpeed|`number`|3000|Optional. Used together with `autoplay`. The autoplay speed in ms|[Autoplay](demo#autoplay-usage)|
|transitionSpeed|`number`|500|Optional. The speed of the card transition animation in ms|[Autoplay](demo#autoplay-usage)|
|height|`string`|'100%'|Optional. The height of the carousel container|[Basic Usage](demo#basic-usage)|
|showDots|`boolean`|true|Optional. Whether to display the panel indicators|[Autoplay](demo#autoplay-usage)|
|dotPosition|`'top'\|'bottom'`|'bottom'|Optional. The position of the panel indicators|[Indicator & Switch Arrows](demo#trigger-usage)|
|dotTrigger|`'click'\|'hover'`|'click'|Optional. How the indicators trigger the carousel switch|[Indicator & Switch Arrows](demo#trigger-usage)|
|activeIndex|`number`|0|Optional. The index of the initially activated card, starting from 0. Supports two-way binding with `[(activeIndex)]`|[Basic Usage](demo#basic-usage)|

### d-carousel Events

|Event|Type|Description|
|---|---|---|---|
|activeIndexChange|`EventEmitter<number>`|When the card switches, returns the index of the current card, starting from 0|[Basic Usage](demo#basic-usage)|

### d-carousel Methods

|Method|Description|
|---|---|---|
|prev()|Switches to the previous card|[Custom Operations](demo#custom-usage)|
|next()|Switches to the next card|[Custom Operations](demo#custom-usage)|
|goTo(index)|Switches to the card at the specified index, starting from 0|[Custom Operations](demo#custom-usage)|
