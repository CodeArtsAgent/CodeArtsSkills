# How to Use

Import it in the module:

```typescript
import { DpCreateLayoutModule } from '@avenueui/ng-devui-plus/create-layout';
```

```html
<div>
  <p class="button-guiding-text">Click the button to enter the create page</p>
  <d-button icon="icon-add" style="margin-right: 16px" (btnClick)="onCreateClick()">Single-step Add</d-button>
</div>

<dp-create-layout [zIndex]="1001" *ngIf="createClicked">
  <dp-create-header [hasBack]="true" [titleText]="titleText" (backClick)="backCreation()"> </dp-create-header>
  <dp-create-wrapper>
    <dp-create-content-left>
      <ul>
        <li [ngClass]="{ 'step-active': true }">
          <i class="icon icon-edit-3-filled"></i>
          <span>Basic Information</span>
        </li>
      </ul>
    </dp-create-content-left>
    <dp-create-content style="min-width: 300px">
      <dp-create-content-child style="min-width: 500px">
        <span class="title">Basic Information</span>
        <form dForm [layout]="layoutDirection" ngForm style="margin-top: 20px">
          <d-form-item>
            <d-form-label [required]="true">Task Name</d-form-label>
            <d-form-control>
              <div style="width: 400px">
                <input dTextInput autocomplete="off" name="userName" />
              </div>
            </d-form-control>
          </d-form-item>
          <d-form-item>
            <d-form-label [required]="true">Code Source</d-form-label>
            <d-form-control>
              <dp-card-group [type]="'image'" [cardList]="imgCardList" [showSelectIcon]="true" [selectIconPos]="'top'">
                <ng-template #imgTemplate let-card="card">
                  <i class="{{ card.icon }}" style="transform: scale(0.6) translate(-40%, -40%)"></i>
                </ng-template>
                <ng-template #titleTemplate let-card="card">
                  <span [ngStyle]="{ 'font-weight': card.selected ? 'bold' : 'normal' }">{{ card.title }}</span>
                  <br />
                  <p [ngStyle]="{ 'font-weight': card.selected ? 'bold' : 'normal' }">Repository</p>
                </ng-template>
              </dp-card-group>
            </d-form-control>
          </d-form-item>
          <d-form-item>
            <d-form-label [required]="true">Authorization Credential</d-form-label>
            <d-form-control>
              <div style="width: 400px">
                <d-toggle [checked]="true"></d-toggle>
              </div>
            </d-form-control>
          </d-form-item>
          <d-form-item>
            <d-form-label [required]="true">Code Repository</d-form-label>
            <d-form-control>
              <div style="width: 400px">
                <input dTextInput autocomplete="off" name="userName" />
              </div>
            </d-form-control>
          </d-form-item>
          <d-form-item>
            <d-form-label [required]="true">Included Branches</d-form-label>
            <d-form-control>
              <div style="width: 400px">
                <d-checkbox-group [name]="'branch'" [options]="options" [direction]="'row'" [isShowTitle]="true"> </d-checkbox-group>
              </div>
            </d-form-control>
          </d-form-item>
          <d-form-item>
            <d-form-label [required]="false">Task Description</d-form-label>
            <d-form-control>
              <div style="width: 100%">
                <textarea dTextarea style="height: 100px" placeholder="Please Enter" id="textArea"></textarea>
              </div>
            </d-form-control>
          </d-form-item>
        </form>
      </dp-create-content-child>
      <dp-create-content-child style="min-width: 500px">
        <span class="title">Related Information</span>
        <form dForm [layout]="layoutDirection" ngForm style="margin-top: 20px">
          <d-form-item>
            <d-form-label [required]="true">Product Type</d-form-label>
            <d-form-control>
              <dp-card-group [cardList]="cardList2" [showSelectIcon]="true"> </dp-card-group>
            </d-form-control>
          </d-form-item>
          <d-form-item>
            <d-form-label [required]="true">Product Line</d-form-label>
            <d-form-control>
              <div style="width: 400px">
                <d-radio-group [name]="'season'" [values]="values" [(ngModel)]="choose" [direction]="'row'"> </d-radio-group>
              </div>
            </d-form-control>
          </d-form-item>
          <d-form-item>
            <d-form-label [required]="true">Product</d-form-label>
            <d-form-control>
              <div style="width: 400px">
                <input dTextInput autocomplete="off" name="userName" />
              </div>
            </d-form-control>
          </d-form-item>
          <d-form-item>
            <d-form-label [required]="true">R Version</d-form-label>
            <d-form-control>
              <div style="width: 400px">
                <input dTextInput autocomplete="off" name="userName" />
              </div>
            </d-form-control>
          </d-form-item>
          <d-form-item>
            <d-form-label [required]="true">C Version</d-form-label>
            <d-form-control>
              <div style="width: 400px">
                <input dTextInput autocomplete="off" name="userName" />
              </div>
            </d-form-control>
          </d-form-item>
          <d-form-item>
            <d-form-label [required]="false">Version Description</d-form-label>
            <d-form-control>
              <div style="width: 100%">
                <textarea style="height: 150px" dTextarea placeholder="Please Enter" id="textArea"></textarea>
              </div>
            </d-form-control>
          </d-form-item>
        </form>
      </dp-create-content-child>
    </dp-create-content>
    <dp-create-content-right>
      <p class="ds-more-info-title">Here, we can do more!</p>
      <p class="ds-more-info-text">
        In just a few simple steps, you can quickly create your component, and the code repository, template code, pipelines, runtime hosting, and related cloud services are automatically prepared for you.
      </p>
      <a class="devui-link ds-more-info-link" rel="noopener noreferrer">
        <span> Learn More </span>
        <i class="icon icon-chevron-right-2"></i>
      </a>
    </dp-create-content-right>
  </dp-create-wrapper>
  <dp-create-footer>
    <d-button bsSize="lg">OK</d-button>
    <d-button bsStyle="common" bsSize="lg" (btnClick)="backCreation()">Cancel</d-button>
  </dp-create-footer>
</dp-create-layout>
```

```typescript
import { Component, Renderer2 } from '@angular/core';
import { FormLayout } from '@avenueui/ng-devui';

@Component({
  selector: 'dp-basic',
  templateUrl: './basic.component.html',
  styleUrls: ['./basic.component.scss'],
})
export class BasicComponent {
  public titleText = 'Create a code check task';
  public createClicked = false;
  imgCardList = [
    {
      id: 1,
      title: 'codehub',
      icon: 'icon icon-codehub-tag80',
      selected: false,
    },
    {
      id: 2,
      title: 'github',
      icon: 'icon icon-github80',
      selected: true,
    },
    {
      id: 3,
      title: 'gitLab',
      icon: 'icon icon-gitLab80',
      selected: false,
      disable: true,
    },
    {
      id: 4,
      title: 'Gitee',
      icon: 'icon icon-gitee80',
      selected: false,
    },
    {
      id: 5,
      title: 'Generic git',
      icon: 'icon icon-git80',
      selected: false,
    },
  ];
  layoutDirection: FormLayout = FormLayout.Vertical;
  options = ['master', 'develop', 'release', 'test'];
  values = ['PBI', 'Microservice', 'EMAP'];
  choose = 'PBI';
  cardList2 = [
    {
      id: 1,
      title: 'gulp',
      img: './assets/card.png',
      selected: false,
    },
    {
      id: 2,
      title: 'npm',
      description: 'Use the Npm tool to manage software packages; supports building with vue and webpack',
      img: './assets/card.png',
      selected: true,
    },
    {
      id: 3,
      title: 'Maven',
      description: 'Build Java projects with Apache Maven',
      img: './assets/card.png',
      selected: false,
      disable: true,
    },
    {
      id: 4,
      title: 'Gradle',
      description: 'Build Java, Groovy, and Scala projects with the Gradle project automation build tool',
      img: './assets/card.png',
      selected: false,
    },
    {
      id: 5,
      title: 'Django',
      description: 'Django project build',
      img: './assets/card.png',
      selected: false,
    },
  ];

  constructor(private renderer: Renderer2) {}

  public onCreateClick(): void {
    this.createClicked = true;
    this.renderer.setStyle(document.body, 'overflow', 'hidden');
  }

  public backCreation(): void {
    this.createClicked = false;
    this.renderer.setStyle(document.body, 'overflow', 'unset');
  }
}
```



## dp-create-layout

### dp-create-layout Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|zIndex|`number`|1000|Optional. Sets the view display order of this create page|

### dp-create-layout Sections

|Tag|Description|
|---|---|
|dp-create-header|The header area, containing the back button on the left and the centered title; a custom header can also be passed in|
|dp-create-wrapper|The middle content area, for displaying the specific information of the create page, auxiliary descriptions, etc.|
|dp-create-footer|The footer area, mainly containing operations for the create page|

### dp-create-header Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|hasBack|`boolean`|true|Optional. Whether to configure the back button on the left of the header|
|goBackText|`string`|--|Optional. Configures the text of the header back button|
|titleText|`string`|--|Optional. Configures the header title text|
|titleImgUrl|`string`|--|Optional. Configures the img on the left of the header title; in actual applications, replace it with an image of your own service when using the component|
|template|`TemplateRef<any>`|--|Optional. Configures a custom header|
|titleImgTemplate|`TemplateRef<any>`|--|Optional. Configures a custom header title image; in actual applications, replace it with an image of your own service when using the component|

### dp-create-header Events

|Event|Type|Description|
|---|---|---|
|backClick|`EventEmitter<MouseEvent>`|The event emitted when creation is cancelled in the header area|

### dp-create-wrapper Sections

|Tag|Description|
|---|---|
|dp-create-content-left|The container for auxiliary information on the left of the main information display area of the create page|
|dp-create-content|The container for the main information display area of the create page|
|dp-create-content-child|When there are multiple specific white blocks, child sub-areas can be added inside content|
|dp-create-content-right|The container for auxiliary information on the right of the main information display area of the create page|

### dp-create-content Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|type|`normal` \|`embed`|`normal`|Optional. The content area type. The `embed` type has no background color or shadow|
