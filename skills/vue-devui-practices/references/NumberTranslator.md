# NumberTranslator Number Translator

Number format conversion.

## Basic Usage

```vue
<template>
  <div>
    <div>Before conversion</div>
    <div>Type</div>
    <div>After conversion</div>
  </div>
  <div v-for="item in data">
    <div>{{ item.number }}</div>
    <div>{{ item.type }}</div>
    <div>
      <d-number-translator :value="item.number" :type="item.type"></d-number-translator>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const data = ref([
  {
    number: 123123123.223,
    type: 'comma',
  },
  {
    number: 232314212,
    type: 'unit',
  },
  {
    number: 231232132,
    type: 'flow',
  },
  {
    number: 231232132,
    type: 'exponent',
  },
]);
</script>
```



### NumberTranslator Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|value|`string \|number`|--|The value to convert|
|type|`'comma' \|'unit' \|'flow' \|'exponent'`|'comma'|Conversion type: thousands comma, unit, flow, and scientific notation, respectively.|
|fixed-num|`number`|2|Number of decimal places to keep|

### Conversion Type Descriptions

[Conversion standard reference](https://zh.wikipedia.org/wiki/%E5%9B%BD%E9%99%85%E5%8D%95%E4%BD%8D%E5%88%B6%E8%AF%8D%E5%A4%B4)

#### comma

Converts the number to integer part with thousands separators

#### unit

Unit type. Converts units by k (thousand), M (million), G (giga), T (tera)

#### flow

Converts to flow units. Converts by maximum flow to kb, Mb, Gb, Tb

#### exponent

Converts to a string in scientific notation, e.g. 2.34e12
