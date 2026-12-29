# How to Use

Import it in your module:

```ts
import { RelativeTimeModule } from "@avenueui/ng-devui/relative-time";
```

```html
<ng-container *ngFor="let date of dates">
  <span>{{ date | dRelativeTime: limit | async }}</span>
</ng-container>
```

```typescript
import { Component, OnInit } from "@angular/core";
import { I18nFormat } from "@avenueui/ng-devui/i18n";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent implements OnInit {
  limit = 3 * 12 * 30 * 24 * 60 * 60; // tree years
  dates = [];

  ngOnInit() {
    const year_relation = new Date().setFullYear(new Date().getFullYear() - 2);
    const month_relation = new Date().setMonth(new Date().getMonth() + 2);
    const day_relation = new Date().setDate(new Date().getDate() + 4);
    const minute_relation = new Date().setMinutes(new Date().getMinutes() + 43);
    const just = new Date().setSeconds(new Date().getSeconds() - 30);
    const over_limit = new Date().setFullYear(new Date().getFullYear() - 4);
    this.dates = [
      year_relation,
      month_relation,
      just,
      minute_relation,
      day_relation,
      over_limit,
    ];
  }

  getStringName(time): string {
    return I18nFormat.formatDateTime(time);
  }
}
```

## dRelativeTime

### Conversion Rules

```javascript
Compared with the current time:
Different years and more than 3 months apart are converted to years, otherwise to months
Different months and more than 4 weeks apart are converted to months, otherwise to weeks
Not in the same week and more than 6 days apart are converted to weeks, otherwise to days
Not on the same day and more than 6 hours apart are converted to days, otherwise to hours
Not in the same hour and more than 59 minutes apart are converted to hours, otherwise to minutes
Not in the same minute and more than 59 seconds apart are converted to minutes, otherwise converted to "just now" or "later"
Accepts a limit parameter; when the number of seconds between the times exceeds the limit, no conversion is performed
```

### pipe Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|value|`'string' \|'number' \|'Date'`|-|The value converted by the pipe|
|limit|number|-|The first pipe parameter, the maximum limit timestamp; beyond this timestamp the absolute time is returned|
|compareDate|`'string' \|'number' \|'Date'`|-|The second pipe parameter, optional; the comparison time passed in; defaults to the current time|
|weekStartsOn|`1 \|2 \|3 \|4 \|5 \|6 \|0`|1|The third pipe parameter, optional; the index of the start day of each week, where 0 is Sunday|
