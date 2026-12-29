# Installing and Configuring the vue-devui Component Library

Install Vue DevUI using npm

```bash
npm i @devui/vue-devui
npm i @devui/theme // theme variable file package
```

## Importing Vue DevUI

Write the following content in the main.ts file:

```ts
import { createApp } from 'vue';
import App from './App.vue';

import DevUI from '@devui/vue-devui';

createApp(App).use(DevUI).mount('#app');
```
