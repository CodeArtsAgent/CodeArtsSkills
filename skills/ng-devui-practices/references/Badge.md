# How to Use

Import it in the module:

```ts
import { BadgeModule } from "@avenueui/ng-devui/badge";
```

When there is a wrapped element, the badge and count are displayed in the upper right corner.

```html
<div>
  <d-badge [count]="6" status="success">
    <div>Message</div>
  </d-badge>
  <d-badge [count]="14" status="waiting">
    <div>Message</div>
  </d-badge>
  <d-badge [count]="6" status="danger">
    <div>Message</div>
  </d-badge>
  <d-badge [count]="14" [maxCount]="10" status="warning">
    <div>Message</div>
  </d-badge>
</div>
```

## d-badge

### d-badge Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|count|`number`|--|Optional. Sets the number displayed in the basic badge and the count badge|[Basic Badge](demo#badge-basic)|
|maxCount|`number`|99|Optional. Sets the maximum number that can be displayed in the basic badge and the count badge. When count > maxCount, maxCount+ is displayed|[Basic Badge](demo#badge-basic)|
|showDot|`boolean`|false|Optional. When true, it is a dot badge (with a wrapped element) or a status badge (without a wrapped element); when false, it is a basic badge (with a wrapped element) or a count badge (without a wrapped element)|[Dot Badge](demo#badge-dot)|
|status|`BadgeStatusType`|--|Optional. The status color: 'danger' \|'warning' \|'waiting' \|'success' \|'info' \|'common'|[Basic Badge](demo#badge-basic)|
|position|`BadgePositionType`|'top-right'|Optional. The badge position: 'top-left' \|'top-right' \|'bottom-left' \|'bottom-right'|[Badge Position](demo#position)|
|offset|`[number, number]`|--|Optional. The badge position offset when there is a wrapped element, in the format [x,y], in px. x is the offset relative to right (right: -x `px`), and y is the offset relative to top (top: -y `px`)|[Customize](demo#custom)|
|bgColor|`string`|--|Optional. Custom badge color. In this case, the badge status color set by the status parameter is invalid|[Customize](demo#custom)|
|textColor|`string`|--|Optional. You can customize the badge text color|[Customize](demo#custom)|
