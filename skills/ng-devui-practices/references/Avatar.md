# How to Use

Import it in the module:

```ts
import { AvatarModule } from "@avenueui/ng-devui/avatar";
```

```html
<div>
  <d-avatar [name]="'Avatar'" [width]="28" [height]="28"></d-avatar>
  <d-avatar
    [customText]="'DevUI'"
    [width]="80"
    [height]="80"
    [isRound]="false"
  ></d-avatar>
  <d-avatar
    [imgSrc]="imgSrc"
    [width]="100"
    [height]="100"
    [isRound]="false"
  ></d-avatar>
</div>
```

## d-avatar

### d-avatar Parameters

|Parameter|Type|Default|Description|
|---|---|---|---|---|---|
|name|`string`|--|Required. The string passed in is used to create the avatar|[Basic Rules for Avatar Display](demo#basic-rules)|
|gender|`string \|male \|female`|--|Optional. Distinguishes the avatar color by gender. Pass in a string, which can be any case variant of `female \|male`|[Basic Rules for Avatar Display](demo#basic-rules)|
|width|`number`|40|Optional. Sets the width of the avatar, in `px`|[Basic Avatar Configuration](demo#basic-configuration)|
|height|`number`|40|Optional. Sets the height of the avatar, in `px`|[Basic Avatar Configuration](demo#basic-configuration)|
|isRound|`boolean`|true|Optional. Whether to display the avatar as a circle|[Basic Avatar Configuration](demo#basic-configuration)|
|imgSrc|`string`|--|Optional. Pass in a custom image as the avatar|[Basic Avatar Configuration](demo#basic-configuration)|
|customText|`string`|--|Optional. Pass in custom display text|[Basic Avatar Configuration](demo#basic-configuration)|

### Basic Rules for Avatar Display

- `Starts with Chinese`: takes the last two characters of the passed-in string
- `Starts with English`: takes the first two characters of the passed-in string
- `Multiple English names in a row`: takes the initials of the first two English names of the passed-in string
- `Starts with neither Chinese nor English`: takes the first two characters of the passed-in string

### Special Avatar Display Rules

- If `name`, `customText`, and `imgSrc` are not passed in, the user using the avatar is regarded as non-existent
- If `name`, `customText`, or `imgSrc` is passed in with an empty value, the user using the avatar is regarded as having no nickname and the default avatar is used

### Display Priority Order

imgSrc > customText > name
