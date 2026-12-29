# Steps Steps Bar

Guides users to complete tasks step by step.

#### How to Use



## Basic Usage



```vue
<template>
  <d-steps v-model="activeStep">
    <d-step title="Basic Information"></d-step>
    <d-step title="Select Code Source"></d-step>
    <d-step title="Select Build Template"></d-step>
  </d-steps>
  <d-button @click="nextStep">Next</d-button>
</template>

<script setup>
import { ref } from 'vue';

const activeStep = ref(0);

const nextStep = () => {
  if (activeStep.value > 2) {
    activeStep.value = 0;
  } else {
    activeStep.value++;
  }
};
</script>
```



### Steps Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|v-model|`number`|0|The currently active step|
|space|`number`|--|Optional, the spacing of the steps|
|align-center|`boolean`|false|Optional, center alignment|
|direction|[IStepsDirection](#istepsdirection)|'horizontal'|Optional, the direction of the steps bar|
|simple|`boolean`|false|Optional, whether to use simple mode|

### Step Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|title|`string`|--|Required, the title of the step|
|description|`string`|--|Optional, the description of the step|
|icon|`string`|--|Optional, customize the icon of the step|
|status|[IStepStatus](#istepstatus)|--|Optional, the status of the step|

### Step Slots

|Name|Description|Parameter|
|:---|:---|:---|:---|
|icon|The icon of the step|`color`, the icon color|--|
|title|The title of the step|||
|description|The description of the step|||

### Steps Type Definitions

#### IStepsDirection

```ts
export type IStepsDirection = 'horizontal' | 'vertical';
```

#### IStepStatus

```ts
export type IStepStatus = 'wait' | 'process' | 'finish' | 'success' | 'error';
```
