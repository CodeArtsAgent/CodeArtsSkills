# Timeline

A timeline display component.

#### How to Use



## Basic Usage

Configure the timeline arrangement direction via the `direction` prop; the default value is `vertical`.


```vue
<template>
  <div>
    <d-radio-group direction="row" v-model="choose">
      <d-radio v-for="item in list" :key="item" :value="item">
        {{ item }}
      </d-radio>
    </d-radio-group>
    <d-timeline :direction="choose" center>
      <d-timeline-item center v-for="(item, index) in timeAxisList" :key="index" :time="item.time" :dot-color="item.dotColor">
        {{ item.text }}
      </d-timeline-item>
    </d-timeline>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const list = ref(['vertical', 'horizontal']);
const choose = ref('vertical');
const timeAxisList = ref([
  {
    text: 'Download',
    time: '2021-10-1',
  },
  {
    text: 'Check',
    time: '2021-10-2',
    dotColor: 'var(--devui-success)',
  },
  {
    text: 'Build',
    time: '2021-10-3',
    dotColor: 'var(--devui-danger)',
  },
  {
    text: 'Depoy',
    time: '2021-10-4',
    dotColor: 'var(--devui-warning)',
  },
  {
    text: 'End',
    time: '2021-10-5',
    dotColor: 'var(--devui-waiting)',
  },
]);
</script>
```



### Timeline Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|direction|[TimelineDirection](#timelinedirection)|`vertical`|Sets the timeline direction|
|center|`boolean`|`false`|When the direction is `horizontal`, whether to center the content|
|mode|[Mode](#mode)|`normal`|Optional, in `normal` mode content is laid out in the default direction,<br>in `alternative` mode content is laid out alternately|
|time-position|[TimePosition](#timeposition)|`left`|Optional, defines the position of the time parameter only when `direction` is `vertical`<br>(global setting; when it conflicts with the `mode` prop, `mode` takes precedence)|

### TimelineItem Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|time|`string`|--|Optional, the time|
|text|`string`|--|Optional, the text content|
|dot-color|`string`|`var(--devui-placeholder)`|Optional, custom color of the time dot|
|line-style|[LineStyle](#linestyle)|`solid`|Optional, sets the line style (if not set, the last element of the timeline defaults to `none`)|
|line-color|`string`|`var(--devui-dividing-line)`|Optional, sets the line color|
|position|[Position](#position)|When `direction` is `vertical`, default: `right`;<br>when `direction` is `horizontal`, default: `bottom`|Optional, sets the position where the content appears; if there is a time, the time is placed in the opposite position|
|time-position|[TimePosition](#timeposition)|`left`|Optional, defines the position of the time parameter only when `direction` is `vertical` (global setting; when it conflicts with the `position` prop, `position` takes precedence)|
|type|[Type](#type)|`primary`|Optional, the type of the time point|

### TimelineItem Slots

|Parameter|Description|
|:---|:---|
|default|Custom content|
|dot|Custom timeline dot|
|time|Custom time|
|extra|Custom extra element between two time points|

### Timeline Type Definitions

#### TimelineDirection

```ts
type TimelineDirection = 'vertical' | 'horizontal';
```

#### Mode

```ts
type Mode = 'normal' | 'alternative';
```

#### TimePosition

```ts
type TimePosition = 'left' | 'bottom';
```

#### LineStyle

```ts
type LineStyle = 'solid' | 'dashed' | 'dotted' | 'none';
```

#### Type

```ts
type Type = 'primary' | 'success' | 'warning' | 'error';
```

#### Position

```ts
type Position = 'top' | 'bottom' | 'left' | 'right';
```
