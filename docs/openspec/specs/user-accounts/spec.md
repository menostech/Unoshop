# user-accounts Specification

## Purpose
TBD - created by archiving change mall-commerce. Update Purpose after archive.
## Requirements
### Requirement: User registration and authentication
The system SHALL support user registration and login with JWT tokens, and SHALL return the user's role with the authenticated profile.

#### Scenario: User registers
- **WHEN** a visitor registers with a unique email and password
- **THEN** the system creates a user with role customer and returns a session token

#### Scenario: User logs in
- **WHEN** a registered user logs in with correct credentials
- **THEN** the system returns a JWT and the user profile

#### Scenario: Wrong credentials rejected
- **WHEN** login credentials are incorrect
- **THEN** the system returns 401 and no token

### Requirement: Admin role enforcement
The system SHALL restrict admin endpoints (product management, order management, user management) to users with the admin role.

#### Scenario: Admin accesses admin endpoints
- **WHEN** an admin user calls an admin endpoint
- **THEN** the request succeeds

#### Scenario: Customer blocked from admin endpoints
- **WHEN** a customer user calls an admin endpoint
- **THEN** the system returns 403

