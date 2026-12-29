# RelativeTime Human-readable Time Conversion

Relative time.

#### How to Use



### Basic Usage



```vue
<template>
  <div>
    <div>
      <div>Before conversion</div>
      <div>After conversion</div>
    </div>
    <div v-for="item in dates">
      <div>{{ formatDate(item) }}</div>
      <div>
        <d-relative-time :valueDate="item" :limit="limit"></d-relative-time>
      </div>
    </div>
  </div>
</template>
<script setup>
import { ref } from 'vue';

const limit = 3 * 12 * 30 * 24 * 60 * 60;
const year_relation = new Date().setFullYear(new Date().getFullYear() - 2);
const month_relation = new Date().setMonth(new Date().getMonth() + 2);
const day_relation = new Date().setDate(new Date().getDate() + 4);
const minute_relation = new Date().setMinutes(new Date().getMinutes() + 43);
const just = new Date().setSeconds(new Date().getSeconds() - 30);
const over_limit = new Date().setFullYear(new Date().getFullYear() - 4);
const dates = [year_relation, month_relation, just, minute_relation, day_relation, over_limit];

const formatDate = item => {
  let date = new Date(item);
  let Y = date.getFullYear() + '/';
  let M = (date.getMonth() + 1 < 10 ? '0' + (date.getMonth() + 1) : date.getMonth() + 1) + '/';
  let D = date.getDate() + ' ';
  let h = (date.getHours() < 10 ? '0' + date.getHours() : date.getHours()) + ':';
  let m = (date.getMinutes() < 10 ? '0' + date.getMinutes() : date.getMinutes()) + ':';
  let s = date.getSeconds() < 10 ? '0' + date.getSeconds() : date.getSeconds();
  return Y + M + D + h + m + s;
};
</script>
```



###### RelativeTime Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|valueDate|`'string'\|'number'\|'Date'`|--|The value before conversion|
|limit|`number`|--|Maximum limit timestamp. If it exceeds this timestamp, the absolute time is returned|
|compareDate|`'string'\|'number'\|'Date'`|--|Optional. The time to compare against. Defaults to the current time|
|weekStartsOn|`1 \|2 \|3 \|4 \|5 \|6 \|0`|1|Optional. The index of the first day of the week. 0 is Sunday|
