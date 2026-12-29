<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# openapi3 Template

Openapi 3 yaml template with best practices.

## Complete Template

``` yaml
openapi: 3.0.3
info:
  title: Huawei Api Documentation
  description: Huawei Api Documentation
  contact:
    name: Huawei Api Documentation
    url: http://www.example.com/support
    email: support@example.com
  license:
    name: Apache 2.0
    url: 'http://www.apache.org/licenses/LICENSE-2.0'
  version: '1.0'
servers:
  - url: http://www.example.com
    description: example Url
tags:
  - name: Demo
    description: Demo
paths:
  /v1/demos:
    post:
      tags:
        - Demo
      operationId: CreateDemoInfo
      summary: Create Demo
      description: Create demo
      x-is-registered: "N"
      x-support-sdk: "N"
      requestBody:
        description:  DemoInfo object that needs to be update
        content:
          'application/json':
            schema:
              $ref: '#/components/schemas/DemoInfo'
      responses:
        '200':
          description: Demo Information
          content:
            application/json:
              schema:
                "$ref": "#/components/schemas/DemoInfo"
        '400':
          description: Error response
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorRsp'
  /v1/demos/{demo_id}:
    put:
      tags:
        - Demo
      operationId: UpdateDemoInfo
      summary: Update Demo
      description: Update demo
      x-is-registered: "N"
      x-support-sdk: "N"
      parameters:
        - name: demo_id
          in: path
          description: ID of Demo
          required: true
          schema:
            type: string
            minLength: 32
            maxLength: 36
      requestBody:
        description:  DemoInfo object that needs to be update
        content:
          'application/json':
            schema:
              $ref: '#/components/schemas/DemoInfo'
      responses:
        '200':
          description: Demo Information
          content:
            application/json:
              schema:
                "$ref": "#/components/schemas/DemoInfo"
        '400':
          description: Error response
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorRsp'
    get:
      tags:
        - Demo
      operationId: ShowDemoInfo
      summary: Query Demo
      description: Get demo info by id
      x-is-registered: "N"
      x-support-sdk: "N"
      parameters:
        - name: demo_id
          in: path
          description: ID of Demo
          required: true
          schema:
            type: string
            minLength: 32
            maxLength: 36
      responses:
        '200':
          description: Demo Information
          content:
            application/json:
              schema:
                "$ref": "#/components/schemas/DemoInfo"
        '400':
          description: Error response
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorRsp'
    delete:
      tags:
        - Demo
      operationId: DeleteDemoInfo
      summary: Delete Demo
      description: Delete demo by id
      x-is-registered: "N"
      x-support-sdk: "N"
      parameters:
        - name: demo_id
          in: path
          description: ID of Demo
          required: true
          schema:
            type: string
            minLength: 32
            maxLength: 36
      responses:
        '200':
          description: Demo Information
          content:
            application/json:
              schema:
                "$ref": "#/components/schemas/DemoInfo"
        '400':
          description: Error response
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorRsp'
components:
  schemas:
    DemoInfo:
      description: This is a demo
      required:
        - name
      properties:
        id:
          type: string
          description: Unique identifier ID
          minLength: 32
          maxLength: 36
          readOnly: true
          example: 00000000000000000000000000000000
        name:
          type: string
          description: Name
          minLength: 2
          maxLength: 64
          example: MyDemo
        description:
          type: string
          description: Description
          minLength: 2
          maxLength: 512
          example: this is a demo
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
