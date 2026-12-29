# Chart Card

## Basic Card

```vue
<template>
  <d-chart-card :interactive="true">
    <d-chart-card-title>Alert Statistics</d-chart-card-title>
    <d-chart-card-sub-title>Data outside of the South China and North China regions is under construction</d-chart-card-sub-title>
    <d-chart-card-operator>
      <d-tabs type="slider" :show-content="false" v-model="id">
        <d-tab id="tab1" title="South China">
        </d-tab>
        <d-tab id="tab2" title="North China">
        </d-tab>
      </d-tabs>
      <d-icon-group>
        <d-icon name="edit" operable disabled size="16px"></d-icon>
        <d-icon name="delete" operable size="16px"></d-icon>
      </d-icon-group>
    </d-chart-card-operator>
    <d-chart-card-content>
      <d-line-chart :data="lineChartDataBasic" @chartReady="onReady"></d-line-chart>
    </d-chart-card-content>
  </d-chart-card>
</template>
<script setup>
import { ref } from 'vue';

const id = ref('tab1');
const lineChartDataBasic = ref({
  axisData: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
  'Group A': [820, 932, 901, 934, 1290, 1330, 1320],
  'Group B': [223, 432, 801, 434, 1490, 1130, 1020],
});

const onReady = (instance) => {
  console.log(instance)
}
</script>
```

### Indicator Card

```vue
<template>
  <div>
    <d-indicator-card :interactive="true" width="240px">
      <d-indicator-content>
        <d-indicator-content-item> Number of Users </d-indicator-content-item>
        <d-indicator-content-item>
          <d-trend trendValue="263">24,998</d-trend>
        </d-indicator-content-item>
      </d-indicator-content>
    </d-indicator-card>

    <d-indicator-card :interactive="true" width="240px">
      <d-indicator-content>
        <d-indicator-content-item> Ratio of Slow Interfaces </d-indicator-content-item>
        <d-indicator-content-item>
          <d-trend trendValue="-18%" trendType="down">95%</d-trend>
        </d-indicator-content-item>
      </d-indicator-content>
    </d-indicator-card>
  </div>
  <div>
    <d-indicator-card width="240px" :interactive="true">
      <d-indicator-content>
        <d-indicator-content-item> Ratio of Slow Interfaces </d-indicator-content-item>
        <d-indicator-content-item>
          <d-trend trendValue="-18%" trendType="down" trendPosition="bottom">95%</d-trend>
        </d-indicator-content-item>
      </d-indicator-content>
      <d-indicator-charts>
        <d-line-chart :data="data" type="simple"></d-line-chart>
      </d-indicator-charts>
    </d-indicator-card>

    <d-indicator-card width="240px" :interactive="true">
      <d-indicator-content>
        <d-indicator-content-item> Number of Users </d-indicator-content-item>
        <d-indicator-content-item>
          <d-trend trendValue="263" trendPosition="bottom">24,998</d-trend>
        </d-indicator-content-item>
      </d-indicator-content>
      <d-indicator-charts>
        <d-bar-chart :data="data" type="simple"></d-bar-chart>
      </d-indicator-charts>
    </d-indicator-card>
  </div>
  <div>
    <d-indicator-card width="280px" :interactive="true">
      <d-indicator-content>
        <d-indicator-content-item>
          <img :src="img" />
        </d-indicator-content-item>
        <d-indicator-content-item> Number of Users </d-indicator-content-item>
        <d-indicator-content-item>
          <d-trend trendValue="-18%" trendType="down">95%</d-trend>
        </d-indicator-content-item>
      </d-indicator-content>
      <d-indicator-charts>
        <p>this week <span>+263</span></p>
        <d-bar-chart :data="data" type="simple"></d-bar-chart>
      </d-indicator-charts>
    </d-indicator-card>
    <d-indicator-card width="280px" :interactive="true">
      <d-indicator-content>
        <d-indicator-content-item>
          <img :src="img" />
        </d-indicator-content-item>
        <d-indicator-content-item> Ratio of Slow Interfaces </d-indicator-content-item>
        <d-indicator-content-item>
          <d-trend trendValue="-18%" trendType="down">95%</d-trend>
        </d-indicator-content-item>
      </d-indicator-content>
      <d-indicator-charts>
        <p>this week <span>+263</span></p>
        <d-line-chart :data="data" :chartConfig="{ showArea: true }" type="simple"></d-line-chart>
      </d-indicator-charts>
    </d-indicator-card>
  </div>
</template>
<script setup>
import { ref } from 'vue';

const data = {
  'axisData': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
  'Group A': [220, 332, 901, 934, 1290]
};
const img = '../../assets/demo-img.svg';
</script>
```

### ChartCard Sub-component Descriptions

|Component|Description|
|:---|:---|
|d-chart-card-title|Main title of the card|
|d-chart-card-sub-title|Subtitle of the card|
|d-chart-card-operator|Area of operation buttons in the upper right corner of the card|
|d-chart-card-content|Chart content area of the card|

### ChartCard Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|:---|
|width|`string`|'450px'|Optional, card width|[Basic Card](#basic-card)|
|height|`string`|'auto'|Optional, card height, adaptive by default|[Basic Card](#basic-card)|
|radiusSize|[RadiusSize](#radiussize)|'sm'|Optional, card border radius size, sm is 8px, lg is 16px|[Basic Card](#basic-card)|
|shadowType|[ShadowType](#shadowtype)|'shadow'|Optional, the card has a shadow by default; set to embed to disable the shadow|[Basic Card](#basic-card)|
|interactive|`Boolean`|'false'|Whether to enable the card hover interaction animation|[Basic Card](#basic-card)|

### IndicatorCard Sub-component Descriptions

|Component|Description|
|:---|:---|
|d-indicator-content|Content area of the indicator card|
|d-indicator-content-item|Content item of the indicator card|
|d-indicator-charts|Chart area of the indicator card|

### IndicatorCard Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|:---|
|width|`string`|'100%'|Optional, card width|[Indicator Card](#indicator-card)|
|height|`string`|'auto'|Optional, card height, adaptive by default|[Indicator Card](#indicator-card)|
|radiusSize|[RadiusSize](#radiussize)|'sm'|Optional, card border radius size, sm is 8px, lg is 16px|[Indicator Card](#indicator-card)|
|shadowType|[ShadowType](#shadowtype)|'shadow'|Optional, the card has a shadow by default; set to embed to disable the shadow|[Indicator Card](#indicator-card)|
|interactive|`Boolean`|'false'|Whether to enable the card hover interaction animation|[Indicator Card](#indicator-card)|

### Chart Card Type Definitions

#### RadiusSize

```ts
type RadiusSize = 'sm' | 'lg';
```

#### ShadowType

```ts
type ShadowType = 'shadow' | 'embed';
```
