# DragDrop

The drag-and-drop component is relatively complex and registers some methods and services on the app; importing the directives directly may cause issues during use, so it is recommended to import on demand as follows:

```ts
import DragDrop from '@devui/vue-devui/dragdrop';

app.use(DragDrop);
```

## Basic Usage

  Drag from one container to another, with sorting support.

```vue
<script setup>
import { reactive } from 'vue';

const data = reactive({
  list1: [
    { name: 'Visual Studio Code' },
    { name: 'WebStorm' },
    { name: 'Sublime' },
    { name: 'Atom (disabled)', disabled: true }
  ],
  list2: [],
  list3: [],
});

function onDrop(e, targetArray) {
  let index = e.dropIndex;
  const fromIndex = e.dragFromIndex;
  const item = e.dragData.item;
  if (index !== -1) {
    if (fromIndex !== -1 && index > fromIndex) {
      index--;
    }
    targetArray.splice(index, 0, fromIndex === -1 ? item : targetArray.splice(fromIndex, 1)[0]);
  } else {
    targetArray.push(item);
  }
  if (fromIndex === -1) {
    removeItem(item, e.dragData.parent);
  }
}

function removeItem(item, list) {
  const index = list.map(e => e.name).indexOf(item.name);
  list.splice(index, 1);
}

function log(...v) {
  console.log(...v);
}
</script>

<template>
  <div>
    <div>
      <div>Draggable Item</div>
      <ul>
        <li
          v-dDraggable="{
            dragScope: 'default-css',
            dragData: { item: item, parent: data.list1 },
            disabled: item.disabled,
            '@dragStartEvent': log,
            '@dragEndEvent': log,
            '@dragEndEvent': log,
          }"
          v-for="item in data.list1"
        >
          {{ item.name }}
        </li>
      </ul>
    </div>

    <div>
      <div>Drop Area With Sortable Function</div>
      <ul v-dSortable>
        <li
          v-dDraggable="{
            dragScope: 'default-css',
            dragData: { item: item, parent: data.list2 },
            disabled: item.disabled,
          }"
          v-for="item in data.list2"
        >
          {{ item.name }}
        </li>
      </ul>
    </div>

    <div>
      <div>Drop Area Without Sortable Function</div>
      <ul>
        <li
          v-dDraggable="{
            dragScope: 'default-css',
            dragData: { item: item, parent: data.list3 },
            disabled: item.disabled,
          }"
          v-for="item in data.list3"
        >
          <div>
            {{ item.name }}
          </div>
        </li>
      </ul>
    </div>
  </div>
</template>
```



### Multi-level Tree Drag

  Sorting allows dropping onto elements, with hierarchical nesting support.

```vue
<script setup>
import { reactive } from 'vue';

const data = reactive({
  list1: [
    { name: 'Visual Studio Code' },
    { name: 'Sublime' },
    { name: 'Atom' }
  ],
  list2: [
    { name: 'WebStorm', children: [{ name: 'notepad++' }] }
  ],
});

function onDrop(e, list) {
  const target = list;
  const item = e.dragData.item;
  const parent = e.dragData.parentList;
  const indexOfParent = e.dragData.index;
  const dropIndex = e.dropIndex;
  const fromIndex = e.dragFromIndex;
  const dropOnItem = e.dropOnItem;

  let index = dropIndex;
  if (target === parent && dropIndex > fromIndex) {
    index--;
  }
  parent.splice(indexOfParent, 1);
  if (dropOnItem) {
    target[index].children = target[index].children || [];
    target[index].children.push(item);
    return;
  }
  if (index < 0) {
    target.push(item);
    return;
  }
  target.splice(index, 0, item);
}
</script>
<template>
  <div v-if="!parentItem">
    <div>
      <h4>Draggable Items</h4>
      <ul>
        <li
          v-for="(item, i) in data.list1"
          v-dDraggable="{
            dragScope: 'drop-area',
            dragData: { item: item, parentList: data.list1, index: i },
          }"
        >
          <div>{{ item.name }}</div>
        </li>
      </ul>
    </div>

    <div>
      <h4>Tree Sortable Area</h4>
      <ul
        v-dSortable
        v-dDroppable="{
          dropScope: 'drop-area',
          allowDropOnItem: true,
          nestingTargetRect: { height: 30 },
          dragOverItemClass: 'drag-over-item',
          '@dropEvent': e => onDrop(e, data.list2),
        }"
      >
        <li
          v-for="(item, i) of data.list2"
          v-dDraggable="{
            dragScope: 'drop-area',
            dragHandleClass: 'drag-handle',
            dragData: { item: item, parentList: data.list2, index: i },
          }"
        >
          <div>{{ item.name }}</div>
          <demo-item v-if="item.children?.length" :parentItem="item"></demo-item>
        </li>
      </ul>
    </div>
  </div>

  <ul
    v-else
    v-dSortable
    v-dDroppable="{
      dropScope: 'drop-area',
      allowDropOnItem: true,
      nestingTargetRect: { height: 30 },
      dragOverItemClass: 'drag-over-item',
      '@dropEvent': e => onDrop(e, parentItem.children),
    }"
  >
    <li
      v-for="(item, i) of parentItem.children"
      v-dDraggable="{
        dragHandleClass: 'drag-handle',
        dragScope: 'drop-area',
        dragData: { item: item, parentList: parentItem.children, index: i },
      }"
    >
      <div>{{ item.name }}</div>
      <demo-item v-if="item.children?.length" :parentItem="item"></demo-item>
    </li>
  </ul>
</template>
```



### Drag Follow with Real Element

  Allows a non-translucent element to follow the cursor while dragging. You can also use appendToBody: when the parent object at the source position will be destroyed after the drag leaves, the clone needs to be attached to the body to prevent it from being destroyed. By default, styles are copied to ensure that the style of the cloned real element in the body is correct, but some styles and attributes that deeply depend on DOM node positions may fail and need manual adjustment.

```vue
<script setup>
import { reactive, ref } from 'vue';

const data = reactive({
  list1: [
    { name: 'Visual Studio Code' },
    { name: 'WebStorm' },
    { name: 'Sublime' },
    { name: 'Atom' }
  ],
  list2: [],
});

const appendToBody = ref(false);

function onDrop(e) {
  let index = e.dropIndex;
  const fromIndex = e.dragFromIndex;
  if (index !== -1) {
    if (fromIndex !== -1 && index > fromIndex) {
      index--;
    }
    data.list2.splice(index, 0, fromIndex === -1 ? e.dragData : data.list2.splice(fromIndex, 1)[0]);
  } else {
    data.list2.push(e.dragData);
  }
  if (fromIndex === -1) {
    removeItem(e.dragData, data.list1);
  }
}

function removeItem(item, list) {
  const index = list.findIndex(e => e.name === item.name);
  list.splice(index, 1);
}
</script>
<template>
  <div>
    <div>
      <h4>Draggable Items</h4>
      <ul>
        <li
          v-dDraggable="{
            enableDragFollow: true,
            dragFollowOptions: { appendToBody: appendToBody },
            dragOverClass: 'box-shadow',
            dragScope: 'default-css',
            dragData: item,
          }"
          v-for="item in data.list1"
        >
          {{ item.name }}
        </li>
      </ul>
    </div>

    <div>
      <h4>Drop Area with Sortable</h4>
      <ul
        v-dSortable
        v-dDroppable="{
          dropScope: 'default-css',
          '@dropEvent': $event => onDrop($event),
        }"
      >
        <li
          v-dDraggable="{
            enableDragFollow: true,
            dragFollowOptions: { appendToBody: appendToBody },
            dragOverClass: 'box-shadow',
            dragScope: 'default-css',
            dragHandleClass: 'drag-handle',
            dragData: item,
          }"
          v-for="item in data.list2"
        >
          {{ item.name }}
        </li>
      </ul>
    </div>

    <div>
      <d-switch v-model="appendToBody"></d-switch>
      <span>appendToBody</span>
    </div>
  </div>
</template>
```



### Cross-edge Swap

  Setting switchWhileCrossEdge allows swapping when crossing the edge. Note: it cannot be used together with dropOnItem; it is invalid when dropOnItem is true.

```vue
<script setup>
import { reactive } from 'vue';

const data = reactive({
  list: [
    { name: 'Visual Studio Code' },
    { name: 'WebStorm' },
    { name: 'Sublime' },
    { name: 'Atom' }
  ]
});

function onDrop(e) {
  let index = e.dropIndex;
  const fromIndex = e.dragFromIndex;

  if (index !== -1) {
    if (fromIndex !== -1 && index > fromIndex) {
      index--;
    }
    data.list.splice(index, 0,
      fromIndex === -1 ? e.dragData : data.list.splice(fromIndex, 1)[0]);
  } else {
    data.list.push(e.dragData);
  }
}
</script>
<template>
  <div>
    <div>Drag Drop Sort Area</div>
    <ul
      v-dSortable
      v-dDroppable="{
        switchWhileCrossEdge: true,
        dropScope: 'default-switch',
        '@dropEvent': onDrop,
      }"
    >
      <li
        v-dDraggable="{
          dragScope: 'default-switch',
          dragHandleClass: 'drag-handle',
          dragData: item,
        }"
        v-for="item in data.list"
      >
        {{ item.name }}
      </li>
    </ul>
  </div>
</template>
```



### External Drop Position: Closest, Before, After

  Use defaultDropPostion to configure whether an element dragged to an area outside the sorter is added to the front or the back of the list by default when dropped; the default is closest ('closest').

```vue
<script setup>
import { reactive } from 'vue';

const data = reactive({
  list1: [{ name: 'Visual Studio Code' }],
  list2: [{ name: 'WebStorm' }],
  list3: [{ name: 'Sublime' }],
  list4: [{ name: 'Atom' }],
});

function onDrop(e, targetArray) {
  let index = e.dropIndex;
  const fromIndex = e.dragFromIndex;
  const parentArray = e.dragData.parent;
  const item = e.dragData.item;

  if (index !== -1) {
    if (fromIndex !== -1 && index > fromIndex) {
      index--;
    }
    targetArray.splice(index, 0, fromIndex === -1 ? item : targetArray.splice(fromIndex, 1)[0]);
  } else {
    targetArray.push(item);
  }

  if (fromIndex === -1) {
    removeItem(item, parentArray);
  }
}

function removeItem(item, list) {
  const index = list.findIndex(e => e.name === item.name);
  list.splice(index, 1);
}
</script>
<template>
  <div>
    <h4>Items</h4>
    <ul>
      <li
        v-dDraggable="{
          dragScope: 'default-position',
          dragHandleClass: 'drag-handle',
          dragData: { item: item, parent: data.list1 },
        }"
        v-for="item in data.list1"
      >
        {{ item.name }}
      </li>
    </ul>

    <div>
      <h4>Drop here to add to the top</h4>
      <ul
        v-dSortable
        v-dDroppable="{
          switchWhileCrossEdge: true,
          dropScope: 'default-position',
          defaultDropPosition: 'before',
          '@dropEvent': e => onDrop(e, data.list2),
        }"
      >
        <li
          v-dDraggable="{
            dragScope: 'default-position',
            dragHandleClass: 'drag-handle',
            dragData: { item: item, parent: data.list2 },
          }"
          v-for="item in data.list2"
        >
          {{ item.name }}
        </li>
      </ul>
    </div>

    <div>
      <h4>Drop here to add to the bottom</h4>
      <ul
        v-dSortable
        v-dDroppable="{
          switchWhileCrossEdge: true,
          dropScope: 'default-position',
          defaultDropPosition: 'after',
          '@dropEvent': e => onDrop(e, data.list3),
        }"
      >
        <li
          v-dDraggable="{
            dragScope: 'default-position',
            dragHandleClass: 'drag-handle',
            dragData: { item: item, parent: data.list3 },
          }"
          v-for="item in data.list3"
        >
          {{ item.name }}
        </li>
      </ul>
    </div>

    <div>
      <h4>Drop here to add to the nearest place (top)</h4>
      <ul
        v-dSortable
        v-dDroppable="{
          switchWhileCrossEdge: true,
          dropScope: 'default-position',
          defaultDropPosition: 'closest',
          '@dropEvent': e => onDrop(e, data.list4),
        }"
      >
        <li
          v-dDraggable="{
            dragScope: 'default-position',
            dragHandleClass: 'drag-handle',
            dragData: { item: item, parent: data.list4 },
          }"
          v-for="item in data.list4"
        >
          {{ item.name }}
        </li>
      </ul>
      <div>Drop here to add to the nearest place (bottom)</div>
    </div>
  </div>
</template>
```



### Drag Scroll Container Enhancement

  Used together with the dDropScrollEnhanced directive to allow accelerated scrolling toward both sides when dragging to the edge.

```vue
<script setup>
import { reactive, ref } from 'vue';

const lists = reactive([
  {
    name: 'IDE',
    list: [
      { name: 'Visual Studio Code' },
      { name: 'WebStorm' },
      { name: 'Sublime Text' },
      { name: 'Atom' },
      { name: 'Notepad++' }
    ]
  },
  {
    name: 'Browser',
    list: [
      { name: 'Chrome' },
      { name: 'Firefox' },
      { name: 'Opera' },
      { name: 'Edge' },
      { name: 'Internet Explorer' },
      { name: 'Safari' }
    ]
  },
  {
    name: 'OS',
    list: [
      { name: 'Linux' },
      { name: 'Windows' },
      { name: 'Mac OS' },
      { name: 'DOS' },
      { name: 'Chrome OS' }
    ]
  },
  {
    name: 'Mobile OS',
    list: [
      { name: 'Android' },
      { name: 'IOS' },
      { name: 'BlackBerry' },
      { name: 'Symbian' }
    ]
  },
  { name: 'Website', list: [] },
  { name: 'Search Engine', list: [] },
  { name: 'Technology Stack', list: [] },
  { name: 'Language', list: [] },
  { name: 'Whatever', list: [] }
]);

const showDropScrollArea = ref(false);

function onDrop(e, targetArray) {
  let index = e.dropIndex;
  const fromIndex = e.dragFromIndex;
  const parentArray = e.dragData.parent;
  const item = e.dragData.item;

  if (index !== -1) {
    if (fromIndex !== -1 && index > fromIndex) {
      index--;
    }
    targetArray.splice(index, 0, fromIndex === -1 ? item : targetArray.splice(fromIndex, 1)[0]);
  } else {
    targetArray.push(item);
  }

  if (fromIndex === -1) {
    removeItem(item, parentArray);
  }
}

function removeItem(item, list) {
  const index = list.findIndex(e => e.name === item.name);
  list.splice(index, 1);
}
</script>
```



### Origin Placeholder

  Use originPlaceholder to display a placeholder at the source position; the example shows a disappearing animation.

```vue
<script setup>
import { reactive, ref } from 'vue';

const data = reactive({
  list1: [
    { name: 'Visual Studio Code' },
    { name: 'WebStorm' },
    { name: 'Sublime Text' },
    { name: 'Atom' },
    { name: 'Notepad++' }
  ],
  list2: [
    { name: 'Chrome' },
    { name: 'Firefox' },
    { name: 'Opera' },
    { name: 'Edge' },
    { name: 'Internet Explorer' },
    { name: 'Safari' }
  ],
  list3: [
    { name: 'Linux' },
    { name: 'Windows' },
    { name: 'Mac OS' },
    { name: 'DOS' },
    { name: 'Chrome OS' }
  ]
});

const showDropScrollArea = ref(false);

function onDrop(e, targetArray) {
  let index = e.dropIndex;
  const fromIndex = e.dragFromIndex;
  const parentArray = e.dragData.parent;
  const item = e.dragData.item;

  if (index !== -1) {
    if (fromIndex !== -1 && index > fromIndex) {
      index--;
    }
    targetArray.splice(index, 0,
      fromIndex === -1 ? item : targetArray.splice(fromIndex, 1)[0]);
  } else {
    targetArray.push(item);
  }

  if (fromIndex === -1) {
    removeItem(item, parentArray);
  }
}

function removeItem(item, list) {
  const index = list.indexOf(item);
  if (index !== -1) {
    list.splice(index, 1);
  }
}
</script>
<template>
<template>
  <div>
    <div>
      <div>
        Drag from here，origin placeholder disappear
        <strong>directly</strong>
        after dropped
      </div>
      <ul
        v-dSortable
        v-dDroppable="{
          dropScope: 'default-css',
          '@dropEvent': e => onDrop(e, data.list1)
        }"
      >
        <li
          v-dDraggable="{
            dragScope: 'default-css',
            dragData: { item: item, parent: data.list1 },
            originPlaceholder: {
              text: 'custom text and style',
              style: { backgroundColor: '#ffe6e6', textAlign: 'center' }
            }
          }"
          v-for="item in data.list1"
        >
          {{ item.name }}
        </li>
      </ul>
    </div>

    <div>
      <div>
        Drag from here，origin placeholder
        <strong>delay to</strong>
        disappear after dropped
      </div>
      <ul
        v-dSortable
        v-dDroppable="{
          dropScope: 'default-css',
          placeholderStyle: {},
          '@dropEvent': e => onDrop(e, data.list2)
        }"
      >
        <li
          v-dDraggable="{
            dragScope: 'default-css',
            dragHandleClass: 'drag-handle',
            dragData: { item: item, parent: data.list2 },
            originPlaceholder: {
              removeDelay: 100
            }
          }"
          v-for="item in data.list2"
        >
          {{ item.name }}
        </li>
      </ul>
    </div>

    <div>
      <div>
        Drag from here，origin placeholder
        <strong>delay to</strong>
        disappear after dropped
        <strong>with animation</strong>
      </div>
      <ul
        v-dSortable
        v-dDroppable="{
          dropScope: 'default-css',
          placeholderStyle: {},
          '@dropEvent': e => onDrop(e, data.list3)
        }"
      >
        <li
          v-dDraggable="{
            dragScope: 'default-css',
            dragHandleClass: 'drag-handle',
            dragData: { item: item, parent: data.list3 },
            originPlaceholder: {
              removeDelay: 300
            }
          }"
          v-for="item in data.list3"
        >
          {{ item.name }}
        </li>
      </ul>
    </div>
  </div>
</template>
```



### Drag Preview

  Allows displaying a custom drag element style while dragging.

```vue
<script setup>
import { reactive, ref } from 'vue';

const data = reactive({
  list1: [{ name: 'Visual Studio Code' }, { name: 'WebStorm' }, { name: 'Sublime' }],
  list2: [{ name: 'Atom' }],
});

function onDrop(e) {
  let index = e.dropIndex;
  const fromIndex = e.dragFromIndex;
  if (-1 !== index) {
    /* Fix the index being one position too large when dragging downward within the same container */
    if (-1 !== fromIndex && index > fromIndex) {
      index--;
    }
    data.list2.splice(index, 0, fromIndex === -1 ? e.dragData : data.list2.splice(fromIndex, 1)[0]);
  } else {
    data.list2.push(e.dragData);
  }
  if (fromIndex === -1) {
    removeItem(e.dragData, data.list1);
  }
}

function removeItem(item, list) {
  const index = list
    .map(function (e) {
      return e.name;
    })
    .indexOf(item.name);
  list.splice(index, 1);
}

const previewRef = ref();
</script>
<template>
  <div>
    <div>
      <h4>Draggable Items</h4>
      <ul>
        <d-drag-preview-template ref="previewRef" v-slot="previewContext">
          <div>
            <span>{{ previewContext.data.index + 1 }}</span>
            <span>{{ previewContext.dragData.name }}</span>
          </div>
        </d-drag-preview-template>
        <li
          v-dDragPreview="{
            dragPreview: previewRef,
            dragPreviewData: { index: i },
          }"
          v-dDraggable="{
            dragScope: 'drag-preview',
            dragData: item,
          }"
          v-for="(item, i) in data.list1"
        >
          {{ item.name }}
        </li>
      </ul>
    </div>

    <div>
      <h4>Drop Area with Sortable</h4>
      <ul
        v-dSortable
        v-dDroppable="{
          dropScope: 'drag-preview',
          '@dropEvent': $event => onDrop($event),
        }"
      >
        <li
          v-dDraggable="{
            enableDragFollow: true,
            dragFollowOptions: { appendToBody: true },
            dragOverClass: 'box-shadow',
            dragScope: 'drag-preview',
            dragHandleClass: 'drag-handle',
            dragData: item,
          }"
          v-for="(item, i) in data.list2"
        >
          <span>{{ i + 1 }}</span>
          <span>{{ item.name }}</span>
        </li>
      </ul>
    </div>
  </div>
</template>
```



### Batch Drag

  Use the batchDrag directive to mark items that can be dragged in batches; select multiple items with the ctrl key and the mouse to drag them.

```vue
<script setup>
import { reactive, ref, inject, nextTick } from 'vue';

const data = reactive([
  {
    name: 'IDE',
    list: [
      { name: 'Visual Studio Code', isSelected: false },
      { name: 'WebStorm', isSelected: false },
      { name: 'Sublime Text', isSelected: false },
      { name: 'Atom', isSelected: false },
      { name: 'Notepad++', isSelected: false },
    ],
  },
  {
    name: 'Browser',
    list: [
      { name: 'Chrome', isSelected: false },
      { name: 'Firefox', isSelected: false },
      { name: 'Opera', isSelected: false },
      { name: 'Edge', isSelected: false },
      { name: 'Internet Explorer', isSelected: false },
      { name: 'Safari', isSelected: false },
    ],
  },
  {
    name: 'OS',
    list: [
      { name: 'Linux', isSelected: false },
      { name: 'Windows', isSelected: false },
      { name: 'Mac OS', isSelected: false },
      { name: 'DOS', isSelected: false },
      { name: 'Chrome OS', isSelected: false },
    ],
  },
  {
    name: 'Mobile OS',
    list: [
      { name: 'Android', isSelected: false },
      { name: 'IOS', isSelected: false },
      { name: 'BlackBerry', isSelected: false },
      { name: 'Symbian', isSelected: false },
    ],
  },
  {
    name: 'Whatever',
    list: [],
  },
]);

const showOriginPlaceholder = ref(false);
const switchWhileCrossEdge = ref(false);

function onDrop(e, targetArray) {
  if (e.dropOnOrigin) {
    return;
  }
  if (e.batchDragData) {
    batchDrop(e, targetArray);
    return;
  }
  let index = e.dropIndex;
  const fromIndex = e.dragFromIndex;
  const parentArray = e.dragData.parent;
  const item = e.dragData.item;
  if (-1 !== index) {
    if (-1 !== fromIndex && index > fromIndex) {
      index--;
    }
    targetArray.splice(index, 0, fromIndex === -1 ? item : targetArray.splice(fromIndex, 1)[0]);
  } else {
    targetArray.push(item);
  }
  if (fromIndex === -1) {
    removeItem(item, parentArray);
  }
}

function batchDrop(e, targetArray) {
  let fromIndexLessThanDropIndexCount = 0;
  e.batchDragData
    .map(dragData => {
      const index = targetArray.indexOf(dragData.item);
      if (index > -1 && index < e.dropIndex) {
        fromIndexLessThanDropIndexCount++;
      }
      return dragData;
    })
    .forEach(dragData => {
      removeItem(dragData.item, dragData.parent);
    });
  targetArray.splice(e.dropIndex - fromIndexLessThanDropIndexCount, 0, ...e.batchDragData.map(batchItem => batchItem.item));
  return;
}

function removeItem(item, list) {
  const index = list.indexOf(item);
  list.splice(index, 1);
}

function batchSelect(item) {
  item.isSelected = !(item.isSelected || false);
}

function batchSelectCheck(event, item) {
  if (event.ctrlKey) {
    batchSelect(item);
  }
}

function cleanBatch() {
  data.forEach(list =>
    list.list.forEach(item => {
      item['isSelected'] = false;
    })
  );
}
</script>
<template>
  <div>
    <div
      v-dDropScrollEnhanced="{
        direction: 'h',
        dropScrollScope: ['multiple-group', 'drag-follow'],
      }"
    >
      <div v-for="list in data">
        <div
          v-dDroppable="{
            dropScope: 'multiple-group',
            switchWhileCrossEdge: switchWhileCrossEdge,
            '@dropEvent': e => onDrop(e, list.list),
          }"
        >
          <div>{{ list.name }}</div>
          <div>
            <ul
              v-dSortable
              v-dDropScrollEnhanced="{
                direction: 'v',
                responseEdgeWidth: '20px',
                dropScrollScope: 'multiple-group',
              }"
            >
              <li
                v-for="item in list.list"
                :key="item"
                v-dDraggable="{
                  dragIdentity: item, // Note: because a dynamically combined dragData is used, batch drag requires dragIdentity to mark a unique identifier; otherwise the dragData will be inconsistent after each refresh, affecting sorting
                  dragScope: 'multiple-group',
                  dragHandleClass: 'drag-handle',
                  originPlaceholder: {
                    show: showOriginPlaceholder,
                    removeDelay: 300,
                  },
                  dragData: { item: item, parent: list.list },
                  enableDragFollow: true,
                }"
                @click="e => batchSelectCheck(e, item)"
                v-dDraggableBatchDrag="{
                  batchDragActive: item.isSelected,
                  '@batchDragActiveEvent': () => {
                    batchSelect(item);
                  },
                }"
              >
                {{ item.name }}
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
    <d-switch v-model="showOriginPlaceholder"></d-switch>
    show origin placeholder
    <d-switch v-model="switchWhileCrossEdge"></d-switch>
    cross edge switch
    <d-button variant="solid" @click="cleanBatch">clean all selected</d-button>
  </div>
</template>
```



### 2D Drag and Combined Drag Preview

  Use the dDragDropSyncBox directive, the dDragSync directive and the dDropSync directive for collaborative dragging to implement 2D dragging; use dDragPreview to configure the drag preview, and use d-drag-preview-clone-dom-ref to clone the dragged node preview.

```vue
<script setup>
import { reactive, ref, inject, nextTick } from 'vue';

const data = reactive({
  lists: {
    listA1: [{ name: 'Visual Studio Code' }, { name: 'WebStorm' }, { name: 'Sublime Text' }, { name: 'Atom' }, { name: 'Notepad++' }],
    listA2: [{ name: 'Chrome' }, { name: 'Firefox' }, { name: 'Opera' }, { name: 'Edge' }, { name: 'Internet Explorer' }, { name: 'Safari' }],
    listA3: [],
    listB1: [{ name: 'Linux' }, { name: 'Windows' }, { name: 'Mac OS' }, { name: 'DOS' }, { name: 'Chrome OS' }],
    listB2: [{ name: 'Android' }, { name: 'IOS' }, { name: 'BlackBerry' }, { name: 'Symbian' }],
    listB3: [],
    listC1: [],
    listC2: [],
    listC3: [],
  },
});
const meta = reactive({
  owners: [
    {
      id: 'not-assign',
      name: 'Not Assign',
      collapse: false,
    },
    {
      id: 'available',
      name: 'Available',
      collapse: false,
    },
    {
      id: 'not-available',
      name: 'Not Available',
      collapse: false,
    },
  ],
  listCol: [
    {
      id: 'group1',
      name: 'Group 1',
    },
    {
      id: 'group2',
      name: 'Group 2',
    },
    {
      id: 'group3',
      name: 'Group 3',
    },
  ],
  ownerListMap: {
    'not-assign': {
      group1: data.lists.listA1,
      group2: data.lists.listA2,
      group3: data.lists.listA3,
    },
    available: {
      group1: data.lists.listB1,
      group2: data.lists.listB2,
      group3: data.lists.listB3,
    },
    'not-available': {
      group1: data.lists.listC1,
      group2: data.lists.listC2,
      group3: data.lists.listC3,
    },
  },
});

function onDrop(e, targetArray) {
  if (e.dropOnOrigin) {
    return;
  }
  if (e.batchDragData) {
    batchDrop(e, targetArray);
    return;
  }
  let index = e.dropIndex;
  const fromIndex = e.dragFromIndex;
  const parentArray = e.dragData.parent;
  const item = e.dragData.item;
  if (-1 !== index) {
    if (-1 !== fromIndex && index > fromIndex) {
      index--;
    }
    targetArray.splice(index, 0, fromIndex === -1 ? item : targetArray.splice(fromIndex, 1)[0]);
  } else {
    targetArray.push(item);
  }
  if (fromIndex === -1) {
    removeItem(item, parentArray);
  }
}

function batchDrop(e, targetArray) {
  let fromIndexLessThanDropIndexCount = 0;
  e.batchDragData
    .map(dragData => {
      const index = targetArray.indexOf(dragData.item);
      if (index > -1 && index < e.dropIndex) {
        fromIndexLessThanDropIndexCount++;
      }
      return dragData;
    })
    .forEach(dragData => {
      removeItem(dragData.item, dragData.parent);
    });
  targetArray.splice(e.dropIndex - fromIndexLessThanDropIndexCount, 0, ...e.batchDragData.map(batchItem => batchItem.item));
  return;
}

function removeItem(item, list) {
  const index = list.indexOf(item);
  list.splice(index, 1);
}

function batchSelect(item) {
  item.isSelected = !(item.isSelected || false);
}

function batchSelectCheck(event, item) {
  if (event.ctrlKey) {
    batchSelect(item);
  }
}

function cleanBatch() {
  data.forEach(list =>
    list.list.forEach(item => {
      item['isSelected'] = false;
    })
  );
}

const colTemplate = ref();
</script>
<template>
  <div>
    <div
      v-dDragDropSyncBox
      v-dDropScrollEnhanced="{
        direction: 'v',
      }"
      v-dDropScrollEnhancedSide="{
        direction: 'v',
      }"
    >
      <div>
        <div>
          <div>
            <div>Status</div>
          </div>
          <div
            v-dDroppable="{
              dropScope: 'col',
              switchWhileCrossEdge: true,
              '@dropEvent': e => {
                onDrop(e, meta.listCol);
              },
            }"
            v-dSortable="{
              dSortable: 'h',
            }"
            v-dDropSortSync="{
              dropSortSync: 'col',
            }"
          >
            <div
              v-dDragPreview="{
                dragPreview: colTemplate,
              }"
              v-dDraggable="{
                dragScope: 'col',
                dragData: { item: col, parent: meta.listCol },
              }"
              v-dDragSync="{
                dragSync: 'col-' + col.id,
              }"
              v-for="col in meta.listCol"
            >
              {{ col.name }}
            </div>
          </div>
        </div>
      </div>
      <div
        v-dSortable
        v-dDroppable="{
          dropScope: 'row',
          switchWhileCrossEdge: true,
          '@dropEvent': e => onDrop(e, meta.owners),
        }"
      >
        <div
          v-dDraggable="{
            dragScope: 'row',
            dragHandle: '.title-col',
            enableDragFollow: true,
            dragData: { item: owner, parent: meta.owners },
          }"
          v-for="owner in meta.owners"
        >
          <div>
            <div>{{ owner.name }}</div>
          </div>
          <div
            v-dDropSortSync="{
              dropSortSync: 'col',
            }"
          >
            <div
              v-dDragSync="{
                dragSync: 'col-' + col.id,
              }"
              v-for="col in meta.listCol"
            >
              <div
                v-dDroppable="{
                  dropScope: 'card-container',
                  switchWhileCrossEdge: true,
                  '@dropEvent': e => onDrop(e, meta.ownerListMap[owner.id][col.id]),
                }"
              >
                <ul v-dSortable>
                  <li
                    v-for="item of meta.ownerListMap[owner.id][col.id]"
                    v-dDraggable="{
                      dragIdentity: item, // Required for batch drag
                      dragScope: 'card-container',
                      dragData: { item: item, parent: meta.ownerListMap[owner.id][col.id] },
                      enableDragFollow: true,
                    }"
                    @click="e => batchSelectCheck(e, item)"
                    v-dDraggableBatchDrag="{
                      batchDragActive: item.isSelected,
                      '@batchDragActiveEvent': () => {
                        batchSelect(item);
                      },
                    }"
                  >
                    {{ item.name }}
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    <d-drag-preview-template ref="colTemplate" v-slot="{ draggedEl, dragSyncDOMElements }">
      <div>
        <div>
          <d-drag-preview-clone-dom-ref :domRef="draggedEl"></d-drag-preview-clone-dom-ref>
        </div>
        <div v-for="dom in dragSyncDOMElements">
          <d-drag-preview-clone-dom-ref :domRef="dom"></d-drag-preview-clone-dom-ref>
        </div>
      </div>
    </d-drag-preview-template>
  </div>
</template>
```

#### dDraggable Directive

##### dDraggable Parameters

|Parameter|Type|Default|Description|
|:---:|:---|:---|:---|
|dragData|`any`|--|Optional, data passed to the `DropEvent` event.|
|dragScope|`string \|Array<string>`|'default'|Optional, restricts the drop position; must match the corresponding `dropScope`|
|dragOverClass|`string`|--|Optional, css applied to the dragged element while dragging|[Drag Follow with Real Element](#drag-follow-with-real-element)|
|dragHandle|`string`|--|Optional, css selector for the draggable content; only elements matching the css selector can respond to drag events. Note it is a css selector, example: `'.title, .title > *'`,`'#header'`, `'.title *:not(input)'`||
|dragHandleClass|`string`|'drag-handle'|Optional, css class name added to the element matched by the css selector applied to the draggable content; the first element matching the css selector gets this css class|
|disabled|`boolean`|false|Optional, controls whether the current element can be dragged; false means yes, true means no|
|enableDragFollow|`boolean`|false|Optional, whether to enable real element follow (additional effects such as shadows can be added)|[Drag Follow with Real Element](#drag-follow-with-real-element)|
|dragFollowOptions|`{appendToBody?: boolean}`|--|Optional, configuration controlling the real element drag|[Drag Follow with Real Element](#drag-follow-with-real-element)|
|dragFollowOptions.appendToBody|`boolean`|false|Optional, controls where the clone of the real drag element is inserted. By default (false) it is inserted at the end of all children of the source element's parent; when set to true it is attached to the body. See Note 1|[Drag Follow with Real Element](#drag-follow-with-real-element)|
|originPlaceholder|`{show?: boolean; tag?: string; style?: {cssProperties: string]: string}; text?: string; removeDelay?: number;}`|--|Optional, sets the origin placeholder, used to occupy the original position of the dragged element|[Origin Placeholder](#origin-placeholder)|
|originPlaceholder.show|`boolean`|true|Optional, whether to show; by default it is shown when originPlaceholder has Input; can be turned off in special cases|
|originPlaceholder.tag|`string`|'div'|Optional, the tag name to use; originPlaceholder uses 'div' by default and can be replaced in special cases|
|originPlaceholder.style|`Object`|--|Optional, pass a style object whose keys are style properties and values are style values|[Origin Placeholder](#origin-placeholder)|
|originPlaceholder.text|`string`|--|Optional, text inside the placeholder|[Origin Placeholder](#origin-placeholder)|
|originPlaceholder.removeDelay|`number`|--|Optional, used when you want the origin placeholder to be removed with a delay after dragging, convenient for animations; in ms (milliseconds)|[Origin Placeholder](#origin-placeholder)|

Note 1: Usage scenario of dragFollowOptions' appendToBody: when the parent object at the source position will be destroyed after the drag leaves, the clone needs to be attached to the body to prevent it from being destroyed. By default, styles are copied to ensure that the style of the cloned real element in the body is correct, but some styles and attributes that deeply depend on DOM node positions may fail and need manual adjustment.

##### dDraggable Events

|Event|Type|Description|
|:---|:---|:---|
|dragStartEvent|`EventEmitter<DragEvent>`|DragStart event when dragging starts|
|dragEndEvent|`EventEmitter<DragEvent>`|DragEnd event when dragging ends|
|dropEndEvent|`EventEmitter<DragEvent>`|Drop event when dropping ends|

For details on Drag DOM Events: [DragEvent](https://developer.mozilla.org/en-US/docs/Web/API/DragEvent)

#### dDraggableBatchDrag Additional Directive

Usage: dDraggableBatchDrag

##### dDraggableBatchDrag Attributes

|Name|Type|Default|Description|
|:---|:---|:---|:---|
|batchDragGroup \|batchDrag|`string`|'default'|Optional, group name for batch dragging; different group names|
|batchDragActive|`boolean`|false|Optional, whether to add the element to the batch drag group. See Note 1.|[Batch Drag](#batch-drag)|
|batchDragLastOneAutoActiveEventKeys|`Array<key in DragEvent>`|['ctrlKey']|Optional, drag event condition used to determine whether dragging can activate batch selection. See Note 2.|
|batchDragStyle|`Array<badge\|stack>`|['badge', 'stack']|Optional, effects of batch dragging; badge means a count number in the upper right corner, stack means a stacking effect; effective if the string is present in the array|[Batch Drag](#batch-drag)|

Note 1: When `batchDragActive` is `true`, the element is added to the group; the order is the order in which they become true, and earlier ones come first in the array. The first element determines the batch group name; if a later element's group name differs from the first element's, the latter cannot join.
Note 2: The default value of `batchDragLastOneAutoActiveEventKeys` is ['ctrlKey'], meaning the last element can be dragged while holding the ctrl key, and that element automatically joins the batch drag group; the condition is that the ctrlKey in the dragStart event is true. Currently only true/false checks are supported. This parameter is an array; if any one of the property values is true, it takes effect, and it can be used to declare keys for different operating systems.

##### dDraggableBatchDrag Events

|Name|Type|Description|
|:---|:---|:---|
|batchDragActiveEvent|`EventEmitter<{el: Element, data: any}>`|The element was added to the batch drag group by dragging; notifies the outside to select the element|[Batch Drag](#batch-drag)|

#### dDroppable Directive

##### dDroppable Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|dropScope|`string \|Array<string>`|'default'|Optional, restricts the drop area, corresponding to dragScope|
|dragOverClass|`string`|--|Optional, css applied to the drop element during dragover|
|placeholderStyle|`Object`|{backgroundColor: '#6A98E3', opacity: '.4'}|Optional, used for placeholder display when sort is allowed|[Origin Placeholder](#origin-placeholder)|
|placeholderText|`string`|''|Optional, text inside the placeholder display when sort is allowed|
|allowDropOnItem|`boolean`|false|Optional, when sort is allowed, allows dropping onto elements so that dragged items can become child nodes of an element in a tree structure|[Multi-level Tree Drag](#multi-level-tree-drag)|
|dragOverItemClass|`string`|--|Optional, effective only when `allowDropOnItem` is `true`; adds a style to the hit element after dropping onto it is allowed|[Multi-level Tree Drag](#multi-level-tree-drag)|
|nestingTargetRect|`{height?: number, width?: number}`|--|Optional, used to correct the parent item height being enlarged by embedded lists; here height and width are the parent item's own height (for vertical dragging) and width (for horizontal dragging)|[Multi-level Tree Drag](#multi-level-tree-drag)|
|defaultDropPosition|`'closest' \|'before' \|'after'`|'closest'|Optional, sets the drop position when dragged to a droppable area that is not the list area; `'closest'` drops at the nearest place, `'before'` adds to the head of the list, `'after'` adds to the tail of the list|[External Drop Position](#external-drop-position-closest-before-after)|
|dropSortCountSelector|`string`|--|Optional, used for sorting when the container has sortable; selector name of the content to count, which can be used to filter out elements that should not be counted|
|dropSortVirtualScrollOption|`{totalLength?: number; startIndex?: number;}`|--|Optional, needed to return the correct dropIndex in a virtual scrolling list; totalLength is the real total length of the list, and startIndex is the in-list index of the first dom displayed in the current sorting area|
|switchWhileCrossEdge|`boolean`|false|Optional, whether to enable the algorithm that immediately swaps positions when crossing the edge; cannot be used together with allowDropOnItem, and this rule is invalid when allowDropOnItem is true|
|placeholderTag|`string`|'div'|Optional, element tag for the placeholder display|

##### dDroppable Events

|Event|Type|Description|
|:---|:---|:---|
|dragEnterEvent|`EventEmitter<DragEvent>`|dragenter event when a drag element enters|
|dragOverEvent|`EventEmitter<DragEvent>`|dragover event when a drag element is over the drop area|
|dragLeaveEvent|`EventEmitter<DragEvent>`|dragleave event when a drag element leaves|
|dropEvent|`EventEmitter<`[`DropEvent`](#dropevent)`>`|Event received when an element is dropped; nativeEvent represents the native drop event, and see the definition comments for the rest|

##### DropEvent

```typescript
type DropEvent = {
  nativeEvent: any; // Native drop event
  dragData: any; // dragData of the drag element
  dropSubject: Subject<any>; // Subject of the drop event
  dropIndex?: number; // Index of the drop position in the list
  dragFromIndex?: number; // Index of the drag element in the original list; note that it is invalid when virtual scrolling data is used
  dropOnItem?: boolean; // Whether it was dropped onto an element; used with allowDropOnItem
};
```

#### dSortable Directive

Specifies the DOM parent container that participates in sorting (because drop only restricts the draggable area, and the actual rendering is controlled by the user).

##### dSortable Parameters

|Name|Type|Default|Description|
|:---|:---|:---|:---|
|dSortDirection|`'v' \|'h'`|'v'|'v' vertical sorting, 'h' horizontal sorting|
|dSortableZMode|`boolean`|false|Whether z-mode wrap-around sorting is used; see Note 1|

Note 1: z-order sorting is ultimately based on the main direction; if sorting from left to right and a line break occurs at the end of a row, vertical sorting + z mode should be used, because the final data goes from top to bottom, and only local data goes from left to right.

##### dDropScrollEnhanced Parameters

|Name|Type|Default|Description|
|:---|:---|:---|:---|
|direction|[`DropScrollDirection`](#dropscrolldirection) i.e. `'v'\|'h'`|'v'|Scroll direction; vertical scrolling `'v'`, horizontal scrolling `'h'`|[Drag Scroll Container Enhancement](#drag-scroll-container-enhancement)|
|responseEdgeWidth|`string \|((total: number) => string)`|'100px'|Edge width that responds to automatic scrolling; in the case of a function, the argument passed is the relative width of the list container in the same direction|[Drag Scroll Container Enhancement](#drag-scroll-container-enhancement)|
|speedFn|[`DropScrollSpeedFunction`](#dropscrolldirection)|Built-in function|Speed function; see the remark|
|minSpeed|`DropScrollSpeed` i.e. `number`|50|Minimum response speed; when the function computes below this speed, the minimum speed is used|
|maxSpeed|`DropScrollSpeed` i.e. `number`|1000|Maximum response speed; when the function computes above this speed, the maximum speed is used|
|viewOffset|{forward?: [`DropScrollAreaOffset`](#dropScrollAreaOffset); backward?: `DropScrollAreaOffset`;}|--|Sets the offset of the drag area, used to correct certain positions|
|dropScrollScope|`string\|Array<string>`|--|Scopes allowed to trigger scrolling; if not configured, all scopes are accepted by default; when configured, scrolling is triggered only when the draggable's `dragScope` matches `dropScrollScope`|[Drag Scroll Container Enhancement](#drag-scroll-container-enhancement)|
|backSpaceDroppable|`boolean`|true|Whether to allow dropping onto the specific droppable element below the scrolling panel at the same time while scrolling the panel; defaults to true, and if set to false dropping while scrolling is not possible|

Remark: The default speedFn function is `(x: number) => Math.ceil((1 - x) * 18) * 100`, where the input number `x` is the percentage of the full response width represented by the distance from the mouse position to the edge.
The final speed will be speedFn(x), but will not be less than the minimum speed `minSpeed` or greater than the maximum speed `maxSpeed`.

Related type definitions:

###### DropScrollDirection

```typescript
export type DropScrollDirection = 'h' | 'v';
```

###### DropScrollSpeed

```typescript
export type DropScrollEdgeDistancePercent = number; // unit: 1
export type DropScrollSpeed = number; // Unit: px/s
export type DropScrollSpeedFunction = (x: DropScrollEdgeDistancePercent) => DropScrollSpeed;
```

###### DropScrollAreaOffset

```typescript
export type DropScrollAreaOffset = {
  left?: number;
  right?: number;
  top?: number;
  bottom?: number;
  widthOffset?: number;
  heightOffset?: number;
};

export enum DropScrollOrientation {
  forward, // Forward, right/bottom
  backward, // Backward, left/up
}
export type DropScrollTriggerEdge = 'left' | 'right' | 'top' | 'bottom';
```

`DropScrollAreaOffset` is only effective for the primary and secondary positioning edges; forward means scrolling to the right or downward, and backward means scrolling to the left or upward.

|direction|`v` vertical scrolling|`h` horizontal scrolling|
|:---|:---|:---|
|forward downward or rightward|`left` ,`bottom`|`top` ,`right`|
|backward leftward or upward|`left`,`top`|`top`,`left`|

##### dDropScrollEnhancedSide Attached Directive

If scrollbars are needed in both directions at the same time, use dDropScrollEnhancedSide together with dDropScrollEnhanced; the parameter list is the same as the dDropScrollEnhanced directive, the only difference being direction: if it is `'v'`, the actual direction of the side attached directive is `'h'`.

|Name|Type|Default|Description|
|:---|:---|:---|:---|
|direction|`DropScrollSpeed` i.e. `'v'\|'h'`|'v'|Scroll direction; vertical scrolling `'v'`, horizontal scrolling `'h'`|
|responseEdgeWidth|`string \|((total: number) => string)`|'100px'|Edge width that responds to automatic scrolling; in the case of a function, the argument passed is the relative width of the list container in the same direction|
|speedFn|`DropScrollSpeedFunction`|Built-in function|Speed function; see the remark|
|minSpeed|`DropScrollSpeed` i.e. `number`|50|Minimum response speed; when the function computes below this speed, the minimum speed is used|
|maxSpeed|`DropScrollSpeed` i.e. `number`|1000|Maximum response speed; when the function computes above this speed, the maximum speed is used|
|viewOffset|{forward?: `DropScrollAreaOffset`; backward?: `DropScrollAreaOffset`;}|--|Sets the offset of the drag area, used to correct certain positions|
|dropScrollScope|`string\|Array<string>`|--|Scopes allowed to trigger scrolling; if not configured, all scopes are accepted by default; when configured, scrolling is triggered only when the draggable's `dragScope` matches `dropScrollScope`|
|backSpaceDroppable|`boolean`|true|Whether to allow dropping onto the specific droppable element below the scrolling panel at the same time while scrolling the panel; defaults to true, and if set to false dropping while scrolling is not possible|

#### Using the `dDraggable` & `dDroppable` Directives

```html
<ul>
  <li v-dDraggable>Coffee</li>
  <li v-dDraggable>Tea</li>
  <li v-dDraggable>Milk</li>
</ul>
```

```html
<div v-dDroppable>
  <p>Drop items here</p>
</div>
```

#### CSS

Both the `dDraggable` & `dDroppable` directives accept `[dragOverClass]` as input.
 It provides the hover style during drag and drop; note that it is a `string`.

```html
<div
  v-dDroppable="{
  dragOverClass: 'drag-target-border'
}"
>
  <p>Drop items here</p>
</div>
```

#### Restricting the Drop Area

Use [dragScope] and [dropScope] to restrict the drag area; they can be strings or arrays, and items can only be dropped when the drag and drop areas match.

```html
<ul>
  <li v-dDraggable="{dragScope:'drink'}">Coffee</li>
  <li v-dDraggable="{dragScope:'drink'}">Tea</li>
  <li v-dDraggable="{dragScope:'meal'}">Biryani</li>
  <li v-dDraggable="{dragScope:'meal'}">Kebab</li>
  ...
</ul>
```

```html
<div
  v-dDroppable="{
  dropScope: 'drink',
  dragOverClass: 'drag-target-border',
}"
>
  <p>Only Drinks can be placed in this container</p>
</div>

<div
  v-dDroppable="{
  dropScope: ['drink', 'meal'],
  dragOverClass: 'drag-target-border'
}"
>
  <p>Meals and Drinks can be placed in this container</p>
</div>
```

#### Passing Data

`dDraggable` can pass data to `dDroppable` via `dragData`.
`dDroppable` receives data via the `@dropEvent` event.

```html
<ul>
  <li v-dDraggable="{ dragData: item }" v-for="item in items">{{item.name}}</li>
</ul>

<div v-dDroppable="{'@dropEvent': (e) => onItemDrop(e)}">
  <div>Drop Items here</div>
  <div>
    <li v-for="item in droppedItems">{{item.name}}</li>
  </div>
</div>
```

```js
setup() {
  const items = [
    { name: 'Apple', type: 'fruit' },
    { name: 'Carrot', type: 'vegetable' },
    { name: 'Orange', type: 'fruit' },
  ];
  const droppedItems = [];

  onItemDrop(e) {
    // Get the dropped data here
    droppedItems.push(e.dragData);
  }
}
```

###### Drag Handle

The Drag handle can specify the element that actually responds to draggable events, instead of the draggable element itself.
This parameter must be a string, and is in fact a css selector.

```html
<li
  v-dDraggable="{
  dragHandle: '.drag-handle'
}"
>
  Only .drag-handle can respond to drag events to pick up the li
  <div><i aria-hidden="true"></i></div>
</li>
```

###### Asynchronous DropEnd, Notifying the Drag Element

`dDraggable` has a `dropEndEvent` event; this is not a browser default event but a custom event, and it is not triggered automatically by the component. To trigger it, the parameter of the `dDroppable` `dropEvent` event includes a dropSubject; when the dropEndEvent on the drag element needs to be triggered, call dropSubject.next(params), usually after the API returns, for example:

```html
<ul>
  <li
    v-dDraggable="{
    dragData: item,
    '@dropEndEvent': e => dropEnd(e, i)
  }"
    v-for="(item, i) in items;"
  >
    {{item.name}}
  </li>
</ul>

<div v-dDroppable="{'@dropEvent': e => onItemDrop(e)}">
  <div>Drop Items here</div>
  <div>
    <li v-for="item in droppedItems">{{item.name}}</li>
  </div>
</div>
```

```js
setup() {
  onItemDrop(e) {
    ajax.onSuccess(() => {
      e.dropSubject.next(params); // Only now is dropEnd of dragComponent triggered, and params corresponds to $event of onDropEnd;
    });
  }
  onDropEnd(event, i) {}
}
```

#### Collaborative Drag, for 2D Drag and Cross-dimension Drag Scenarios

##### Collaborative Drag dDragSync

Used for the dDraggle object and the objects that are dragged away at the same time.

###### dDragSync Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|dDragSync|`string`|''|Required, group name of drag synchronization; invalid when empty or an empty string, and nothing is synchronized with it|[2D Drag and Combined Drag Preview](#2d-drag-and-combined-drag-preview)|

##### Collaborative Drop dDropSortSync

Used for the dDroppable object and sortable areas with the same sortable structure as inside the droppable. Note: for the dDroppable object, dDropSortSync is registered on the same object as dDroppable; the others without dDroppable are placed in the sorting area.

###### dDropSortSync Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|dDropSortSync|`string`|''|Required, group name of drop synchronization; invalid when empty or an empty string, and nothing is synchronized with it|[2D Drag and Combined Drag Preview](#2d-drag-and-combined-drag-preview)|
|dDropSyncDirection|`'v'\|'h'`|'v'|Optional, orthogonal to the direction of dSortable|

##### Collaborative Listener Box dDragDropSyncBox

Used to compute the common parent ancestor of dDragSync and dDropSortSync.
It takes no parameters; just place it in the common area.

#### Drag Preview, for Scenarios That Need to Replace the Drag Preview

##### Drag Preview dDragPreview

Must be used together with dDraggable; it is the template of the dragged object when picking it up.

###### dDragPreview Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|dDragPreview|`TemplateRef<any>`|--|Required, template reference of the preview|[2D Drag and Combined Drag Preview](#2d-drag-and-combined-drag-preview)|
|dragPreviewData|`any`|--|Optional, custom data obtained from template variables|
|dragPreviewOptions|`{ skipBatchPreview : boolean}`|--|Optional, preview options|
|dragPreviewOptions.skipBatchPreview|`boolean`|false|Optional, preview option: whether to skip the style processing of batch preview. Can be skipped if you want to handle the batch drag preview template yourself|

###### Variables Available in the dDragPreview Template

|Variable|Type|Description|
|:---:|:---:|:---:|
|data|`any`|dragPreviewData passed in from the drag preview|
|draggedEl|`HTMLElement`|The dragged DOM element|
|dragData|`any`|dragData carried by the dragged element|
|batchDragData|`Array<any>`|Array of dragData of the objects dragged in a batch, including the dragData of the dragged element, with that dragData in the first position|
|dragSyncDOMElements|`Array<HTMLElement>`|The DOM elements dragged collaboratively, excluding the DOM element pointed to by draggedEl|

##### Drag Preview Helper Cloning Node Component `<d-drag-preview-clone-dom-ref>`

Can restore a cloned DOM object from a node reference as the preview.

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|domRef|`HTMLElement`|--|Required, otherwise meaningless; the DOM reference of the cloned node|[2D Drag and Combined Drag Preview](#2d-drag-and-combined-drag-preview)|
|copyStyle|`boolean`|true|Optional, whether to clone the node's styles one by one when cloning the node|[2D Drag and Combined Drag Preview](#2d-drag-and-combined-drag-preview)|
