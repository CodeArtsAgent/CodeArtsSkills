<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# swagger2 Template

swagger2 template with best practices.

## Complete Template

```yaml
swagger: '2.0'
info:
  version: v3
  title: APIDesignerService
  description: >-
    APIs exposed by this service; definitions follow the Huawei Cloud API specification.
  x-multiple-version: true
schemes:
  - https
consumes:
  - application/json;charset=utf-8
produces:
  - application/json;charset=utf-8
basePath: /cd-cloud-design
tags:
  - name:  AssociateWithFeature
    x-name: Associate with Feature
    x-order: 1
    description: Associate APIs with features in Vision
paths:
  /v3/user/operated-apis:
    get:
      summary: Query the list of APIs added and modified by a user in a recent period
      description: Query the list of APIs added and modified by a user in a recent period, used by the requirement system to automatically associate APIs with related features
      tags:
        - AssociateWithFeature
      x-iftype: openAPI
      x-open-region-cloud: cut
      x-api-type: inner-public-api
      x-is-registered: 'Y'
      x-support-sdk: 'N'
      x-api-framework: RestfulAPI
      x-api-position: Pod_ZONE
      x-api-user: IAM_User
      x-authority-parameter-url: null
      x-authority-parameter-body: null
      x-api-sensitiveinfo: null
      x-api-userinput-untrust: null
      x-api-privacy-parameter: null
      x-sec-auditlog: 'Y'
      x-sec-upload-download: 0
      x-api-highrisk: 'N'
      x-instance-env: 'env'
      x-auth-token: '00000000000000000000000000000000'
      x-imports: 'org.springframework.format.annotation.DateTimeFormat'
      operationId: ListRecentlyOperatedApis
      consumes:
        - application/json;charset=UTF-8
      produces:
        - application/json;charset=UTF-8
      parameters:
        - name: user_id
          in: query
          description: Current user; use this field when user information cannot be obtained from X-Auth-Token
          required: false
          type: string
          x-example: example-user
          minLength: 6
          maxLength: 20
        - name: start_time
          in: query
          description: Start time
          type: string
          x-annotations: '@DateTimeFormat(pattern = "yyyy-MM-ddTHH:mm:ssZ")'
          required: true
          minLength: 0
          maxLength: 20
        - name: end_time
          in: query
          description: End time
          type: string
          x-annotations: '@DateTimeFormat(pattern = "yyyy-MM-ddTHH:mm:ssZ")'
          required: false
          minLength: 0
          maxLength: 20
      responses:
        '200':
          description: Query succeeded; returns the list of APIs added and modified by the user within the time range
          schema:
            $ref: '#/definitions/APIBaseInfoRsp'
        '400':
          description: Invalid request parameters
          schema:
            $ref: '#/definitions/FailedInfoRsp'
  /v3/relationships/features:
    post:
      summary: Associate APIs with features
      description: Associate APIs with features; currently used when a user associates APIs in a Vision Feature design, where Vision writes this relationship
      tags:
        - AssociateWithFeature
      x-iftype: openAPI
      x-open-region-cloud: cut
      x-api-type: inner-public-api
      x-is-registered: 'Y'
      x-support-sdk: 'N'
      x-api-framework: RestfulAPI
      x-api-position: Pod_ZONE
      x-api-user: IAM_User
      x-authority-parameter-url: null
      x-authority-parameter-body: ms_uuid,api_id
      x-api-sensitiveinfo: null
      x-api-userinput-untrust: null
      x-api-privacy-parameter: null
      x-sec-auditlog: 'Y'
      x-sec-upload-download: 0
      x-api-highrisk: 'N'
      x-instance-env: 'env'
      x-auth-token: '00000000000000000000000000000000'
      operationId: AssociateWithFeature
      consumes:
        - application/json;charset=UTF-8
      produces:
        - application/json;charset=UTF-8
      parameters:
        - name: AssociateWithFeatureRequestBody
          in: body
          description: The API-to-feature relationships to be written to the system
          required: true
          schema:
            $ref: '#/definitions/ApiRelationships'
      responses:
        '200':
          description: Association succeeded
        '400':
          description: Invalid request parameters
          schema:
            $ref: '#/definitions/FailedInfoRsp'
    delete:
      summary: Delete the association between APIs and features
      description: Delete the association between APIs and features; currently used when a user removes the API association in a Vision Feature design
      tags:
        - AssociateWithFeature
      x-iftype: openAPI
      x-open-region-cloud: cut
      x-api-type: inner-public-api
      x-is-registered: 'Y'
      x-support-sdk: 'N'
      x-api-framework: RestfulAPI
      x-api-position: Pod_ZONE
      x-api-user: IAM_User
      x-authority-parameter-url: null
      x-authority-parameter-body: ms_uuid,api_id
      x-api-sensitiveinfo: null
      x-api-userinput-untrust: null
      x-api-privacy-parameter: null
      x-sec-auditlog: 'Y'
      x-sec-upload-download: 0
      x-api-highrisk: 'N'
      x-instance-env: 'env'
      x-auth-token: '00000000000000000000000000000000'
      operationId: DeleteRelationships
      consumes:
        - application/json;charset=UTF-8
      produces:
        - application/json;charset=UTF-8
      parameters:
        - name: DeleteRelationshipsRequestBody
          in: body
          description: The API-to-feature relationships to be deleted
          required: true
          schema:
            $ref: '#/definitions/ApiRelationships'
      responses:
        '200':
          description: Deletion succeeded
        '400':
          description: Invalid request parameters
          schema:
            $ref: '#/definitions/FailedInfoRsp'
  /v3/apis/status-info:
    post:
      tags:
        - AssociateWithFeature
      operationId: BatchListAPIStatusInfo
      summary: Return status information for APIs that match the criteria
      description: >-
        Batch query the status information of APIs; currently used to display the status of associated APIs (designing, in review, baselined, registered, published, etc.) in the Vision Feature design
      x-iftype: openAPI
      x-open-region-cloud: cut
      x-api-type: inner-public-api
      x-is-registered: 'Y'
      x-support-sdk: 'N'
      x-api-framework: RestfulAPI
      x-api-position: Pod_ZONE
      x-api-user: IAM_User
      x-authority-parameter-url: null
      x-authority-parameter-body: ms_uuid,api_id
      x-api-sensitiveinfo: null
      x-api-userinput-untrust: null
      x-api-privacy-parameter: null
      x-sec-auditlog: 'Y'
      x-sec-upload-download: 0
      x-api-highrisk: 'N'
      x-instance-env: 'env'
      x-auth-token: '00000000000000000000000000000000'
      parameters:
        - name: BatchListAPIStatusInfoRequestBody
          in: body
          description: The list of APIs whose status is to be queried
          required: true
          schema:
            $ref: '#/definitions/QueryApiStatusKeyInfo'
      responses:
        '200':
          description: 'List of API information containing status'
          schema:
            $ref: '#/definitions/APIStatusInfoRsp'
        '400':
          description: Invalid request parameters
          schema:
            $ref: '#/definitions/FailedInfoRsp'
definitions:
  APIBaseInfoRsp:
    properties:
      result:
        description: Result
        type: array
        minItems: 0
        maxItems: 2000
        items:
          $ref: '#/definitions/APIBaseInfo'
  APIBaseInfo:
    description: Basic information of the API object
    properties:
      id:
        description: ID of the API object
        type: string
        minLength: 10
        maxLength: 10
      name:
        description: Name of the API object
        type: string
        minLength: 10
        maxLength: 20
      url:
        description: Detailed address of the API object
        type: string
        minLength: 50
        maxLength: 120
  FailedInfoRsp:
    description: Error information object returned on failure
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
  ApiRelationships:
    description: Relationship between APIs and features or requirements
    properties:
      relationships:
        description: Relationships to be processed
        type: array
        minItems: 1
        maxItems: 1000
        items:
          $ref: '#/definitions/RestApiRelationInfo'
  QueryApiStatusKeyInfo:
    description: The list of APIs whose status is to be queried
    properties:
      use_cache:
        description: When true, prioritize querying the interface action data from the cache (cached for 5 minutes)
        type: boolean
        default: true
      apis:
        description: The list of APIs whose status is to be queried
        type: array
        minItems: 1
        maxItems: 1000
        items:
          $ref: '#/definitions/RestApiKeyInfo'
  APIStatusInfoRsp:
    description: List of APIs with API status
    properties:
      api_status:
        description: API information containing API status
        type: array
        readOnly: true
        items:
          $ref: '#/definitions/APIStatusInfo'
  RestApiKeyInfo:
    description: Key information of the REST API
    required:
      - ms_uuid
      - ms_branch
    properties:
      ms_uuid:
        type: string
        description: Microservice uuid
        minLength: 2
        maxLength: 64
      ms_branch:
        type: string
        description: Branch name of the microservice to which the API belongs
        minLength: 2
        maxLength: 64
      api_id:
        type: string
        description: Internal ID of the API in the API Designer system; when non-empty, values used to uniquely identify the API such as operation_id, api_http_method, and api_full_url are invalid.
        minLength: 2
        maxLength: 64
      operation_id:
        type: string
        description: Corresponds to the operationId in the Yaml file; when api_id is non-empty, no need to fill in.
        minLength: 2
        maxLength: 255
      api_http_method:
        type: string
        description: httpMethod of the API; when api_id is non-empty, no need to fill in.
        minLength: 3
        maxLength: 10
      api_full_url:
        type: string
        description: Corresponds to basePath + API url; when api_id is non-empty, no need to fill in.
        minLength: 2
        maxLength: 1024
    example:
      ms_uuid: "00000000000000000000000000000000"
      ms_branch: "master"
      api_id: "00000000000000000000000000000000"
      operation_id: "taskCaseQueryUsingGET"
      api_http_method: "get"
      api_full_url: "/attask/v1/task/queryCases/{taskId}"
  RestApiRelationInfo:
    description: Relationship information between the REST API and features or requirements
    required:
      - feature_id
    allOf:
      - $ref: '#/definitions/RestApiKeyInfo'
      - type: object
        properties:
          feature_id:
            type: string
            description: ID of the feature or requirement associated with the API
            minLength: 2
            maxLength: 64
            example: "FE2000010100001"
    example:
      feature_id: "FE2000010100001"
  APIStatusInfo:
    description: API information containing the service, microservice, owning API file, and status
    allOf:
      - $ref: '#/definitions/RestAPIBaseInfo'
      - type: object
        properties:
          file_id:
            type: string
            description: File ID
            readOnly: true
          file_name:
            type: string
            description: File name
            readOnly: true
          file_classification:
            description: Category to which the file belongs
            type: array
            readOnly: true
            items:
              type: string
          interface_type:
            type: string
            description: Object type for non-REST APIs, e.g., service, message, etc. in proto files; define, function, etc. in .h files.
            readOnly: true
          api_status:
            type: string
            description: Status of the API, e.g., designing, in review, baselined, registered, published, etc.
            readOnly: true
          api_view_detail_url:
            type: string
            description: URL for viewing API details in APIDesigner
            readOnly: true
          api_iam_action:
            description: Interface action content configured in APIDesigner
            type: array
            items:
              type: string
              description: Interface action content
              minLength: 0
              maxLength: 256
            minItems: 0
            maxItems: 1000
            readOnly: true
          api_iam_action_parse_time:
            description: Time when the action content was obtained by parsing the configured interface file content in APIDesigner
            type: string
            x-annotations: '@DateTimeFormat(pattern = "yyyy-MM-ddTHH:mm:ssZ")'
            minLength: 0
            maxLength: 20
            readOnly: true
    example:
      file_id: "r6a9843d3f844ce3becc3d10c40028fb"
      file_name: "rest-services-resource.yaml"
      api_status: "Designing"
      file_classification:
        - "Microservice Management"
        - "External API"
      api_view_detail_url: "https://docs.example.invalid"
  RestAPIBaseInfo:
    description: Detailed information of the API interface
    properties:
      api_id:
        description: ID of the API interface
        type: string
        minLength: 10
        maxLength: 10
      api_name:
        description: Name of the API interface
        type: string
        minLength: 15
        maxLength: 20
      service_name:
        description: Name of the microservice served by the API interface
        type: string
        minLength: 20
        maxLength: 50
      status:
        description: Current status of the API interface (AVAILABLE: available, BLOCKED: blocked; OFFLINE: offline)
        type: string
        minLength: 5
        maxLength: 10
        enum:
          - AVAILABLE
          - BLOCKED
          - OFFLINE
        default: 'AVAILABLE'
```
