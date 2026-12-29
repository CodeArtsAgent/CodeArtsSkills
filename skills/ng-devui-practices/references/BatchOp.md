# How to Use

Import it in the module:

```typescript
import { BatchOpModule } from '@avenueui/ng-devui-plus/batch-op';
```

Use it in the page:

```html
<dp-batch-op></dp-batch-op>
```

## dp-batch-op

### dp-batch-op Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|isShowBatchOp|`boolean`|false|Optional. Whether to display the batch operation box|
|movable|`boolean`|true|Optional. Whether the batch operation box can be dragged|
|width|`number`|800|Optional. The width of the batch operation box (`px`) (`Deprecated, use maxWidth instead`)|
|maxWidth|`number`|800|Optional. The maximum width of the batch operation box; the box width is expanded by its content (`px`)|
|zIndex|`number`|1000|Optional. The z-index value of the batch operation box|
|selectNumber|`number`|--|Optional. The number of batch operation data items|
|opDataItems|`any[]`|[]|Optional. The data items to be operated on|
|opNameMaxWidth|`number`|--|Optional. The maximum width of the description text of the operation buttons in the batch operation box; anything longer is truncated|
|opMenuAppendToBody|`boolean`|true|Optional. Whether the dropdown menu after collapsing operations is appended to body and adapts its popup direction|
|ops|[`IOpTypeInterface`](#ioptypeinterface)`[]`|[]|Optional. The operation buttons in the batch operation box|
|isSticky|`boolean`|false|Optional. Whether to fix it at the bottom of the page|
|type|[`BatchOperationType`](#batchOperationType)|'normal'|Optional. Normal type or compact type: `'normal' \|'compact'`|
|collapseOps|`boolean`|false|Optional. Whether to collapse operations via "more" when the maximum width is exceeded|

### dp-batch-op Events

|Event|Type|Description|
|---|---|---|
|closeEmit|`EventEmitter<>`|The event triggered when the batch operation box is closed|
|batchOpEmit|`EventEmitter<{type: string, data: any}>`|The event triggered by an operation button during a batch operation|

## Interface & Type Definitions

### IOpTypeInterface

```typescript
export interface IOpTypeInterface {
  name: string;
  styleClassName: string;
  type: string;
  disabled?: boolean;
  disabledTip?: string | TemplateRef<any>;
  operationTip?: string | TemplateRef<any>;
}
```

### BatchOperationType

```typescript
export type BatchOperationType = 'normal' | 'compact';
```
