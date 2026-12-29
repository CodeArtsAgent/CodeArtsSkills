<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

## OpenApi Conformance Report Generation

This skill is used to perform consistency checks and generate reports on OpenAPI YAML files, with best practices.

---

## Example 1: Normally resolved

### OpenAPI YAML file content that can be parsed normally

```yaml
openapi: 3.0.3
info:
  title: User Management System API Documentation
  description: User Management System API Documentation
  contact:
    name: User Management System
    url: http://www.example.com/support
    email: support@example.com
  license:
    name: Apache 2.0
    url: http://www.apache.org/licenses/LICENSE-2.0
  version: '1.0'
servers:
  - url: http://www.example.com
    description: example Url
tags:
  - name: UserService
    description: User Management
paths:
  /v1/users:
    post:
      tags:
        - UserService
      operationId: CreateUser
      summary: Create User
      description: Create User
      x-is-registered: 'N'
      x-support-sdk: 'N'
      requestBody:
        required: true
        description: The User object to be created
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/UserInfo'
      responses:
        '200':
          description: User information
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/UserInfo'
        '400':
          description: Error response
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorRsp'
    get:
      tags:
        - UserService
      operationId: ListUsers
      summary: Query user list
      description: Query user list
      x-is-registered: 'N'
      x-support-sdk: 'N'
      parameters:
        - name: page
          in: query
          description: Current page number
          required: false
          schema:
            type: integer
            default: 1
        - name: page_size
          in: query
          description: Number of items per page
          required: false
          schema:
            type: integer
            default: 10
      responses:
        '200':
          description: User list
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/UserListRsp'
        '400':
          description: Error response
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorRsp'
  /v1/users/{user_id}:
    put:
      tags:
        - UserService
      operationId: UpdateUser
      summary: Update user
      description: Update user by ID
      x-is-registered: 'N'
      x-support-sdk: 'N'
      parameters:
        - name: user_id
          in: path
          description: User ID
          required: true
          schema:
            type: string
            minLength: 32
            maxLength: 36
      requestBody:
        required: true
        description: The user object to be updated
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/UserInfo'
      responses:
        '200':
          description: User information
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/UserInfo'
        '400':
          description: Error response
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorRsp'
    get:
      tags:
        - UserService
      operationId: GetUser
      summary: Query user
      description: Query user information by ID
      x-is-registered: 'N'
      x-support-sdk: 'N'
      parameters:
        - name: user_id
          in: path
          description: User ID
          required: true
          schema:
            type: string
            minLength: 32
            maxLength: 36
      responses:
        '200':
          description: User information
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/UserInfo'
        '400':
          description: Error response
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorRsp'
    delete:
      tags:
        - UserService
      operationId: DeleteUser
      summary: Delete user
      description: Delete user by ID
      x-is-registered: 'N'
      x-support-sdk: 'N'
      parameters:
        - name: user_id
          in: path
          description: User ID
          required: true
          schema:
            type: string
            minLength: 32
            maxLength: 36
      responses:
        '200':
          description: Deletion succeeded
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/DeleteRsp'
        '400':
          description: Error response
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorRsp'
components:
  schemas:
    UserInfo:
      description: User information
      required:
        - username
        - email
      properties:
        id:
          type: string
          description: Unique identifier ID
          minLength: 32
          maxLength: 36
          readOnly: true
          example: 00000000000000000000000000000000
        username:
          type: string
          description: Username
          minLength: 2
          maxLength: 64
          example: admin
        email:
          type: string
          description: Email
          format: email
          maxLength: 128
          example: admin@example.com
        phone:
          type: string
          description: Mobile number
          maxLength: 20
          example: 00000000000
        status:
          type: string
          description: User status
          enum:
            - active
            - inactive
            - suspended
          default: active
          example: active
        role:
          type: string
          description: User role
          enum:
            - admin
            - user
            - guest
          default: user
          example: user
        created_at:
          type: string
          description: Creation time
          format: date-time
          readOnly: true
          example: '2024-01-01T00:00:00Z'
        updated_at:
          type: string
          description: Update time
          format: date-time
          readOnly: true
          example: '2024-01-01T00:00:00Z'
    UserListRsp:
      description: User list response
      properties:
        total:
          type: integer
          description: Total count
          example: 100
        page:
          type: integer
          description: Current page number
          example: 1
        page_size:
          type: integer
          description: Number of items per page
          example: 10
        users:
          type: array
          description: User list
          items:
            $ref: '#/components/schemas/UserInfo'
    DeleteRsp:
      description: Delete response
      required:
        - success
      properties:
        success:
          type: boolean
          description: Whether the deletion succeeded
          example: true
        message:
          type: string
          description: Deletion result information
          example: User deleted successfully
    ErrorRsp:
      description: Error object returned on failure
      required:
        - error_code
        - error_msg
      properties:
        error_code:
          description: Error code
          type: string
          minLength: 8
          maxLength: 36
        error_msg:
          description: Error description
          type: string
          minLength: 2
          maxLength: 512

```

### Check reports corresponding to OpenAPI files that can be parsed normally
```markdown
# User Management System API Consistency Check Report

## Check Description

- **Check Target**: UserManagement.yaml API documentation
- **Check Standard**: OpenAPI 3.0.3 specification

---

## 1. POST /v1/users (Create User)

### 1.1 Request Path

| Attribute | Value |
|------|-----|
| Path | /v1/users |
| Check Result | ✅ Consistent |

### 1.2 Request Method

| Attribute | Value |
|------|-----|
| Request Method | POST |
| Check Result | ✅ Consistent |

### 1.3 Request Header Information

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| Content-Type | Request content type | string | Yes | ✅ Consistent | Fixed value: application/json |
| Accept | Response content type | string | No | ✅ Consistent | Fixed value: application/json |

### 1.4 Request Parameters

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| id | Unique identifier ID | string | No | ✅ Consistent | readOnly=true, does not need to be passed on creation |
| username | Username | string | Yes | ✅ Consistent | Minimum length 2, maximum length 64 |
| email | Email | string | Yes | ✅ Consistent | format is email |
| phone | Mobile number | string | No | ✅ Consistent | Maximum length 20 |
| status | User status | string | No | ✅ Consistent | Enum values: active/inactive/suspended |
| role | User role | string | No | ✅ Consistent | Enum values: admin/user/guest |
| created_at | Creation time | string | No | ✅ Consistent | readOnly=true |
| updated_at | Update time | string | No | ✅ Consistent | readOnly=true |

### 1.5 Response Information

#### Success Response (200)

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| id | Unique identifier ID | string | Yes | ✅ Consistent | 32-36 character string |
| username | Username | string | Yes | ✅ Consistent | |
| email | Email | string | Yes | ✅ Consistent | |
| phone | Mobile number | string | No | ✅ Consistent | |
| status | User status | string | Yes | ✅ Consistent | |
| role | User role | string | Yes | ✅ Consistent | |
| created_at | Creation time | string | Yes | ✅ Consistent | |
| updated_at | Update time | string | Yes | ✅ Consistent | |

#### Error Response (400)

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| error_code | Error code | string | Yes | ✅ Consistent | 8-36 character string |
| error_msg | Error description | string | Yes | ✅ Consistent | 2-512 character string |

### 1.6 Response Header Information

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| Content-Type | Response content type | string | Yes | ✅ Consistent | application/json |

---

## 2. GET /v1/users (Query User List)

### 2.1 Request Path

| Attribute | Value |
|------|-----|
| Path | /v1/users |
| Check Result | ✅ Consistent |

### 2.2 Request Method

| Attribute | Value |
|------|-----|
| Request Method | GET |
| Check Result | ✅ Consistent |

### 2.3 Request Header Information

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| Accept | Response content type | string | No | ✅ Consistent | Fixed value: application/json |

### 2.4 Request Parameters

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| page | Page number | integer | No | ✅ Consistent | Default value: 1 |
| page_size | Number of items per page | integer | No | ✅ Consistent | Default value: 10 |

### 2.5 Response Information

#### Success Response (200)

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| total | Total count | integer | Yes | ✅ Consistent | |
| page | Current page number | integer | Yes | ✅ Consistent | |
| page_size | Number of items per page | integer | Yes | ✅ Consistent | |
| users | User list | array | Yes | ✅ Consistent | |

#### Error Response (400)

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| error_code | Error code | string | Yes | ✅ Consistent | |
| error_msg | Error description | string | Yes | ✅ Consistent | |

### 2.6 Response Header Information

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| Content-Type | Response content type | string | Yes | ✅ Consistent | application/json |

---

## 3. GET /v1/users/{user_id} (Query User)

### 3.1 Request Path

| Attribute | Value |
|------|-----|
| Path | /v1/users/{user_id} |
| Check Result | ✅ Consistent |

### 3.2 Request Method

| Attribute | Value |
|------|-----|
| Request Method | GET |
| Check Result | ✅ Consistent |

### 3.3 Request Header Information

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| Accept | Response content type | string | No | ✅ Consistent | application/json |

### 3.4 Request Parameters

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| user_id | User ID | string | Yes | ✅ Consistent | Path parameter, 32-36 character string |

### 3.5 Response Information

#### Success Response (200)

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| id | Unique identifier ID | string | Yes | ✅ Consistent | |
| username | Username | string | Yes | ✅ Consistent | |
| email | Email | string | Yes | ✅ Consistent | |
| phone | Mobile number | string | No | ✅ Consistent | |
| status | User status | string | Yes | ✅ Consistent | |
| role | User role | string | Yes | ✅ Consistent | |
| created_at | Creation time | string | Yes | ✅ Consistent | |
| updated_at | Update time | string | Yes | ✅ Consistent | |

#### Error Response (400)

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| error_code | Error code | string | Yes | ✅ Consistent | |
| error_msg | Error description | string | Yes | ✅ Consistent | |

### 3.6 Response Header Information

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| Content-Type | Response content type | string | Yes | ✅ Consistent | application/json |

---

## 4. PUT /v1/users/{user_id} (Update User)

### 4.1 Request Path

| Attribute | Value |
|------|-----|
| Path | /v1/users/{user_id} |
| Check Result | ✅ Consistent |

### 4.2 Request Method

| Attribute | Value |
|------|-----|
| Request Method | PUT |
| Check Result | ✅ Consistent |

### 4.3 Request Header Information

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| Content-Type | Request content type | string | Yes | ✅ Consistent | application/json |
| Accept | Response content type | string | No | ✅ Consistent | application/json |

### 4.4 Request Parameters

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| user_id | User ID | string | Yes | ✅ Consistent | Path parameter, 32-36 character string |
| id | Unique identifier ID | string | No | ✅ Consistent | readOnly=true |
| username | Username | string | Yes | ✅ Consistent | Minimum length 2, maximum length 64 |
| email | Email | string | Yes | ✅ Consistent | format is email |
| phone | Mobile number | string | No | ✅ Consistent | |
| status | User status | string | No | ✅ Consistent | |
| role | User role | string | No | ✅ Consistent | |
| created_at | Creation time | string | No | ✅ Consistent | readOnly=true |
| updated_at | Update time | string | No | ✅ Consistent | readOnly=true |

### 4.5 Response Information

#### Success Response (200)

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| id | Unique identifier ID | string | Yes | ✅ Consistent | |
| username | Username | string | Yes | ✅ Consistent | |
| email | Email | string | Yes | ✅ Consistent | |
| phone | Mobile number | string | No | ✅ Consistent | |
| status | User status | string | Yes | ✅ Consistent | |
| role | User role | string | Yes | ✅ Consistent | |
| created_at | Creation time | string | Yes | ✅ Consistent | |
| updated_at | Update time | string | Yes | ✅ Consistent | |

#### Error Response (400)

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| error_code | Error code | string | Yes | ✅ Consistent | |
| error_msg | Error description | string | Yes | ✅ Consistent | |

### 4.6 Response Header Information

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| Content-Type | Response content type | string | Yes | ✅ Consistent | application/json |

---

## 5. DELETE /v1/users/{user_id} (Delete User)

### 5.1 Request Path

| Attribute | Value |
|------|-----|
| Path | /v1/users/{user_id} |
| Check Result | ✅ Consistent |

### 5.2 Request Method

| Attribute | Value |
|------|-----|
| Request Method | DELETE |
| Check Result | ✅ Consistent |

### 5.3 Request Header Information

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| Accept | Response content type | string | No | ✅ Consistent | application/json |

### 5.4 Request Parameters

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| user_id | User ID | string | Yes | ✅ Consistent | Path parameter, 32-36 character string |

### 5.5 Response Information

#### Success Response (200)

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| success | Whether the deletion succeeded | boolean | Yes | ✅ Consistent | |
| message | Deletion result information | string | No | ✅ Consistent | |

#### Error Response (400)

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| error_code | Error code | string | Yes | ✅ Consistent | |
| error_msg | Error description | string | Yes | ✅ Consistent | |

### 5.6 Response Header Information

| Parameter Name | Description | Type | Required | Check Result | Remarks |
|----------|------|------|----------|----------|------|
| Content-Type | Response content type | string | Yes | ✅ Consistent | application/json |

---

## Check Summary

| Interface | Request Path | Request Method | Request Parameters | Response Information | Request Headers | Response Headers | Overall Status |
|------|----------|----------|----------|----------|--------|--------|----------|
| Create User | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ Pass |
| Query User List | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ Pass |
| Query User | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ Pass |
| Update User | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ Pass |
| Delete User | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ Pass |

**Check Conclusion**: All interfaces conform to the OpenAPI 3.0.3 specification, and the API documentation consistency check passed in full.

```

## Example 2: There is a parsing/consistency issue

### OpenAPI YAML file content with parsing/consistency issues

```yaml
openapi: 3.0.3
info:
  title: User Management System API Documentation
  description: User Management System API Documentation
  version: '1.0'
servers:
  - url: http://www.example.com
    description: example Url
tags:
  - name: User
    description: User Management
paths:
  /v1/users:
    post:
      tags:
        - User
      operationId: CreateUser
      summary: Create User
      description: Create User
      x-is-registered: 'N'
      x-support-sdk: 'N'
      requestBody:
        required: true
        description: The UserInfo object to be created
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/UserInfoNotExist'
      responses:
        '200':
          description: User information
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/UserInfoNotExist'
        '400':
          description: Error response
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorRspNotExist'
    get:
      tags:
        - User
      operationId: ListUsers
      summary: Query user list
      description: Get all users
      x-is-registered: 'N'
      x-support-sdk: 'N'
      requestBody:
        required: false
        description: Request body
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/ListRequest'
      responses:
        '200':
          description: User list
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/UserListRsp'
  /v1/users/{user_id}:
    put:
      tags:
        - User
      operationId: UpdateUser
      summary: Update user
      description: Update user by ID
      x-is-registered: 'N'
      x-support-sdk: 'N'
      parameters:
        - name: user_id
          in: path
          description: User ID
          required: true
          schema:
            type: string
            minLength: 32
            maxLength: 36
      responses:
        '200':
          description: User information
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/UserInfo'
    get:
      tags:
        - User
      operationId: GetUser
      summary: Query user
      description: Get user information by ID
      x-is-registered: 'N'
      x-support-sdk: 'N'
      requestBody:
        required: false
        description: Request body
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/GetRequest'
      parameters:
        - name: user_id
          in: path
          description: User ID
          required: true
          schema:
            type: string
            minLength: 32
            maxLength: 36
      responses:
        '200':
          description: User information
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/UserInfo'
    delete:
      tags:
        - User
      operationId: DeleteUser
      summary: Delete user
      description: Delete user by ID
      x-is-registered: 'N'
      x-support-sdk: 'N'
      parameters:
        - name: user_id
          in: path
          description: User ID
          required: true
          schema:
            type: string
            minLength: 32
            maxLength: 36
      responses:
        '200':
          description: Deletion succeeded
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/DeleteRsp'
components:
  schemas:
    UserInfo:
      description: User information
      required:
        - username
        - email
      properties:
        id:
          type: string
          description: Unique identifier ID
          minLength: 32
          maxLength: 36
          readOnly: true
          example: 00000000000000000000000000000000
        username:
          type: string
          description: Username
          minLength: 2
          maxLength: 64
          example: admin
        email:
          type: string
          description: Email
          format: email
          maxLength: 128
          example: admin@example.com
    UserListRsp:
      description: User list response
      properties:
        total:
          type: integer
          description: Total count
          example: 100
        users:
          type: array
          description: User list
          items:
            $ref: '#/components/schemas/UserInfo'
    DeleteRsp:
      description: Delete response
      required:
        - success
      properties:
        success:
          type: boolean
          description: Whether the deletion succeeded
          example: true

```

### Check report for OpenAPI files with resolution/consistency issues
```markdown
# User Management System API Consistency Check Report

## Check Description

- **Check Target**: UserManagement_error.yaml
- **Check Standard**: OpenAPI 3.0.3 specification

---

## 1. POST /v1/users (Create User)

### 1.1 Request Path

| Attribute | Correct Template | Error Template | Check Result | Remarks (Reason for Inconsistency) |
|------|----------|----------|----------|-------------------|
| Path | /v1/users | /v1/users | ✅ Consistent | |
| Operation ID | CreateUser | CreateUser | ✅ Consistent | |

### 1.2 Request Method

| Attribute | Correct Template | Error Template | Check Result | Remarks (Reason for Inconsistency) |
|------|----------|----------|----------|-------------------|
| Request Method | POST | POST | ✅ Consistent | |

### 1.3 Request Header Information

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| Content-Type | application/json | application/json | string | Yes | ✅ Consistent | |
| Accept | application/json | Not defined | string | No | ⚠️ Warning | Recommended to add |

### 1.4 Request Parameters

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| username | username | Not defined | string | Yes | ❌ Inconsistent | Missing required field username |
| email | email | Not defined | string | Yes | ❌ Inconsistent | Missing required field email |
| requestBody | required: true | required: true | boolean | Yes | ✅ Consistent | |

### 1.5 Response Information

#### Success Response (200)

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| Schema reference | UserInfo | UserInfoNotExist | string | Yes | ❌ Inconsistent | **Schema does not exist** - The error template references an undefined Schema |

#### Error Response (400)

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| Schema | ErrorRsp | ErrorRspNotExist | - | Yes | ❌ Inconsistent | **Schema does not exist** - The error template references an undefined Schema |

### 1.6 OpenAPI Specification Errors

| Error Type | Description | Severity |
|----------|------|----------|
| Schema reference error | References a non-existent Schema: UserInfoNotExist | 🔴 Critical - Will cause parsing failure |
| Schema reference error | References a non-existent Schema: ErrorRspNotExist | 🔴 Critical - Will cause parsing failure |
| Missing field | Missing definition of required field username | 🔴 Critical - Will cause parsing failure |
| Missing field | Missing definition of required field email | 🔴 Critical - Will cause parsing failure |

---

## 2. GET /v1/users (Query User List)

### 2.1 Request Path

| Attribute | Correct Template | Error Template | Check Result | Remarks (Reason for Inconsistency) |
|------|----------|----------|----------|-------------------|
| Path | /v1/users | /v1/users | ✅ Consistent | |
| Operation ID | ListUsers | ListUsers | ✅ Consistent | |

### 2.2 Request Method

| Attribute | Correct Template | Error Template | Check Result | Remarks (Reason for Inconsistency) |
|------|----------|----------|----------|-------------------|
| Request Method | GET | GET | ✅ Consistent | |

### 2.3 Request Header Information

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| Accept | application/json | Not defined | string | No | ⚠️ Warning | Recommended to add |

### 2.4 Request Parameters

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| page | page | Not defined | integer | No | ⚠️ Warning | Missing pagination parameter |
| page_size | page_size | Not defined | integer | No | ⚠️ Warning | Missing pagination parameter |

### 2.5 Response Information

#### Success Response (200)

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| total | total | Not defined | integer | Yes | ⚠️ Warning | Missing total count field |
| page | page | Not defined | integer | No | ⚠️ Warning | Missing pagination information |
| page_size | page_size | Not defined | integer | No | ⚠️ Warning | Missing pagination information |
| users | users | Not defined | array | Yes | ⚠️ Warning | Missing user list field |

### 2.6 OpenAPI Specification Errors

| Error Type | Description | Severity |
|----------|------|----------|
| RequestBody error | A GET request should not have a requestBody | 🔴 Critical - Not allowed by the OpenAPI specification |
| Schema reference error | References a non-existent Schema: ListRequest | 🔴 Critical - Will cause parsing failure |

---

## 3. GET /v1/users/{user_id} (Query User)

### 3.1 Request Path

| Attribute | Correct Template | Error Template | Check Result | Remarks (Reason for Inconsistency) |
|------|----------|----------|----------|-------------------|
| Path | /v1/users/{user_id} | /v1/users/{user_id} | ✅ Consistent | |

### 3.2 Request Method

| Attribute | Correct Template | Error Template | Check Result | Remarks (Reason for Inconsistency) |
|------|----------|----------|----------|-------------------|
| Request Method | GET | GET | ✅ Consistent | |

### 3.3 Request Header Information

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| Accept | application/json | Not defined | string | No | ⚠️ Warning | Recommended to add |

### 3.4 Request Parameters

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| user_id | user_id | user_id | string | Yes | ✅ Consistent | |

### 3.5 Response Information

#### Success Response (200)

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| Schema | UserInfo | UserInfo | - | Yes | ✅ Consistent | |

### 3.6 OpenAPI Specification Errors

| Error Type | Description | Severity |
|----------|------|----------|
| RequestBody error | A GET request should not have a requestBody | 🔴 Critical - Not allowed by the OpenAPI specification |
| Schema reference error | References a non-existent Schema: GetRequest | 🔴 Critical - Will cause parsing failure |

---

## 4. PUT /v1/users/{user_id} (Update User)

### 4.1 Request Path

| Attribute | Correct Template | Error Template | Check Result | Remarks (Reason for Inconsistency) |
|------|----------|----------|----------|-------------------|
| Path | /v1/users/{user_id} | /v1/users/{user_id} | ✅ Consistent | |

### 4.2 Request Method

| Attribute | Correct Template | Error Template | Check Result | Remarks (Reason for Inconsistency) |
|------|----------|----------|----------|-------------------|
| Request Method | PUT | PUT | ✅ Consistent | |

### 4.3 Request Header Information

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| Content-Type | application/json | Not defined | string | Yes | ⚠️ Warning | Recommended to add |
| Accept | application/json | Not defined | string | No | ⚠️ Warning | Recommended to add |

### 4.4 Request Parameters

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| user_id | user_id | user_id | string | Yes | ✅ Consistent | |

### 4.5 Response Information

#### Success Response (200)

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| Schema | UserInfo | UserInfo | - | Yes | ✅ Consistent | |

### 4.6 OpenAPI Specification Errors

| Error Type | Description | Severity |
|----------|------|----------|
| Missing RequestBody | A PUT request should have a requestBody but the error template does not define one | 🔴 Critical - Incomplete functionality |

---

## 5. DELETE /v1/users/{user_id} (Delete User)

### 5.1 Request Path

| Attribute | Correct Template | Error Template | Check Result | Remarks (Reason for Inconsistency) |
|------|----------|----------|----------|-------------------|
| Path | /v1/users/{user_id} | /v1/users/{user_id} | ✅ Consistent | |

### 5.2 Request Method

| Attribute | Correct Template | Error Template | Check Result | Remarks (Reason for Inconsistency) |
|------|----------|----------|----------|-------------------|
| Request Method | DELETE | DELETE | ✅ Consistent | |

### 5.3 Request Header Information

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| Accept | application/json | Not defined | string | No | ⚠️ Warning | Recommended to add |

### 5.4 Request Parameters

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| user_id | user_id | user_id | string | Yes | ✅ Consistent | |

### 5.5 Response Information

#### Success Response (200)

| Parameter Name | Correct Template | Error Template | Type | Required | Check Result | Remarks (Reason for Inconsistency) |
|----------|----------|----------|------|----------|----------|-------------------|
| success | success | success | boolean | Yes | ✅ Consistent | |
| message | message | Not defined | string | No | ⚠️ Warning | Missing message field |

### 5.6 OpenAPI Specification Errors

None

---

## Check Summary

### 5.1 Per-Interface Check Statistics

| Interface | Request Path | Request Method | Request Parameters | Response Information | Request Headers | Response Headers | Overall Status |
|------|----------|----------|----------|----------|--------|--------|----------|
| Create User | ✅ | ✅ | ❌ | ❌ | ✅ | ✅ | ❌ Fail |
| Query User List | ✅ | ✅ | ⚠️ | ⚠️ | ⚠️ | ✅ | ❌ Fail |
| Query User | ✅ | ✅ | ✅ | ✅ | ⚠️ | ✅ | ⚠️ Warning |
| Update User | ✅ | ✅ | ✅ | ✅ | ⚠️ | ✅ | ⚠️ Warning |
| Delete User | ✅ | ✅ | ✅ | ✅ | ⚠️ | ✅ | ⚠️ Warning |

### 5.2 OpenAPI Specification Error Statistics

| Error Type | Occurrences | Description |
|----------|----------|------|
| Non-existent Schema reference | 3 | UserInfoNotExist, ErrorRspNotExist, ListRequest, GetRequest |
| GET request defines RequestBody | 2 | GET /v1/users, GET /v1/users/{user_id} |
| Missing required field definitions | 2 | username, email fields missing |
| Missing RequestBody | 1 | PUT request missing requestBody |

### 5.3 OpenAPI Specification Validation Results

| Validation Item | Result |
|--------|------|
| Schema integrity | ❌ Failed - References to non-existent Schemas exist |
| HTTP method compliance | ❌ Failed - GET requests should not have a requestBody |
| Request body integrity | ❌ Failed - PUT request missing requestBody |
| Required field definitions | ❌ Failed - Missing required field definitions |

### 5.4 Check Conclusion

**Check Conclusion**: The error template contains the following OpenAPI specification errors, which will cause the parser to report errors:

1. **Schema reference errors (critical)**: References to non-existent Schemas
   - UserInfoNotExist (POST request body)
   - ErrorRspNotExist (POST error response)
   - ListRequest (GET request body - should not exist)
   - GetRequest (GET request body - should not exist)

2. **HTTP method violations (critical)**: GET requests should not have a requestBody
   - GET /v1/users defines a requestBody
   - GET /v1/users/{user_id} defines a requestBody

3. **Missing RequestBody (critical)**: PUT requests should have a requestBody
   - PUT /v1/users/{user_id} is missing a requestBody definition

4. **Missing field definitions**: Missing necessary field definitions

**Recommendation**: Fix the above errors strictly in accordance with the OpenAPI 3.0.3 specification to ensure that the API documentation can be parsed normally.

```
