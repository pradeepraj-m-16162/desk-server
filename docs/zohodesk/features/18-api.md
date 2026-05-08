# Zoho Desk REST API

- Source: <https://desk.zoho.com/DeskAPIDocument>
- Captured: 2026-05-08
- License/Trademarks: All API names, paths, and descriptions are property of Zoho Corporation.

## Conceptual chapters (Authentication, errors, pagination, webhooks, ...)

# Introduction

Zoho Desk APIs facilitate integration with other Zoho applications and third-party tools by adhering to RESTful principles. These APIs enable you to programmatically fetch and edit data in the different modules in Zoho Desk, such as Tickets, Contacts, Accounts and so on. All the APIs follow HTTP rules and error codes. To keep yourself updated about the changes in our APIs, follow the Zoho Desk Developer APIs forum.

---

# Getting Started

All Zoho Desk APIs require these two mandatory fields in the header.

1. `Authorization` - Authentication request token
2. `orgId` -ID of the organization to access. All API endpoints except `/organizations` mandatorily require the orgId.

---

# HTTP Methods

Zoho Desk APIs enable data manipulation and retrieval through different HTTP methods.

| Method | Purpose |
| --- | --- |
| GET | Retrieve resources |
| POST | Create resources and perform resource actions |
| PUT | Update resources |
| PATCH | Partially update resources |
| DELETE | Delete resources |

---

# Errors

Zoho Desk uses HTTP status codes to indicate success or failure of API calls. Status codes in the 2xx range indicate success, 4xx range indicate error in the information provided, and 5xx range indicate server side errors. The following table lists some commonly used HTTP status codes.

### HTTP Status Codes

| Status Code | Description |
| --- | --- |
| 200 | OK |
| 201 | Created |
| 204 | No content |
| 400 | Bad request |
| 401 | Unauthorized |
| 403 | Forbidden (Unauthorised access) |
| 404 | URL not found |
| 405 | Method not allowed (Method called is not supported for the API invoked) |
| 413 | Payload Too Large |
| 415 | Unsupported Media Type |
| 422 | Unprocessable Entity |
| 429 | Too Many Requests |
| 500 | Internal error |

  

Besides HTTP status codes and their corresponding error messages, error responses for Zoho Desk APIs also include a machine-parsable **errorCode** param to simplify error handling.

The different errorCodes and their uses are described below.

### --- UNAUTHORIZED

This errorCode value appears if the authentication token in the API request is invalid

### --- INVALID\_OAUTH

This errorCode value appears if the OAuthToken is invalid or expired.

### --- SCOPE\_MISMATCH

This errorCode value appears if the OAuthToken does not contain the scope required to perform the operation.

### --- OAUTH\_ORG\_MISMATCH

This errorCode value appears if the user chooses a different organization while generating the OAuthToken instead of the organization in which they want to perform the operation.

### --- FORBIDDEN

This errorCode value appears if the user does not have all the permissions required to access the resource.

### --- LICENSE\_ACCESS\_LIMITED

This errorCode value appears if the user is unable to perform an action due to the limitations of the Zoho Desk edition in use

The possible values for the **feature** key are

* `AGENTS`
* `LIGHT_AGENTS`
* `TEAM`

The possible values for the **editionType** key are

* `FREE`
* `EXPRESS`
* `STANDARD`
* `PROFESSIONAL`
* `ENTERPRISE`

### --- URL\_NOT\_FOUND

This errorCode value appears if the URL provided is invalid or does not exist.

### --- METHOD\_NOT\_ALLOWED

This errorCode value appears if the method in the API request is known by the server but disabled for the API requested.

### --- RESOURCE\_SIZE\_EXCEEDED

This errorCode value appears if the size of the resource exceeds the limit defined by the server.

### --- UNSUPPORTED\_MEDIA\_TYPE

This errorCode value appears if the server refuses the request as a result of receiving the input in an unsupported format.

### --- INVALID\_DATA

This errorCode value appears if there are inaccuracies, such as duplicate entries or invalid IDs, in the data given by the user. The type of inaccuracy is identified by the **errorType** param.

The possible values for the **errorType** key are:

* **invalid** - the field contains an invalid value
* **duplicate** - the field contains a value that already exists
* **missing** - the field does not contain a value

The field that contains the inaccurate value is returned in the **fieldName** param, which is represented in the JSON Pointer convention

### --- UNPROCESSABLE\_ENTITY

This errorCode value appears if the input does not fulfil the conditions necessary for successfully executing the API.

### --- ONLY\_LIVECHAT\_USER

This errorCode value appears if the API request tries to remove the last user remaining in a department that has live chat enabled

### --- DUPLICATE\_CONTRACT

This errorCode value appears if the user creates a contract for an SLA with existing or overlapping time periods.

* The key **existingContracts** is an array containing one or more contract entities.

### --- EXTENSION\_ERROR

This errorCode value appears when the Extension API fails to process a request due to an exception received from an external service such as Sigma, DRE, or the Marketplace.

The **errorDetails** provide information about the source and cause of the failure:

* **service:** Indicates the external service from which the error originated.
* **serviceErrorMessage:** Provides a detailed description of the failure as returned by the external service.

### --- INTEGRATION\_ADMIN\_ERROR

This errorCode value appears if the API request tries to deactivate a user who has enabled integrations in the help desk portal

The **integration** param returns the integration the user enabled in the portal. The possible values are :

* `LIVECHAT`

### --- THRESHOLD\_EXCEEDED

This errorCode value appears if the user sends too many requests within a given amount of time ("rate limiting").

### --- TOO\_MANY\_REQUESTS

This errorCode value appears if the user fires too many requests in a simultaneous/concurrent manner ("rate limiting").

### --- INTERNAL\_SERVER\_ERROR

This errorCode value appears if the server encounters an unexpected condition that prevents it from fulfilling the request.

---

# Pagination

In Zoho Desk, you can fetch multiple resources using listing APIs, such as list tickets , list agents and list departments and so on. The retrieval and arrangement of these resources on end-users' screen is called pagination. Pagination in listing APIs is made possible by two parameters: `from` and `limit`

| Attributes | Description |
| --- | --- |
| from | from indicates the offset from which the records is to be fetched **the default value of from parameter is 1** |
| limit | limit indicates the number of records the API must fetch. **The default value of limit will be 10.** A single API request can fetch a maximum of **50** resources. However, some APIs support higher limits, which is mentioned in the API document, wherever applicable |

  
  

The paginated responses are retrieved in the form of JSON objects that contain a key called **data** and a JSON array of resources (objects) as the value.

---

# Include

Zoho Desk enables you to retrieve different related resources through a single API request, which is made possible by the `include` query param. This query param takes a comma separated list of values corresponding to the API.

---

# Conventions

1. Always ignore undocumented fields or enum values present in the api response.These fields could be either experimental or deprecated.
2. Data fields in tickets, contacts, accounts, tasks etc are dynamic. This is due to security field filtering applied for user profile. Hence when coding with data from these api always consider them as dynamic.

---

# Compatibility

Backwards Compatibility on api changes is always maintained. Minor api changes like field, URL, query param deprecation will be notified via forum with a transistion period. Support will be revoked after the end of transition period. Only major api interface change will involve the version number in the URL to change.

---

# API Credits

Every time you make an API call in Zoho Desk, it uses up **API credits**. These credits help control usage and ensure system performance stays stable.

The number of credits used depends on what kind of operation you're performing. Simple actions use fewer credits, while complex actions use more.

### Examples:

* Fetch a single record: 1 credit per call
* Update many records: 25 credits per call (based on the operation complexity)

---

# Credit Allocation by Edition

Every Zoho Desk edition comes with a set of base credits by default. Additional credits are also provided based on the number of users you have purchased, excluding light agents.

| Edition | Base Credits + Additional Credits per User |
| --- | --- |
| Free/ Trial period | 5,000 + 0 |
| Express | 25,000 + 100/User |
| Standard | 50,000 + 250/User |
| Professional | 75,000 + 500/User |
| Enterprise/Zoho One/CRM Plus | 100,000 + 1,000/User |

  

For example, if a portal is using the Professional edition and has 50 users.

* The base credit is 75,000.
* Each user gets 500 credits, so 50 x 500 = 25,000
* Total: 75,000 + 25,000 = 100,000 credits.

Here is a calculator to find the available credit limits based on your edition and the number of users.

## Calculate credits limits

Edition:
Enterprise/ZohoOne/CRMPlusProfessionalStandardExpressPurchased Users Count:

200,000 Credits

With the purchase of 100 users for **Enterprise/ZohoOne** edition

  

API credits are tracked on a 24-hour cycle, from 00:00 to 23:59:59, based on the timezone of your data center. These credits reset every 24 hours.

Once you have used up all your base and user credits, you can purchase additional credits

### `Note:`

Unused credits will expire after the 24-hour period ends.

You can view the daily base credits available to your organization by navigating to **Setup > Developer Space > APIs.**

![](https://static.zohocdn.com/zohodeskstatic/app/images/CreditsInfo.7c14e94e54059c9e5d0d.png)

You can easily track your credit usage by checking this section. It provides a detailed breakdown showing how many credits have already been consumed and how many are still available for use.

  
 no i18n ![](https://static.zohocdn.com/zohodeskstatic/app/images/CreditUsageGraph.5d638962345bbdfdcd1c.png)

### `Note:`

API credit usage is presented for the current day. Please allow up to 15 minutes for the latest usage information to be updated.

---

# Concurrency Limits

In addition to API credits, Zoho Desk also uses a concurrency system to manage API usage. Concurrency limits define the maximum number of API calls that can be active at the same time from a portal

These limits differ based on your Zoho Desk edition.

| Edition | Concurrency Limits |
| --- | --- |
| Free/ Trial period | 5 |
| Express | 10 |
| Standard | 10 |
| Professional | 15 |
| Enterprise/Zoho One/ CRM Plus | 25 |
|

  

If you exceed the allowed concurrency limit, you will receive an error message, as shown

In such cases, you can terminate (kill) some ongoing API calls to continue.

Since concurrency is based on the number of simultaneous active calls, each active API call still consumes credits as usual.

You can make as many API calls as needed per minute, as long as the number of active calls at any given time **stays within your editions concurrency limits.**

---

# Credit Consumption Model

Desk uses two types of credit consumption models depending on the nature of the API

---

# Ratelimit Response Headers

You can track how many API credits are used and how many are remaining by checking the response headers of your API call.

| Response Header Name | Description |
| --- | --- |
| X-Rate-Limit-Request-Weight-v3 | The number of credits used for that specific API call. |
| X-Rate-Limit-Remaining-v3 | The credits left for portal for the current day. |
| Retry-After | The time (in seconds) you need to wait before trying the next API request. This appears in the response header only after you reach the rate limit. |

### `Note:`

The Retry-After header appears only when your portal hits the maximum daily credit limit.

---

# Setting Credit Alert Notifications

You can set up alert notifications to stay informed about your API credit usage. By specifying a threshold limit in percentage, the system will automatically trigger an alert when your API usage reaches that defined limit. This helps you proactively manage your consumption and avoid unexpected disruptions. Learn how to configure API usage alerts.

---

# Step 1: Register your Application

First, register your app in Zoho's Developer Console, which you can access here.

### Choose a client type

* **Java Script:** Applications that run exclusively on a browser and are independent of a web server.
* **Web Based:** Applications that are clients running on a dedicated HTTP server.
* **Mobile:** Applications that are installed on smart phones and tablets.
* **Non-browser Mobile Applications:** Applications for devices without browser provisioning such as smart TVs and printers.
* **Self Client:** If your application is a stand-alone application that performs only back-end jobs like data-sync (without any manual intervention).

![](https://static.zohocdn.com/zohodeskstatic/app/images/APIDocument_register-application-1.64eea632852426debca5.png) no i18n

For more details, refer to OAuth Overview.

### Choose Web based client and Enter the following details:

* **Client Name:** The name of your application you want to register with Zoho.
* **Homepage URL:** The URL of your web page.
* **Authorized Redirect URIs:** A valid URL of your application to which Zoho Accounts redirects you with a grant token(code) after successful authentication.

![](https://static.zohocdn.com/zohodeskstatic/app/images/APIDocument_register-webclient.a2218a0e001ab495ff09.png)
  

On successful registration, you will be provided with a client ID and a client secret. These are your OAuth credentials.

![](https://static.zohocdn.com/zohodeskstatic/app/images/APIDocument_register-webclient-response.ae186c645f4c33051042.png)

---

# Step2: Making the Authorization Request

To use the Zoho Desk APIs, the user must authenticate the application to make API calls on their behalf with an access token.

The access token, in return, must be obtained from a grant token (authorization code). The Zoho Desk APIs use the authorization code grant type to provide access to protected resources.

There are two ways in which you can generate the grant token based on the client type.

* Web-based application
* Self-client

---

# Generating OAuth Tokens Using Self Client

Use this method to generate the grant token if your application does not have a domain and a redirect URL.  
You can also use this option when your application is a standalone server-side application performing a back-end job.

1. Go to Zoho Developer Console.
2. Choose **Self Client** from the list of client types, and click **Create Now**.
3. Click **OK** in the pop up to enable a self client for your account.
4. Now, your client ID and client secret are displayed under the Client Secret tab.

   ![](https://static.zohocdn.com/zohodeskstatic/app/images/APIDocument_self-client-id-secret.4f3d4a483b8085166bc1.png)
5. Click the **Generate Code** tab and enter the required scope separated by commas. Refer to our list of Scopes, for more details.
6. Select the **Time Duration** for which the grant token is valid. Please note that after this time, the grant token expires.
7. Enter a description and click **Generate**.

   ![](https://static.zohocdn.com/zohodeskstatic/app/images/APIDocument_self-client-grant-token.8828feaaa6e90dac5594.png)
8. The generated code for the specified scope is displayed. Copy the grant token.

   ![](https://static.zohocdn.com/zohodeskstatic/app/images/APIDOcument_self-client-grant-token2.636f8841ef224df2e788.png)

### `Note`:

Generating the grant token is a one-time process, provided you generate the access and refresh tokens within the time the grant token is valid for.

---

# Step 3: Generating Tokens

Invoke a URL in the following format to exchange the authorization code (obtained at the end of the previous step) with an OAuthToken.

| Parameter | Description |
| --- | --- |
| code | Authorization code obtained after generating the grant token. |
| client\_id | Client ID obtained after registering the client. |
| client\_secret | Client secret obtained after registering the client. |
| grant\_type | `"authorization_code"` |
| redirect\_uri | Redirect URI mentioned while registering the client. |

  

After invoking the URL, you will be presented with an access token, which you must include in all API calls.

### `Note:`

Each access token is valid for **only an hour** and used only for the operations defined in the scope.

Refresh token does not expire. Use it to refresh access tokens when they expire.

You can only generate a maximum of **five** refresh tokens in a minute.

---

# Step 4: Refreshing your Access Tokens

Access tokens generally expire in one hour, which means a new access token has to be generated to keep the process going. You can eliminate the need to perform the entire procedure to generate access tokens, by using refresh tokens. Once the access token expires, the refresh token can be used to generate a new access token.

Refresh token can be obtained only when `access_type` is set to `offline` while creating the access token.

Refer to the example to understand how an access token can be obtained using the refresh token.

### `Note:`

* A "User" in an organization can have a maximum of 20 refresh tokens. And each refresh token can have a maximum of 15 active access tokens (non expired).
* When a user creates a 16th access token, the system deletes the first created access token. Similarly, when the user creates the 21st refresh token, the system deletes the first created refresh token.
* We have provided with a sample test OAuth in all the examples, so that you can test any example on your own. You can replace the sample OAuth Token with your actual token to test requests from your Desk account.

---

# Step 5: Revoking Tokens

If you want to revoke your refresh token, Make a POST request with the following URL:

`https://accounts.zoho.com/oauth/v2/token/revoke?token={refresh_token}`

Refer to the example to understand how a refresh token can be revoked.

---

# Using OAuth Token In API Calls

To invoke Zoho Desk's APIs, pass the access token in the Authorization parameter in the header, as shown in the example.

---

# OAuth Scopes

The various scopes accessible using Zoho Desk's APIs are as follows:

| ScopeName | Description |
| --- | --- |
| Desk.tickets.ALL | Grants read and write access to tickets and related data. |
| Desk.tickets.READ | Grants read access to tickets and related data. |
| Desk.tickets.WRITE | Grants write access to tickets. |
| Desk.tickets.UPDATE | Grants update access to tickets and related data. |
| Desk.tickets.CREATE | Grants access to create tickets |
| Desk.tickets.DELETE | Grants access to delete tickets |
| Desk.contacts.READ | Grants read access to contacts, accounts and related data |
| Desk.contacts.WRITE | Grants write access to contacts, accounts and related data |
| Desk.contacts.UPDATE | Grants update access to contacts, accounts and related data |
| Desk.contacts.CREATE | Grants access to create contacts and accounts |
| Desk.tasks.ALL | Grants read and write access to tasks and related data |
| Desk.tasks.WRITE | Grants write access to tasks and related data |
| Desk.tasks.READ | Grants read access to tasks and related data |
| Desk.tasks.CREATE | Grants access to create tasks |
| Desk.tasks.UPDATE | Grants update access to tasks and related data |
| Desk.tasks.DELETE | Grants access to delete tasks |
| Desk.basic.READ | Grants read access to basic data, such as organizations, agents and departments |
| Desk.basic.CREATE | Grants access to create basic data, such as organizations, agents and departments |
| Desk.search.READ | Grants access to search for data |
| Desk.events.ALL | Grants read and write access to the events subscription |
| Desk.events.READ | Grants read access to the events subscription |
| Desk.events.WRITE | Grants write access to the events subscription |
| Desk.events.CREATE | Grants access to create events subscription |
| Desk.events.UPDATE | Grants update access to the events subscription |
| Desk.events.DELETE | Grants delete access to the events subscription |
| Desk.articles.READ | Grants read access to articles |
| Desk.articles.CREATE | Grants access to create articles |
| Desk.articles.UPDATE | Grants update access to articles |
| Desk.articles.DELETE | Grants delete access to articles |

---

# Organization Binding

Any OAuth token generated is linked to a Zoho Desk organization. This step of associating the token and the organization, which happens in the backend while getting authorization consent from the end user, is called organization binding.

If the end-user has only one Zoho Desk organization (portal), the OAuth token is linked to it automatically. If they have multiple organizations, they must manually select the one with which the token must be linked, as illustrated in the following image.

![](https://static.zohocdn.com/zohodeskstatic/app/images/APIDocument_OAuthOrgConSentDemo.b8c4a5260162aa9b9678.png)
  

After they click the Submit button, the OAuth token is generated with the organization information bound to it.

Zoho Desk APIs automatically extract organization information from OAuth tokens. Therefore, it is not necessary to add the extra `orgId` query parameter in an API call or pass it in the API's header. However, if you choose to do so, make sure that the value of `orgId` is same as that of the portal bound with the OAuth token. If the IDs do not match, the API call fails, and the OAUTH\_ORG\_MISMATCHerror message is returned.

---

# Webhook

Zoho Desk supports webhooks that asynchronously deliver information on events that occur in the help desk. These events include actions, such as creating or updating a ticket, contact, or account, and so on. For information on how to include Zoho Desk webhooks in your service, refer to this document.

## Complete table of contents

Every named section in the official Zoho Desk API reference. Open
the source URL above and Ctrl-F the heading to jump to the matching
request/response details.

- Introduction
- Getting Started
- HTTP Methods
- Errors
    - HTTP Status Codes
    - UNAUTHORIZED
    - INVALID_OAUTH
    - SCOPE_MISMATCH
    - OAUTH_ORG_MISMATCH
    - FORBIDDEN
    - LICENSE_ACCESS_LIMITED
    - URL_NOT_FOUND
    - METHOD_NOT_ALLOWED
    - RESOURCE_SIZE_EXCEEDED
    - UNSUPPORTED_MEDIA_TYPE
    - INVALID_DATA
    - UNPROCESSABLE_ENTITY
    - ONLY_LIVECHAT_USER
    - DUPLICATE_CONTRACT
    - EXTENSION_ERROR
    - INTEGRATION_ADMIN_ERROR
    - THRESHOLD_EXCEEDED
    - TOO_MANY_REQUESTS
    - INTERNAL_SERVER_ERROR
- Pagination
- Include
- Conventions
- Compatibility
- Zoho Desk API - OpenAPI Specification 3.1.0
  - Overview
  - Why OpenAPI Specification 3.1.0?
  - GitHub Repository Details
    - Note:
- API Credits
    - Examples:
- Credit Allocation by Edition
  - Calculate credits limits
    - Note:
    - Note:
- Concurrency Limits
- Credit Consumption Model
  - Fixed credit consumption
    - Example:
  - Variable credit consumption
    - 1. Credits for bulk write operations
    - 2. Credits for fetching multiple records
    - Credit Breakdown by record range:
    - Note:
- Increase API Credits
    - Note:
  - Calculate Add-on limits
- Ratelimit Response Headers
    - Note:
- Setting Credit Alert Notifications
- Authentication(OAuth)
  - Why should we use OAuth2.0?
  - How OAuth2.0 works?
  - Terminologies
    - Protected resources:
    - Resource server:
    - Resource owner:
    - Client:
    - Client ID:
    - Client Secret:
    - Authentication server:
    - Authentication code:
  - Tokens
    - Access Token:
    - Refresh Token:
- Step 1: Register your Application
    - Choose a client type
    - Choose Web based client and Enter the following details:
- Step2: Making the Authorization Request
  - Web-based application
    - When the user clicks Accept:
    - When the user clicks Reject:
    - Note:
- Generating OAuth Tokens Using Self Client
    - Note :
- Step 3: Generating Tokens
    - Note:
- Step 4: Refreshing your Access Tokens
    - Note:
- Step 5: Revoking Tokens
- Using OAuth Token In API Calls
- OAuth Scopes
- Organization Binding
- Webhook
- Help Center
- Java SDK
- Organizations
    - ATTRIBUTES
- Get organization
    - Query Params
- Get all organizations
- Get accessible organizations
- Update organization
    - Attributes
- Get organization logo
    - Query Params
- Get organization favicon
    - Query Params
- Update organization logo
    - File Params
- Update organization favicon
    - File Params
- Delete organization logo
- Delete organization favicon
- Update default organization
    - Attributes
- Businesshours
    - ATTRIBUTES
- Create business hours set
    - Attributes
- Get business hours set
- Update business hours set
    - Attributes
- Delete business hours set
- List business hour sets
    - Query Params
- List associated automation rules
    - Query Params
- HolidayList
    - ATTRIBUTES
- Create holiday list
    - Attributes
- Get holiday list
- Update holiday list
    - Attributes
- Delete holiday list
- List holiday lists
    - Query Params
- Departments
    - ATTRIBUTES
- Get department
- List departments
    - Query Params
- List agents in department
    - Query Params
- Get department count
    - Query Params
- Get department details by department IDs
    - Query Params
- Check for duplicate departments
    - Query Params
- Add department
    - Attributes
- Update department
    - Attributes
- Disable department
    - Attributes
- Enable department
- Associate agents to department
    - Attributes
- Dissociate agents from department
    - Attributes
- Get department logo
    - Query Params
- Upload department logo
    - File Params
- Delete department logo
- Domain Mapping
    - ATTRIBUTES
- Add domain
    - Attributes
- Verify domain
    - Attributes
- Apply domain
    - Attributes
- Reset current domain
- List domains
    - Query Params
- Products
    - ATTRIBUTES
- Get product
    - Query Params
- List products
    - Query Params
- Create product
    - Attributes
- List tickets by products
    - Query Params
- Update product
    - Attributes
- Move Products to trash
    - Attributes
- Search for duplicate records
    - Query Params
- Associate contacts with a product
    - Attributes
- Associate accounts with a product
    - Attributes
- List accounts associated with product
    - Query Params
- List contacts associated with product
    - Query Params
- Product Attachments
    - ATTRIBUTES
- List all attachments
    - Query Params
- Create an attachment
    - File Params
- Delete an attachment
- Locales
- List all countries
- List all languages
- List all time zones
- Modules
    - ATTRIBUTES
- Create Custom Module
    - Attributes
- Edit Custom Module
    - Attributes
- Get a Module
- Get All Modules
    - Query Params
- Get modules accessible to current user profile
- Get modules
- OrganizationFields
    - ATTRIBUTES
- Get organization fields in a module
    - Query Params
- Create Field
    - Query Params
    - Attributes
- Edit Field
    - Attributes
- Get Field
- Get Field Permissions
- Update Field Permissions
    - Attributes
- Delete Field
- Get organization custom fields count in a module
    - Query Params
- Get organization custom fields criteria references
    - Query Params
- Records
    - ATTRIBUTES
- Create a Record
    - Attributes
- Update a Record
    - Attributes
- Get a Record
- Get Records
    - Query Params
- Get record count
    - Query Params
- Move Records To Trash
    - Attributes
- Update Many records
    - Attributes
- DependencyMappings
    - ATTRIBUTES
- List dependency mappings in a layout
    - Query Params
- Get possible dependency mappings in a layout
    - Query Params
- Create dependency mapping
    - Attributes
- Update dependency mapping
    - Attributes
- Delete dependency mapping
- Layouts
    - ATTRIBUTES
- List Layouts
    - Query Params
- Get Layout
- Clone Layout
    - Attributes
- Create Layout
    - Attributes
- Update Layout
    - Attributes
- Delete Layout
    - Attributes
- DeActivate Layout
    - Attributes
- Activate Layout
- Get Layout Profiles
- Associate Layout profiles
    - Attributes
- Standard Layout Format
    - Query Params
- Get MyForm
    - Query Params
- Replace PickList Value in all Existing Records
    - Attributes
- Update Layout Field
    - Query Params
    - Attributes
- Remove Field in Layout
- Clone Fields to other Layout
    - Attributes
- Get PickList Value in Layout
    - Query Params
- LayoutRules
    - ATTRIBUTES
- Get Layout Rule
    - Query Params
- Get Layout Rules for department or layout
    - Query Params
- Create Layout Rule
    - Query Params
    - Attributes
- Update Layout Rule
    - Query Params
    - Attributes
- Delete Layout Rule
- List Criteria Fields For Layout Rules
    - Query Params
- ValidationRules
    - ATTRIBUTES
- Get Layout Validation Rule
    - Query Params
- Get Layout Validation Rules for department or layout
    - Query Params
- Create Layout Validation Rule
    - Query Params
    - Attributes
- Update Layout Validation Rule
    - Query Params
    - Attributes
- Delete Validation Rule
- List Criteria Fields For Layout Validation Rules
    - Query Params
- Data Sharing Rules
    - ATTRIBUTES
- Get data sharing rules
- Update data sharing rules
    - Attributes
- Agents
    - ATTRIBUTES
- Get agent
    - Query Params
- List agents
    - Query Params
- Get agents count
    - Query Params
- Get agent details by agentId
    - Query Params
- Get My Information
    - Query Params
- Activate agents
    - Attributes
- Deactivate agent
- Reinvite unconfirmed agents
    - Attributes
- Add agent
    - Attributes
- Update agent
    - Attributes
- Delete unconfirmed agents
    - Attributes
- Delete confirmed agent
    - Attributes
- Anonymize deleted agent
    - Attributes
- Upload my photo
    - File Params
- Get agent photo
    - Query Params
- Delete My Photo
- Get My Preferences
- Update My Preferences
    - Attributes
- Get agent by email ID
- Schedule reassignment for deactivated or deleted agents
    - Attributes
- Get My Entity Preferences
    - Query Params
- Update My Entity Preferences
    - Attributes
- Agent TimeEntry
    - ATTRIBUTES
- Get an Agent Time Entry
    - Query Params
- List Agent Time Entries
    - Query Params
- Get summation of Agent Time Entries
    - Query Params
- agentAvailability
- Update Agent Availability Configuration
    - Attributes
- Get Agent Availability Configuration
- Get Current Availability
    - Query Params
- Get Online Agents
    - Query Params
- Get Offline Agents
    - Query Params
- Agent Signatures
    - ATTRIBUTES
- Get signatures of agent
- Update signatures of agent
    - Attributes
- Update customized signatures of agent
    - Attributes
- SkillTypes
- Create Skill Type
    - Attributes
- View Skill Type
- Update a Skill Type
    - Attributes
- Delete a Skill Type
- List all Skill Types
    - Query Params
- Skills
    - ATTRIBUTES
- Create skill
    - Attributes
- View skill
- Update skill
    - Attributes
- Delete skill
- List all skills
    - Query Params
- List associated automation rules
    - Query Params
- Reorder Skills in a Department
    - Attributes
- Get Skills of an Agent
    - Query Params
- Map Skills in a Department with an Agent
    - Attributes
- Get Criteria Fields for Skill in a Department
    - Query Params
- SkillConfiguration
    - ATTRIBUTES
- Get Skill Configuration
    - Query Params
- Update Skill Configuration
    - Attributes
- Teams
    - ATTRIBUTES
- Create team
    - Attributes
- Update team
    - Attributes
- Delete team
    - Attributes
- Get team
- List teams from all associated departments
- List details of team members
    - Query Params
- List associable teams
- List associated teams of agent
- List associated teams for a role
- List teams in department
- Roles
    - ATTRIBUTES
- List roles
    - Query Params
- List agents by role
- Create role
    - Attributes
- Update role
    - Attributes
- Delete role
    - Attributes
- Get role
- Get role count
    - Query Params
- Get personal role
- List roles by role IDs
    - Query Params
- Profiles
    - ATTRIBUTES
- List profiles
    - Query Params
- Get profile count
    - Query Params
- Get profile
- Clone profile
    - Attributes
- Update profile
    - Attributes
- Delete profile
    - Attributes
- Get my profile details
- Get my profile permissions
- List agents by profile
    - Query Params
- Get light agent profile
- Tickets
    - ATTRIBUTES
- Get a ticket
    - Query Params
- List all tickets
    - Query Params
- Get Archived Ticket List
    - Query Params
- List all associated tickets
    - Query Params
- Create a ticket
    - Attributes
- Update a ticket
    - Query Params
    - Attributes
- Move Tickets to trash
    - Attributes
- Delete spam tickets
    - Attributes
- Merge two tickets
    - Attributes
- Move ticket
    - Query Params
    - Attributes
- Split tickets
    - Query Params
- Bulk update tickets
    - Attributes
- Closed many tickets
    - Attributes
- Mark as read
- Mark as unread
- Mark ticket as spam
    - Attributes
- List all ticketQueueView count
    - Query Params
- List all agentsTicketsCount
    - Query Params
- Get ticket history
    - Query Params
- Get ticket resolution
- Get resolution history
    - Query Params
- Update ticket resolution
    - Attributes
- Delete ticket resolution
- Get ticket metrics
- Empty spam tickets
    - Attributes
- Execute Skill Based Assignment
- Recalculate Skills
- Suggest relevant articles for ticket
    - Query Params
- Threads
    - ATTRIBUTES
- Get a thread
    - Query Params
- Get Original Mail Content
    - Query Params
- Get Latest thread
    - Query Params
- Send For Review
- List all threads
    - Query Params
- List conversations
    - Query Params
- Send Reply via Integrated Custom Channels
- Send Email Reply
    - Query Params
    - Attributes
- Send Facebook Reply
- Send Twitter Reply
- Send Forum Reply
- Draft Email Reply
    - Query Params
    - Attributes
- Draft Facebook Reply
- Draft Forum Reply
- Update Draft
    - Attributes
- Delete attachment
- Tickets Comments
    - ATTRIBUTES
- Create ticket comment
    - Query Params
    - Attributes
- Update ticket comment
    - Attributes
- Delete ticket comment
- Get ticket comment
    - Query Params
- List all ticket comments
    - Query Params
- Get a ticket comment history
    - Query Params
- Ticket TimeEntry
    - ATTRIBUTES
- Get Ticket Time Entry
    - Query Params
- List Ticket Time Entries
    - Query Params
- Add Ticket Time Entry
    - Attributes
- Update Ticket Time Entry
    - Attributes
- Delete Ticket Time Entry
- Get summation of Ticket Time Entries
    - Query Params
- Get Ticket Time Entries by Billing Type
    - Query Params
- Ticket Timer
    - ATTRIBUTES
- Get Ticket Timer
- Performs Ticket Timer actions
    - Query Params
- Ticket Attachments
    - ATTRIBUTES
- List ticket attachments
    - Query Params
- Create Ticket attachment
    - Query Params
    - File Params
- Update Ticket attachment
    - Attributes
- Delete Ticket attachment
- Ticket Approvals
    - ATTRIBUTES
- List approvals
    - Query Params
- Get approval
- Create approval
    - Attributes
- Update approval
    - Attributes
- Ticket Followers
    - ATTRIBUTES
- Add ticket followers
    - Attributes
- Remove ticket followers
    - Attributes
- Get ticket followers
- Ticket Tags
- Search tags
    - Query Params
- List ticket tags
    - Query Params
- List tickets by tag
    - Query Params
- Associate Tag
    - Attributes
- Dissociate Tag
    - Attributes
- List tags in a ticket
- List recent tags
    - Query Params
- Update recent tags
- Replace the specified tags
    - Attributes
- Ticket Templates
    - ATTRIBUTES
- Create ticket template
    - Attributes
- Get ticket template
    - Query Params
- List ticket templates
    - Query Params
- Update ticket template
    - Attributes
- Delete ticket template
    - Attributes
- Pinned Conversations
    - ATTRIBUTES
- Create a pin on the ticket
    - Attributes
- Get pins of a ticket
    - Query Params
- Unpin a ticket's pin
    - Attributes
- Ticket Count
- Get ticket count
    - Query Params
- Get ticket count by field
    - Query Params
- Timetracking
    - ATTRIBUTES
- Create TimeTrackSettings
    - Attributes
- Update TimeTrackSettings
    - Attributes
- Get TimeTrack Settings
    - Query Params
- List history details of billing TimeTrack Settings
    - Query Params
- Active Timer
- Get Active Timer for an Agent
    - Query Params
- List active timers
    - Query Params
- List ticket timers
    - Query Params
- List task timers
    - Query Params
- Customer Feedback
- List all customer feedback
    - Query Params
- Get customer feedback count
    - Query Params
- Get the customer feedback content
- Get the customer feedback placeholder link
    - Query Params
- Dashboards
- Get created tickets count
    - Query Params
- Get on hold tickets count
    - Query Params
- Get closed tickets count
    - Query Params
- Get unresolved tickets count
    - Query Params
- List resolution times
    - Query Params
- List response times
    - Query Params
- Get total response count
    - Query Params
- Get reopened tickets count
    - Query Params
- Channels
    - ATTRIBUTES
- List configured channels
- MailReplyAddress
- Get details of a MailReplyAddress
- List MailReplyAddresses
    - Query Params
- Add MailReplyAddress
    - Attributes
- Update MailReplyAddress
    - Attributes
- Delete MailReplyAddress
- Send Verification Mail
- SupportEmailAddress
- Get details of a SupportEmailAddress
- List SupportEmailAddresses
    - Query Params
- Add SupportEmailAddress
    - Attributes
- Update SupportEmailAddress
    - Attributes
- Delete SupportEmailAddress
- SupportEmailDomain
- Update SupportEmailAddress SubDomain
    - Attributes
- Get SupportEmailAddress SubDomain
- MailConfigurations
- List department-level MailConfigurations
- List organization-level MailConfigurations
- Update department-level MailConfigurations
    - Attributes
- Update organization-level MailConfigurations
    - Attributes
- EmailTemplates
- Add Template
    - Attributes
- View Template
- Update Template
    - Attributes
- Delete Template
- Listing Templates
    - Query Params
- Rendering a Template
    - Query Params
    - Attributes
- Fetching placeholders
    - Query Params
- Cloning a Email Template Attachments
- TemplateFolders
- Adding a Template Folder
    - Attributes
- Getting a single Template Folder
- Updating a Template Folder
    - Attributes
- Delete Template Folder
- Listing Template Folders
    - Query Params
- IM Channel
    - ATTRIBUTES
- List Channels
    - Query Params
- Get a Channel
    - Query Params
- Initiate Session
    - Attributes
- Start a Facebook Messenger Session
    - Query Params
    - File Params
    - Attributes
- IM Template Message
    - ATTRIBUTES
- List Template Message
    - Query Params
- Get a Template Message
- Get applied Canned Message
    - Query Params
- IM Session
    - ATTRIBUTES
- List Sessions
    - Query Params
- Get a session
- Update an IM session
    - Attributes
- IM Metrics
- Get Agents Metrics
    - Query Params
- Get Session Metrics
    - Query Params
- HelpCenter
- List help centers
    - Query Params
- Get details of help center
- Update Helpcenter sitemaps
- Users
    - ATTRIBUTES
- List help center users
    - Query Params
- Get details of user
    - Query Params
- Update details of user
    - Query Params
    - Attributes
- Anonymize user
    - Attributes
- List user groups
    - Query Params
- Add user to groups
    - Query Params
    - Attributes
- Remove user from groups
    - Query Params
    - Attributes
- List labels of user
    - Query Params
- Assign labels to user
    - Query Params
    - Attributes
- Remove labels from user
    - Query Params
    - Attributes
- List User badges
    - Query Params
- Add Badges to a user
    - Attributes
- Remove Badges from user
    - Attributes
- Labels
- Create label
    - Attributes
- Update label
    - Attributes
- Get details of label
- List labels
    - Query Params
- Delete label
- Delete label by labelIds
    - Query Params
- Assign label to users
    - Attributes
- Remove users under a label
    - Attributes
- List users under a label
    - Query Params
- Groups
- Create user groups
    - Attributes
- Update group
    - Attributes
- Get details of group
- List groups
    - Query Params
- Delete group
- Add users to group
    - Attributes
- Remove users from group
    - Attributes
- List users in a group
    - Query Params
- Community
- Like topic
- Unlike topic
- Follow topic
- Unfollow topic
- Lock topic
- Unlock topic
- Moderate topic
- Unmoderate topic
- Trash topic
- Move topic
    - Attributes
- Associate tags to topic
    - Attributes
- Dissociate tags from topic
    - Attributes
- List topic followers
    - Query Params
- List topic participants
    - Query Params
- List topic voters
    - Query Params
- List forum topics
    - Query Params
- Get topic
    - Query Params
- Get topic by permalink
    - Query Params
- Add topic
    - Attributes
- Update topic
    - Attributes
- Add comment
    - Attributes
- Add reply
    - Attributes
- Update comment
    - Attributes
- Update reply
    - Attributes
- List topic comments
    - Query Params
- Get topic comment
- Trash comment
- Trash reply
- Add attachment
    - File Params
    - Attributes
- Get unassociated attachment
- Get topic attachment
- Get comment attachment
- Get reply attachment
- Report topic as spam
    - Attributes
- Report multiple topics as spam
    - Attributes
- Report topic comment as spam
    - Attributes
- Report multiple comments as spam
    - Attributes
- Lock category or forum
- Enable category or forum
- Disable category or forum
- Follow a category or forum
- Unfollow a category or forum
- Delete forum
- Sort categories
    - Attributes
- Sort forums
    - Attributes
- Get category or forum
    - Query Params
- Get category or forum by permalink
    - Query Params
- Add forum
    - Attributes
- List categories
    - Query Params
- Update category or forum
    - Attributes
- Get category logo
- List followers of category or forum
    - Query Params
- Get topic types
- Update topic type preferences
    - Attributes
- Disable topic type
    - Attributes
- Get community preferences
- Set community preferences
    - Attributes
- Update user status in community
    - Attributes
- Follow user
- Unfollow user
- Approve topics
    - Attributes
- Restore trashed topics
    - Attributes
- Trash unmoderated topics
    - Attributes
- Permanently delete topics
    - Attributes
- Unmoderate topics
    - Attributes
- Approve comments
    - Attributes
- Restore trashed comments
    - Attributes
- Trash unmoderated comments
    - Attributes
- Permanently delete comments
    - Attributes
- List moderated users
    - Query Params
- Unmoderate users
    - Attributes
- List followers of user
    - Query Params
- Get user details
    - Query Params
- List topics by user
    - Query Params
- List comments by user
    - Query Params
- List topics pending moderation
    - Query Params
- List comments pending moderation
    - Query Params
- Draft topic
    - Attributes
- Update Drafted Topic
    - Attributes
- Publish topic draft
    - Attributes
- Delete topic draft
- Get moderation stats
    - Query Params
- List moderated topics
    - Query Params
- Check Permalink Availability
    - Query Params
- Get Topic Permalinks
- Update Topic Permalinks
    - Attributes
- Topic voters trend
    - Query Params
- List all Drafted Topics
    - Query Params
- Get Topics Views Count
    - Query Params
- Get Comments Views Count
    - Query Params
- Badgification
- List badges
    - Query Params
- Add badge
    - Attributes
- Update badge
    - Attributes
- Delete badge
- List levels
    - Query Params
- Add level
    - Attributes
- Update level
    - Attributes
- Delete level
- List creditworthy activities
    - Query Params
- Add creditworthy activity
    - Attributes
- Update creditworthy activity
    - Attributes
- Delete creditworthy activity
- List credit holders
    - Query Params
- Add credit holders
    - Attributes
- Remove credit holders
    - Attributes
- List badge holders
    - Query Params
- Add badge holders
    - Attributes
- Remove badge holders
    - Attributes
- List available icons
- Contracts
    - ATTRIBUTES
- Get a contract
- List all contracts
    - Query Params
- Create a contract
    - Attributes
- Update a contract
    - Attributes
- Delete contracts
    - Attributes
- Update many contracts
    - Attributes
- Contracts Comments
    - ATTRIBUTES
- Create a contract comment
    - Attributes
- Update a contract comment
    - Attributes
- Delete a contract comment
- Get a contract comment
    - Query Params
- List all contract comment
    - Query Params
- SupportPlan
- Create Support Plan
    - Attributes
- Get Support Plan Details
- Update Support Plan
    - Attributes
- List all Support Plans
    - Query Params
- Delete Support Plan
- Blueprints
    - ATTRIBUTES
- Get Blueprint Details
- List all blueprints in a department
    - Query Params
- Create Blueprint
    - Attributes
- Update a blueprint
    - Attributes
- Delete Blueprint
- Reorder blueprints
    - Query Params
    - Attributes
- Get Applied Blueprint details of ticket for an user
    - Query Params
- Get During transition form
- Revoke Blueprint at Entity Level
- Revoke Blueprint from Blueprint Level
- Validate transition field updates
    - Attributes
- Perform transition
    - Attributes
- Delete the during actions transition draft
- Save the during actions transition draft
    - Attributes
- Get attachment of a transition draft
    - Query Params
- Delete attachment of a transition draft
- Generic Actions
    - ATTRIBUTES
- Execute Action
    - Attributes
- AutomationFeatureCount
- Get Automation Feature Count
    - Query Params
- RoutingPreference
    - ATTRIBUTES
- Get Routing Preferences
    - Query Params
- Update Routing Preferences
    - Attributes
- Search
- Search across modules
    - Query Params
- Search Tickets
    - Query Params
- Search Accounts
    - Query Params
- Search Contacts
    - Query Params
- Search Articles
    - Query Params
- Search Tasks
    - Query Params
- Search Calls
    - Query Params
- Search Events
    - Query Params
- Search Products
    - Query Params
- Search Activities
    - Query Params
- Search  Records
    - Query Params
- Views
- List Views
    - Query Params
- Add Star View
    - Query Params
- Remove Star View
    - Query Params
- List Starred Views
    - Query Params
- Starred Views Reorder
    - Query Params
    - Attributes
- Get Last Accessed View
    - Query Params
- Update Last Accessed View
    - Query Params
- Accounts
    - ATTRIBUTES
- Get Account
    - Query Params
- List accounts
    - Query Params
- Create Account
    - Attributes
- Update Account
    - Attributes
- Delete Accounts
    - Attributes
- Get contract
    - Query Params
- List all contracts count
    - Query Params
- List all accounts count
    - Query Params
- List Associated contacts
    - Query Params
- List tickets by account
    - Query Params
- List products by account
    - Query Params
- Merge Accounts
    - Attributes
- Associate products with an account
    - Attributes
- Update many accounts
    - Attributes
- Get account history
    - Query Params
- Get account statistics
    - Query Params
- List account SLAs
    - Query Params
- Associate or dissociate SLA from account
    - Attributes
- Accounts Comments
    - ATTRIBUTES
- Create an account comment
    - Attributes
- Update an account comment
    - Attributes
- Delete an account comment
- Get an account comment
    - Query Params
- List all account comments
    - Query Params
- Accounts Attachments
    - ATTRIBUTES
- List Account attachments
    - Query Params
- Create Account attachment
    - File Params
- Delete Account attachment
- Account Deduplication
- List duplicate accounts
    - Query Params
- List details of duplicate accounts
    - Query Params
- Get Default Field Name
- Set default field for account deduplication
    - Attributes
- Account Followers
    - ATTRIBUTES
- Add account followers
    - Attributes
- Remove account followers
    - Attributes
- Get account followers
    - Query Params
- Account TimeEntry
    - ATTRIBUTES
- List Account Time Entries
    - Query Params
- Get summation of Account Time Entries
    - Query Params
- Contacts
    - ATTRIBUTES
- Get Contact
    - Query Params
- List contacts
    - Query Params
- Create Contact
    - Attributes
- Update a contact
    - Attributes
- Delete Contacts
    - Attributes
- Delete spam contacts
    - Attributes
- Get Contact Profiles
    - Query Params
- Update many contacts
    - Attributes
- List Contacts By Ids
    - Query Params
- List tickets by contact
    - Query Params
- List products by contact
    - Query Params
- Get contacts count
    - Query Params
- Get contact statistics
    - Query Params
- Merge Contacts
    - Attributes
- Mark contact as spam
    - Attributes
- Associate products with a contact
    - Attributes
- Get contact history
    - Query Params
- Invite multiple contacts to help center
    - Attributes
- Invite contact to help center
    - Attributes
- Delete contact photo
- Get status of contact in help centers
    - Query Params
- List accounts of contact
    - Query Params
- Associate accounts with contact
    - Attributes
- Dissociate accounts from contact
    - Attributes
- Dissociate account from contact
    - Attributes
- Approve contact for help center
    - Attributes
- Reject contact for help center
    - Attributes
- Contacts Comments
    - ATTRIBUTES
- Create a contact comment
    - Attributes
- Update a contact comment
    - Attributes
- Delete a contact comment
- Get a contact comment
    - Query Params
- List all contact comments
    - Query Params
- Contacts Attachments
    - ATTRIBUTES
- List Contact Attachments
    - Query Params
- Create Contact Attachment
    - File Params
- Delete Contact attachment
- Contact Deduplication
- List duplicate contacts
    - Query Params
- List details of duplicate contacts
    - Query Params
- Get name of default field
- Set default field for contact deduplication
    - Attributes
- Contact Followers
    - ATTRIBUTES
- Add contact followers
    - Attributes
- Remove contact followers
    - Attributes
- Get contact followers
    - Query Params
- Contact TimeEntry
    - ATTRIBUTES
- List Contact Time Entries
    - Query Params
- Get summation of Contact Time Entries
    - Query Params
- Account Contact Mapping
- Update association info
    - Attributes
- Activities
- List ticket activities
    - Query Params
- Delete spam activities
    - Attributes
- Calls
    - ATTRIBUTES
- Get call
    - Query Params
- List calls
    - Query Params
- Create call
    - Attributes
- Update call
    - Attributes
- List calls by ticket
    - Query Params
- Delete calls
    - Attributes
- Delete spam calls
    - Attributes
- Clear live call mapping from an activity
- Update many calls
    - Attributes
- Empty spam calls
    - Attributes
- Calls Comments
    - ATTRIBUTES
- Create a call comment
    - Attributes
- Update a call comment
    - Attributes
- Delete a call comment
- Get a call comment
    - Query Params
- List all call comments
    - Query Params
- Events
    - ATTRIBUTES
- Get event
    - Query Params
- List events
    - Query Params
- Create event
    - Attributes
- Update event
    - Attributes
- List events by ticket
    - Query Params
- Delete events
    - Attributes
- Delete spam events
    - Attributes
- Update many events
    - Attributes
- Empty spam events
    - Attributes
- Events Comments
    - ATTRIBUTES
- Create a event comment
    - Attributes
- Update a event comment
    - Attributes
- Delete a event comment
- Get a event comment
    - Query Params
- List all event comments
    - Query Params
- Tasks
    - ATTRIBUTES
- Get task
    - Query Params
- List tasks
    - Query Params
- Create task
    - Attributes
- Update task
    - Attributes
- Delete tasks
    - Attributes
- Delete spam tasks
    - Attributes
- List tasks by ticket
    - Query Params
- List all tasks count
    - Query Params
- Update many tasks
    - Attributes
- Empty spam tasks
    - Attributes
- Tasks Comments
    - ATTRIBUTES
- Create a task comment
    - Attributes
- Update a task comment
    - Attributes
- Delete a task comment
- Get a task comment
    - Query Params
- List all task comments
    - Query Params
- Tasks Attachments
    - ATTRIBUTES
- List Task attachments
    - Query Params
- Create Task attachment
    - File Params
- Delete Task attachment
- Task TimeEntry
    - ATTRIBUTES
- Get a Task Time Entry
    - Query Params
- List Task Time Entries
    - Query Params
- Add a Task Time Entry
    - Attributes
- Update a Task Time Entry
    - Attributes
- Delete a Task Time Entry
- Get summation of Task Time Entries
    - Query Params
- Task Timer
    - ATTRIBUTES
- Get Task Timer
- Performs Task Timer actions
    - Query Params
- KBCategory
    - ATTRIBUTES
- Create root category
    - Attributes
- Upload logo image
    - File Params
- Create a section
    - Attributes
- Update a section
    - Attributes
- Get a section
    - Query Params
- Get root category
    - Query Params
- Get a category tree
    - Query Params
- Get a category tree by permalink
    - Query Params
- List root categories
    - Query Params
- Get review owners
    - Query Params
- Add review owner
    - Attributes
- Remove review owner
    - Attributes
- Add moderators
    - Attributes
- Remove moderators
    - Attributes
- Add a permalink to a root catgeory
    - Attributes
- Remove a permalink of a root category
    - Attributes
- Articles
    - ATTRIBUTES
- List articles
    - Query Params
- Get article
    - Query Params
- Create an article
    - Attributes
- Update an article
    - Query Params
    - Attributes
- Validate permalink
    - Attributes
- Get article history
    - Query Params
- Upload attachments
    - Query Params
    - File Params
- Move articles to trash
    - Attributes
- Preview article
    - Attributes
- Get article count
    - Query Params
- Map articles to tickets
    - Attributes
- Get articles for manual sorting
- Update article position
    - Attributes
- Add translation
    - Attributes
- Edit translation
    - Query Params
    - Attributes
- Get translations of an article
    - Query Params
- Get article translation
    - Query Params
- Get article translation by permalink
    - Query Params
- Search Tags
    - Query Params
- Search translations
    - Query Params
- Get attachments
    - Query Params
- Attach files to translation
    - Attributes
- Upload and associate attachments
    - Query Params
    - File Params
- Dissociate attachments from translation
    - Attributes
- Like translation
- Dislike translation
- Get article statistics
- Get permalinks of translation
- Update permalink of translation
    - Attributes
- Remove redirection permalink from translation
    - Attributes
- Trash an article translation
- Download article translation attachment
    - Query Params
- Article Feedback
- List feedback comments on article translation
    - Query Params
- Get details of feedback comment
    - Query Params
- List feedback comments
    - Query Params
- Delete feedback comment
- Convert feedback comment into ticket
    - Attributes
- Articles Comments
    - ATTRIBUTES
- Create a translation comment
    - Attributes
- Update a translation comment
    - Attributes
- Delete a translation comment
- Get a article translation comment
- List all translation comments
    - Query Params
- Entity Followers
    - ATTRIBUTES
- Get Entity followers count
    - Query Params
- Get Entity followers details
    - Query Params
- Recycle Bin
    - ATTRIBUTES
- List deleted resources
    - Query Params
- Restore deleted resources
    - Attributes
- Restore all resources from Recycle Bin
- Delete resources from Recycle Bin
    - Attributes
- Delete all resources from Recycle Bin
- Finance
- Update estimate status
    - Attributes
- List invoices
    - Query Params
- Update invoice status
    - Attributes
- MarkAllInvoicesSent
    - Attributes
- List estimates
    - Query Params
- Get tickets for invoices
- BugTracker
    - ATTRIBUTES
- Get Linked Tickets by Bug Id
- Jira
- Get Linked Tickets by Jira Issue Id
    - Query Params
- Display Entity
- Auto Display an Entity
- Notification
    - ATTRIBUTES
- List email delivery failure alerts
    - Query Params
- Clear email delivery failure alerts
    - Query Params
- Get my pending approvals
    - Query Params
- Subject Access Requests
- List subject access requests
    - Query Params
- Get subject access request
    - Query Params
- List resources related to subject
    - Attributes
- Get count of resources related to request
    - Attributes
- Export all subject data from Zoho Desk
    - Attributes
- Export specific resources
    - Attributes
- Get fields and conditions
    - Query Params
- Erase all subject data from Zoho Desk
    - Attributes
- Erase specific resources
    - Attributes
- Uploads
    - ATTRIBUTES
- Upload file
    - Query Params
    - File Params
- Imports
    - ATTRIBUTES
- Get imports
- Post imports
    - Attributes
- Get import Mappings
    - Attributes
- BulkExport
    - ATTRIBUTES
- File Structure
    - Structure of the exported file
- BulkExport
    - ATTRIBUTES
- GetExportDetails
- InitiateModuleExports
    - Attributes
- Download Export File
    - Query Params
- Limitations
