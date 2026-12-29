# How to Use

Import it in your module:

```ts
import { NumberTransModule } from "@avenueui/ng-devui/number-translation";
```

```html
<ng-container *ngFor="let item of data">
  <span>{{ item.number | dNumberTrans: item.type }}</span>
</ng-container>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {
  data = [
    {
      number: 123123123.223,
      type: "comma",
    },
    {
      number: 232314212,
      type: "unit",
    },
    {
      number: 231232132,
      type: "flow",
    },
    {
      number: 231232132,
      type: "exponent",
    },
  ];
}
```

## dNumberTrans

### pipe Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|
|value|`'string' \|'number'`|-|The value converted by the pipe|
|type|`'comma' \|'unit' \|'flow' \|'exponent'`|'comma'|The first pipe parameter, the four conversion types, respectively thousands comma, unit, flow, and scientific notation.|
|fixedNum|`number`|2|The second pipe parameter, optional; the number of decimal places to keep|

## Conversion Type Introduction

[Conversion Standard Reference](https://zh.wikipedia.org/wiki/%E5%9B%BD%E9%99%85%E5%8D%95%E4%BD%8D%E5%88%B6%E8%AF%8D%E5%A4%B4)

### comma

Converts a number to the thousands comma type for the integer part

### unit

Unit type; converts units according to k (thousand), M (million), G (giga), T (tera);

### flow

Converts to flow units; converts to kb, Mb, Gb, Tb according to the maximum flow;

### exponent

Converts to a string in scientific notation, such as 2.34e12;
