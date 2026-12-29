# How to Use

Import it in your module:

```ts
import { DpHeaderLayoutModule } from '@avenueui/ng-devui-plus/layout/header-layout';
```

```html
<dp-header-layout>
  <dp-header-breadcrumb>
    <d-breadcrumb>
      <d-breadcrumb-item>
        <a>Project</a>
      </d-breadcrumb-item>
      <d-breadcrumb-item>
        <a>Mobile Client</a>
      </d-breadcrumb-item>
      <d-breadcrumb-item>
        <a>Pipeline</a>
      </d-breadcrumb-item>
      <d-breadcrumb-item>
        <a>Pipeline Details</a>
      </d-breadcrumb-item>
    </d-breadcrumb>
  </dp-header-breadcrumb>
  <dp-header-collapse-wrapper [collapsed]="collapsed">
    <dp-header-title-operation (clickBack)="onBack()"></dp-header-title-operation>
    <dp-header-title> Pipeline_12345 </dp-header-title>
    <dp-header-subtitle>
      <span>user001 Created on 2020/10/22 10:42:33 GMT+08:00</span>
      <i class="divide-line"></i>
      <span>API Release Pipeline_Big Beta</span>
    </dp-header-subtitle>
    <dp-aide-text-area>
      <span>Auxiliary information text</span>
    </dp-aide-text-area>
  </dp-header-collapse-wrapper>
  <!-- Destroy absolutely positioned elements when collapsed to avoid interaction after collapsing -->
  <dp-header-operate-area *ngIf="!collapsed">
    <d-button bsStyle="common" (click)="collapsed = !collapsed">Expand/Collapse</d-button>
    <d-button bsStyle="common">Save and Run</d-button>
    <d-button bsStyle="primary">Save</d-button>
  </dp-header-operate-area>
  <dp-header-tabs>
    <d-tabs type="wrapped">
      <d-tab *ngFor="let item of tabItems" [id]="item.id" [title]="item.title"></d-tab>
    </d-tabs>
  </dp-header-tabs>
</dp-header-layout>
```

```typescript
import { Component, OnInit } from '@angular/core';

@Component({
  selector: 'dp-basic',
  templateUrl: './basic.component.html',
  styleUrls: ['./basic.component.scss'],
})
export class BasicComponent {
  tabItems = [
    {
      id: 'tab1',
      title: 'Basic Information',
      disabled: true,
    },
    {
      id: 'tab2',
      title: 'Workflow',
    },
    {
      id: 'tab3',
      title: 'Parameter Settings',
    },
  ];

  collapsed = false;

  onBack() {
    console.log('back');
  }
}
```



## dp-header-title

### dp-header-title Events

|Event|Type|Description|
|---|---|---|
|clickBack|`EventEmitter<Event>`|Optional, callback when the back button is clicked|
|operationWidth|`number`|Optional, specifies the left margin of the title to prevent style problems such as shifting caused by slow content loading|

### dp-header-title Parameters

|Parameter|Type|Description|
|---|---|---|
|showBack|`boolean`|Optional, whether to show the default back button. Defaults to true|

### dp-header-collapse-wrapper Parameters

Elements wrapped by dp-header-collapse-wrapper can be collapsed upward via a parameter. Combined with scrolling, it improves page utilization

|Parameter|Type|Description|
|---|---|---|
|collapsed|`boolean`|Optional, whether to collapse the wrapped area. Defaults to false. Absolutely positioned interactive areas should use ng-if to destroy their DOM to avoid leftover interactive elements|
