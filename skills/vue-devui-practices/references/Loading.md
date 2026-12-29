# Loading Loading Indicator

Indicates to the user that the page is executing an instruction and that they need to wait.

#### How to Use

When executing an instruction takes a long time (several seconds or more), show the user the in-progress state.

## Basic Usage

Shows the basic usage in the scenario of loading table data.

```vue
<template>
  <d-button type="primary" @click="fetchTableData">click me!</d-button>
  <table
    v-dLoading="loadingStatus"
    :backdrop="true"
    position-type="relative"
    :view="{ top: '50%', left: '50%' }"
    :z-index="100"
  >
    <thead>
      <tr>
        <th>FirstName</th>
        <th>LastName</th>
        <th>UserName</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="(item, index) in datas" :key="index">
        <td>{{ item.firstName }}</td>
        <td>{{ item.lastName }}</td>
        <td>{{ item.userName }}</td>
      </tr>
    </tbody>
  </table>
</template>

<script setup>
import { ref } from 'vue';

const loadingStatus = ref(false);
const datas = ref([]);
const fetchTableData = () => {
  loadingStatus.value = true;

  setTimeout(() => {
    datas.value = [
      {
        firstName: 'Vang',
        lastName: 'Burton',
        userName: 'Byrd',
      },
      {
        firstName: 'Talley',
        lastName: 'Atkins',
        userName: 'Tanner',
      },
      {
        firstName: 'Eaton',
        lastName: 'Byers',
        userName: 'Valdez',
      },
    ];
    loadingStatus.value = false;
  }, 2000);
};
</script>
```

### Service Mode

  Use the service approach to load the loading component in full screen or on a specified host.

```vue
<template>
  <d-button type="primary" :width="220" @click="serviceToBody">click me show full screen loading!</d-button>
  <d-button type="primary" :width="220" @click="serviceToBody1">Infinite service invocation mode</d-button>
  <d-button type="primary" :width="200" v-if="isShow" @click="openTargetLoading">
    click me show loading in target!
  </d-button>
  <d-button type="primary" :width="200" v-else bsStyle="common" @click="closeTargetLoading">
    click me close loading in target!
  </d-button>
  <div id="me">loading will show here3</div>
</template>

<script setup>
// After using automatic on-demand import, the service needs to be imported and used as follows
// import { LoadingService } from '@devui/vue-devui/loading';
// LoadingService.open()
import { ref, getCurrentInstance } from 'vue';

// After installing the component via use, it can be used as follows
const { proxy } = getCurrentInstance();
const isShow = ref(true);
const resultTarget = ref(null);

const serviceToBody = function () {
  const results = proxy.$loadingService.open();

  setTimeout(() => {
    results.loadingInstance.close();
  }, 2000);
};

const serviceToBody1 = function () {
  const results = proxy.$loadingService.open({
    'loading-type': 'infinity',
  });

  setTimeout(() => {
    results.loadingInstance.close();
  }, 2000);
};

const openTargetLoading = function () {
  resultTarget.value = proxy.$loadingService.open({
    target: document.querySelector('#me'),
    message: 'One moment please...',
    'position-type': 'relative',
    'z-index': 1,
  });
  isShow.value = false;
};

const closeTargetLoading = function () {
  proxy.resultTarget.loadingInstance.close();
  isShow.value = true;
};
</script>
```

### dLoading Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|
|v-dLoading|`Array<Promise<any>> \|Boolean \|undefined`|`--`|Optional, directive mode, controls the loading state|
|target|`element`|`document.body`|Optional, service mode, the DOM node that the Loading needs to cover|
|message|`string`|`--`|Optional, prompt message while loading|
|loading-template-ref|`VNode`|`--`|Optional, custom loading template|
|backdrop|`boolean`|`true`|Optional, whether to show the backdrop while loading|
|position-type|`string`|`relative`|Optional, specifies the positioning type of the `dLoading` host element; values are the same as the CSS position property.|
|view|`{top?:string,left?:string} `|`{top: '50%', left: '50%'}`|Optional, adjusts the display position of loading, relative to the distance from the top and left of the host element|
|z-index|`number`|`--`|Optional, z-index value of the loading indicator|
|loading-type|`string`|`default\|infinity`|Optional, you can choose the infinity version of loading|
