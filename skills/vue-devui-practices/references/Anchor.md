# Anchor

Used to jump to a specified position on the page.

#### How to Use



### Scroll Container

  Specify the scroll container with the `container-id` property, and listen for anchor click events with `link-click` to prevent the browser's default behavior, achieving in-page navigation in single-page hash routing mode so that the page scrolls only within the desired specified container. Use the `mask-class` property to set a custom class name to highlight the scrolling target element.

```vue
<template>
  <d-row :gutter="10">
    <d-col :span="20">
      <div id="anchorContainer">
        <div id="sec-1">Sec 1</div>
        <div id="sec-2">Sec 2</div>
        <div id="sec-3">
          Sec 3
          <div id="sec-3-1">Sec 3-1</div>
          <div id="sec-3-2">Sec 3-2</div>
        </div>
      </div>
    </d-col>
    <d-col :span="4">
      <d-anchor :links="links" container-id="#anchorContainer" @link-click="handleClick"></d-anchor>
    </d-col>
  </d-row>
</template>

<script setup>
import { ref } from 'vue';

const links = ref([
  {
    key: 'sec-1',
    link: '#sec-1',
    title: 'Sec 1',
  },
  {
    key: 'sec-2',
    link: '#sec-2',
    title: 'Sec 2',
  },
  {
    key: 'sec-3',
    link: '#sec-3',
    title: 'Sec 3',
    children: [
      {
        key: 'sec-3-1',
        link: '#sec-3-1',
        title: 'Sec 3-1',
      },
      {
        key: 'sec-3-2',
        link: '#sec-3-2',
        title: 'Sec 3-2',
      },
    ],
  },
]);

const handleClick = (e, link) => {
  console.log('link', link);
};
</script>
```



### Anchor Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|links|`{ key, link, title, children }[]`|--|Data configuration items; can be nested via children.|
|is-affix|`boolean`|false|Fixed mode.|
|container-id|`string`|document.body|ID of the specified scroll container.|
|mask-class|`string`|--|Custom class name of the scrolling target element.|

### Anchor Events

|Event|Type|Description|
|:---|:---|:---|
|link-click|`Function(arg1: Event, arg2: { link: string, title: string })`|Anchor click event; the callback triggered after a click. link is the link of the clicked anchor, and title is the title text of the clicked node.|
|on-change|`Function(arg1)`|Listens for changes to the anchor link; callback after the anchor changes; // Parameter arg1: the id value of the current anchor.|
