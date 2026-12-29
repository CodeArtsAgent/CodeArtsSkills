# How to Use

Import in your module:

```ts
import { StatusModule } from "@avenueui/ng-devui/status";
```

```html
<section>
  <d-status type="success">Success</d-status>
  <d-status type="error">Error</d-status>
  <d-status type="warning">Warning</d-status>
  <d-status type="initial">Initial</d-status>
  <d-status type="waiting">Waiting</d-status>
  <d-status type="running">Running</d-status>
  <d-status type="invalid">Invalid</d-status>
  <d-status type="skipped">Skipped</d-status>
  <d-status type="canceled">Canceled</d-status>
</section>
```

```typescript
import { Component } from "@angular/core";

@Component({
  selector: "d-basic",
  templateUrl: "./basic.component.html",
})
export class BasicComponent {}
```

## d-status

### d-status Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|type|`success\|error\|warning\|waiting\|running\|invalid\|initial\|skipped\|canceled`|--|Required. Type. Values: success, error, warning, waiting, running, invalid, initial, skipped, canceled|[Basic Usage](demo#basic-usage)|
