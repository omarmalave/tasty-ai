## ADDED Requirements

### Requirement: Guard preview traffic
The preview SHALL require credentials before serving recipes and deny metered actions on ephemeral storage.

#### Scenario: No secret
- **WHEN** preview startup lacks a valid secret or host
- **THEN** fail before binding a socket

#### Scenario: Unauthenticated request
- **WHEN** a request lacks valid credentials
- **THEN** expose only health and protect UI and chat

#### Scenario: Valid session
- **WHEN** authenticated users submit same-origin chat requests
- **THEN** allow local retrieval while rejecting cross-origin requests and provider operations
