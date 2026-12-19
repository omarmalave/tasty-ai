## ADDED Requirements
### Requirement: Hybrid retrieval
The catalog SHALL preserve required terms, time and dietary constraints when using Qdrant.
#### Scenario: Constrained search
- **WHEN** the remote vector scores disagree with a required filter
- **THEN** only eligible SQLite records can be returned
#### Scenario: Similar meals
- **WHEN** a diner asks for similar recipes
- **THEN** the source ID is excluded from the results
#### Scenario: Offline operation
- **WHEN** the collection is unavailable or unconfigured
- **THEN** the local ranking remains available
### Requirement: Catalog import
The importer SHALL use stable source IDs and keep write credentials out of the hosted service.
#### Scenario: Repeated import
- **WHEN** an uploaded batch is repeated
- **THEN** the point count does not increase
