# Avatar

A component that displays a user avatar.

## Basic Rules for Displaying Avatars

When the 'name' property is passed to the avatar component, the displayed avatar text is determined according to certain rules. For details, see the API.

```vue
<template>
  <div>
    <d-avatar gender="Female" name="ComponentAvatar"></d-avatar>
    <d-avatar name="MyAvatar"></d-avatar>
  </div>
</template>
```

### Avatar Parameters

|Parameter|Type|Default|Description|
|:---|:---|:---|:---|
|name|`string`|--|Required. The string passed in is used to generate the avatar.|
|gender|`string \|male \|female`|--|Optional. Distinguishes the avatar color by gender. Pass a string, which can be `female \|male` in any case.|
|width|`number`|--|Optional. Sets the width of the avatar, in `px`.|
|height|`number`|--|Optional. Sets the height of the avatar, in `px`.|
|size|`number`|36|Optional. Sets the height of the avatar, in `px`. It has lower priority than width and height.|
|is-round|`boolean`|true|Optional. Whether to display a circular avatar.|
|img-src|`string`|--|Optional. Pass in a custom image as the avatar.|
|custom-text|`string`|--|Optional. Pass in custom display text.|

### Other Notes

#### Basic Avatar Display Rules

- Starts with Chinese: take the last two characters of the passed string.

- Starts with English: take the first two characters of the passed string.

- Multiple English names in a row: take the initials of the first two English names of the passed string.

- Starts with neither Chinese nor English: take the first two characters of the passed string.

#### Special Avatar Display Rules

- If `name`, `customText`, and `imgSrc` are not passed, it is considered that the user using this avatar does not exist.

- If the values of `name`, `customText`, and `imgSrc` are passed but empty, it is considered that the user using this avatar has no nickname, and the default avatar is used.

#### Display Priority Order

imgSrc > customText > name
