# How to Use

Import it in your module:

```ts
import { LoadingModule } from "@avenueui/ng-devui/loading";
```

```html
<d-button bsStyle="primary" (click)="fetchTableData()">click me!</d-button>
<table
  dLoading
  [view]="view"
  [loading]="loading"
  [backdrop]="true"
  [loadingStyle]="'infinity'"
>
</table>
```

```typescript
import { Component, OnInit } from "@angular/core";
import { LoadingType } from "@avenueui/ng-devui/loading";
import { pullAt, random } from "@baize/wdk";
import { from } from "rxjs";
import { tap } from "rxjs/operators";

const mockFetchNames = (url: string) =>
  new Promise((resolve) => {
    const mockNames = [
      "Arnold",
      "Ashley",
      "Atkins",
      "Burton",
    ];

    const getRandomName = () => {
      const margin = mockNames.length - 1;
      return pullAt(mockNames, [
        random(margin),
        random(margin),
        random(margin),
      ]);
    };

    setTimeout(() => {
      resolve([getRandomName(), getRandomName(), getRandomName()]);
    }, 2500);
  });

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent implements OnInit {
  loading: LoadingType;
  tableNames: string[][] = [[]];
  view = {
    top: "50px",
    left: "50%",
  };

  ngOnInit() {
    this.loading = undefined;
  }

  fetchTableData() {
    this.loading = from(mockFetchNames("//example.com/names/random")).pipe(
      tap((tablNames: string[][]) => {
        this.tableNames = tablNames;
      })
    );
  }
}
```

## dLoading

### dLoading Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|loading|[`LoadingType`](#loadingtype)|--|Optional, controls the loading state|
|message|`string`|--|Optional, hint message during loading|
|loadingTemplateRef|`TemplateRef<any>`|--|Optional, custom loading template|
|backdrop|`boolean`|--|Optional, whether to show a backdrop during loading|
|showLoading|`boolean`|--|Optional, manually starts and stops the loading state; cannot be used together with the `loading` parameter|
|positionType|`string`|'relative'|Optional, specifies the positioning type of the `dLoading` host element; the value is consistent with the CSS position property.|
|view|`{top?:string,left?:string}`|{top:'50%',left:'50%'}|Optional, adjusts the loading display position, i.e. the distance from the top and left relative to the host element|
|zIndex|`number`|--|Optional, the z-index value of the loading hint|
|loadingStyle|`"default" \| "infinity"`|`'default'`|Optional, type `'default' \|'infinity'`|

### LoadingType

```ts
export type LoadingType =
  | Observable<any>
  | Promise<any>
  | Array<Promise<any>>
  | Array<Observable<any>>
  | Subscription
  | undefined;
```
