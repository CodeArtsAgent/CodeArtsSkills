# Status Status

A component that communicates interaction results.

## Basic Usage

```vue
<template>
  <div>
    <d-status type="success">Success</d-status>
    <d-status type="error">Error</d-status>
    <d-status type="warning">Warning</d-status>
    <d-status type="initial">Initial</d-status>
    <d-status type="waiting">Waiting</d-status>
    <d-status type="running">Running</d-status>
    <d-status type="invalid">Invalid</d-status>
    <d-status type="skipped">Skipped</d-status>
    <d-status type="canceled">Canceled</d-status>
  </div>
</template>
```

###### Status Parameters

|Parameter Name|Type|Default|Description|
|:---|:---|:---|:---|
|type|`String`|--|Required, the values are success, error, warning, initial, waiting, running, invalid, skipped, canceled|
