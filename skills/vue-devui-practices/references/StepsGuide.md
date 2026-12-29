# StepsGuide Operation Guide

Guides users to understand business usage logic components.

#### How to Use



## Basic Usage

Set a set of operation guide information to be displayed in sequence. `final-step-btn-txt` is used to set the text of the button on the last step.


```vue
<template>
  <d-button @click="handleClick(0)">Step 1</d-button>
  <d-button @click="handleClick(1)">Step 2</d-button>
  <d-button @click="handleClick(2)">Step 3</d-button>
  <d-steps-guide
    ref="stepRef"
    :steps="steps"
    v-model:step-index="stepIndex"
    final-step-btn-txt="OK"
    :step-change="handleStepChange"
    @guide-close="handleGuideClose"
  ></d-steps-guide>
</template>
<script setup>
import { reactive, ref, onMounted } from 'vue';

const steps = ref([
  { title: 'Basic Usage 1', content: 'Used when the business launches a new feature, or when complex business logic needs to guide the user.', trigger: '.step-1' },
  { title: 'Basic Usage 2', content: 'Used when the business launches a new feature, or when complex business logic needs to guide the user.', trigger: '.step-2' },
  { title: 'Basic Usage 3', content: 'Used when the business launches a new feature, or when complex business logic needs to guide the user.', trigger: '.step-3' },
]);
const stepIndex = ref(-1);
const stepRef = ref(null);
const handleClick = index => {
  stepRef.value.setCurrentIndex(index);
};
const handleStepChange = (index, prevIndex) => {
  return true;
};
const handleGuideClose = () => {
  console.log('steps guide close');
};
</script>
```



### StepsGuide Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|steps|[Step[]](#step)|[]|Required, the array of operation guide steps|
|step-index|number|--|Optional, represents the index of the current guide; -1 means the guide is in the closed state|
|z-index|number|1100|Optional, used to adjust the display level of the guide information|
|show-close|boolean|true|Optional, whether to display the close button|
|show-dots|boolean|true|Optional, whether to display the dots representing the navigation guide order|
|scroll-to-target-switch|boolean|true|Optional, whether to automatically scroll the page to the dom where the guide information is displayed|
|step-change|`() => boolean`|() => true|Optional, executed before switching steps; the returned boolean value determines whether to display the current step|
|final-step-btn-txt `2.42.0`|`string`|--|Optional, the text of the button on the last step|

### StepsGuide Events

|Event Name|Type|Description|
|:---|:---|:---|
|guide-close|`Function(index: number)`|Optional, triggered when the guide is closed, returns the index at the time of closing|

### StepsGuide Slots

|Slot Name|Parameter|Description|
|:---|:---|:---|
|title|[Step](#step)|Optional, customize the title of the guide|
|content|[Step](#step)|Optional, customize the content of the guide|

### Type Definitions

#### Step

```ts
interface Step {
  title: string;
  content: string;
  trigger: string;
  target?: string;
  position?: PositionConf | PositionType;
}
```

#### PositionConf

```ts
interface PositionConf {
  left: number;
  top: number;
  type: PositionType;
}
```

#### PositionType

```ts
type PositionType =
  | 'top-left'
  | 'top'
  | 'top-right'
  | 'left-top'
  | 'left'
  | 'left-bottom'
  | 'right-top'
  | 'right'
  | 'right-bottom'
  | 'bottom-left'
  | 'bottom'
  | 'bottom-right';
```
