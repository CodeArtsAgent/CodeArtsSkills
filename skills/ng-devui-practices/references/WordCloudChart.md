# How to Use

Install devui-charts

```bash
npm i @avenueui/devui-charts
```

Import in your module:

```ts
import { WordCloudChartModule } from '@avenueui/devui-charts/word-cloud-chart';
```

Use on the page:

```xml
<d-word-cloud-chart></d-word-cloud-chart>
```

## Basic demo

```html
<div style="text-align: center">
  <d-word-cloud-chart
    [data]="data"
    [chartConfig]="chartConfig"
    [width]="'700px'"
    [height]="'700px'"
    (chartReady)="onReady($event)"
  ></d-word-cloud-chart>
</div>

```

```ts
import { Component } from '@angular/core';

@Component({
  selector: 'd-demo-word-cloud-chart-basic',
  templateUrl: './word-cloud-chart-basic.component.html',
})
export class WordCloudChartBasicComponent {
  data = {
    axisData: ['Hot Word Cloud Chart'],
    Dream: [40],
    Yourself: [24],
    We: [14],
    Exam: [13],
    Student: [12],
    Life: [11],
    Things: [11],
    School: [11],
    Cannot: [10],
    Learn: [9],
    Change: [8],
    Only: [8],
    Result: [8],
    Praise: [7],
    Failure: [7],
    Mindset: [7],
    World: [7],
    Success: [7],
    What: [7],
    Like: [7],
    Know: [6],
    Enjoy: [6],
    Choice: [6],
    DoGood: [6],
    Joy: [6],
    Time: [6],
    Bold: [6],
    Self: [6],
    Living: [6],
    CompulsoryEducation: [6],
    Growth: [5],
    WillNot: [5],
    Energy: [5],
    Duration: [5],
    Evaluation: [5],
    Happiness: [5],
    Someone: [5],
    Existence: [5],
    Service: [5],
    Sunshine: [5],
    Realize: [4],
    Feel: [4],
    Need: [4],
    Obtain: [4],
    Block: [4],
    Surrender: [4],
    Encounter: [4],
    Share: [4],
    MustNot: [4],
    Destiny: [4],
    Process: [4],
    Content: [4],
    Myriad: [4],
    Parents: [4],
    TestQuestions: [4],
    Comfortable: [4],
    Nothing: [4],
    Education: [4],
    Harvest: [3],
    Become: [3],
    Receive: [3],
    Regret: [3],
    Alive: [3],
    Persist: [3],
    End: [3],
    Possess: [3],
    GiveUp: [3],
    Responsible: [3],
    Wealthy: [3],
    Cheer: [3],
    MoveForward: [3],
    Lose: [3],
    Think: [3],
    Requirement: [3],
    Proceed: [3],
    MeetStandard: [3],
    Opportunity: [3],
    Child: [3],
    Wonderful: [3],
    Mouth: [3],
    Scenery: [3],
    Individual: [3],
    Keyword: [3],
    Fortune: [3],
    Teacher: [3],
    Stage: [3],
    Weary: [3],
    Sober: [3],
    Poverty: [3],
    Kindness: [3],
    Anxiety: [3],
    Tolerance: [3],
    Same: [3],
    Then: [3],
    LongJourney: [3],
    Victory: [3],
    Positive: [3],
    Difficulty: [3],
    NotEnough: [2],
    Useless: [2],
    Running: [2],
    Lies: [2],
    WalkOut: [2],
    Possible: [2],
    Seek: [2],
    Sink: [2],
    Worry: [2],
    Occur: [2],
    Approach: [2],
    Understand: [2],
    Gratitude: [2],
    Discover: [2],
    Believe: [2],
    Decide: [2],
    Sweat: [2],
    Desperate: [2],
    Push: [2],
    Should: [2],
    Leave: [2],
    Sunrise: [2],
    Trouble: [2],
    Inspire: [2],
    Affect: [2],
    LetGo: [2],
    Want: [2],
    Smile: [2],
    CannotSee: [2],
    Exercise: [2],
    Relax: [2],
    Release: [2],
    Surpass: [2],
    SeeClearly: [2],
    Express: [2],
    FeelIt: [2],
    Communicate: [2],
    PutDown: [2],
    Equal: [2],
    Encourage: [2],
    Join: [2],
    Road: [2],
    Tail: [2],
    Motive: [2],
    Reality: [2],
    Vigor: [2],
    Meaning: [2],
    Loser: [2],
    Habit: [2],
    Body: [2],
    Spirit: [2],
    Ability: [2],
    Experience: [2],
    Inferiority: [2],
    AlwaysWill: [2],
    Oversplit: [2],
    Friend: [2],
    Simply: [2],
    Feeling: [2],
    Eyebrow: [2],
    Outcome: [2],
    Discouraged: [2],
    Everything: [2],
    AllThings: [2],
    Always: [2],
    Disappear: [2],
    InTheWorld: [2],
    TheOther: [2],
    Topic: [2],
    SportsBureau: [2],
    WholeCity: [2],
    Count: [2],
    TeachingProgress: [2],
    Standard: [2],
    Country: [2],
    EducationDept: [2],
    Region: [2],
    Supervision: [2],
    Rough: [2],
    Smart: [2],
    Lazy: [2],
    Health: [2],
    Happy: [2],
    Simple: [2],
    Important: [2],
    Cherish: [2],
    Regretful: [2],
    Pleasant: [2],
    Tough: [2],
    Peace: [2],
    Clear: [2],
    Affluent: [2],
    Sometimes: [2],
    Those: [2],
    Why: [2],
    Others: [2],
    More: [2],
    How: [2],
    That: [2],
    TheCity: [2],
    Schools: [2],
    KeepGoing: [2],
    TalkTooMuch: [2],
    TrueFace: [2],
    Control: [2],
    Work: [2],
    Tutor: [2],
    Develop: [2],
    Manage: [2],
    OverTime: [2],
    Unexpected: [2],
    LookWithHeart: [2],
    Blessed: [2],
    Quietly: [2],
    UnderstandIt: [2],
    EastSea: [2],
    WestMountain: [2],
    TakeRoot: [2],
    Liaoning: [2],
    Pain: [2],
    Brief: [2],
  };
  chartConfig = {
    rotationRange: [-30, 50],
    sizeRange:[14, 135],
  };
  onReady(echart) {
    console.log(echart);
  }
}

```

## d-word-cloud-chart

### d-word-cloud-chart Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|data|[`CommonDataSet`](#CommonDataSet)|--|Required. Word cloud chart data|
|type|`'basic'`|'basic'|Optional. Word cloud chart template style type|
|chartConfig|[`chartConfig`](#chartConfig)|--|Optional. Word cloud chart configuration parameters|
|customOption|`echart option`|--|Optional. Native echart option configuration. Custom configurations can override the component configuration; objects and arrays can override each other, and the 'undefined' string can delete properties|
|width|`string`|'100%'|Optional. Chart width|
|height|`string`|'400px'|Optional. Chart height|
|autoResize|`boolean`|true|Optional. Whether to adaptively change the size when the window changes|
|sharedUrl|`string`|''|Optional. Custom share URL when sharing images. Defaults to the current URL|
|autoShowNodata|`boolean`|true|Optional. Whether to automatically display the no-data image. Defaults to true. It should be actively disabled for small charts to avoid the no-data image not fitting|
|colorList|`string[]`|--|Optional. Pass a color palette to replace the default palette. Hex strings must be passed, e.g. ['#f50']|
|sizeListenerFunc|`(width: string, height: string) => {type?: string;config?: any;customOption?: any;}`|--|Optional. Pass a callback function that returns the responsive configuration. The returned items are object-merged with the original configuration|
|isDarkTheme|`boolean`|false|Optional. Specifies that the current chart theme is a dark theme, unaffected by the global theme|

### d-word-cloud-chart Events

|Parameter|Type|Default|Description|
|---|---|---|---|
|chartReady|`EventEmitter<any>`|--|Returns the echart instance after the chart is loaded|

## Interfaces & Type Definitions

### chartConfig

```ts
  chartConfig: {
    // Optional. Range of tilt angles
    rotationRange?: number[];

    // Optional. Angle gradient
    rotationStep?: number;

    // Optional. Range of font sizes
    sizeRange?: number[];

    // Optional. Spacing between words.
    gridSize?: number;

    // Whether to allow hover tooltip. Use it when the tooltip content needs to be scrolled
    canHoverTooltip?: boolean;

    // Optional. Shape of the word cloud. Defaults to circle. Available values: cardioid, diamond, triangle-forward, triangle, star
    shape?: 'circle' | 'cardioid' | 'diamond' | 'triangle-forward' | 'triangle' | 'pentagon' | 'star'; //

  };
```

### CommonDataSet

```ts
  /**
   * @example:
   *
   *data = {
    'axisData': ['Hot Word Cloud Chart'],
    'Study': [800],
    'PostgraduateExam': [610],
    'PartTime': [430],
    'Canteen': [400],
    'Tutoring': [240],
    'Senior': [220],
    'StudyPartner': [200],
    'Thesis': [190],
    'UpgradeDegree': [190],
    'Lecture': [160],
    'Recruitment': [360],
    'Library': [320],
    'RentHouse': [120],
    'Visit': [55],
    'Consult': [35],
    'Order': [20],
    'Click': [80]
  };
   */
  CommonDataSet {
    axisData: Array<string | number>;
    /**
     * properName is the data series name, and the value array is the corresponding data
     */
    [properName: string]: Array<number>;
  }
```
