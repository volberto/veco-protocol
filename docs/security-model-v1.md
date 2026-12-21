# V.eco Security Model — v1

**Status:** Draft security baseline. A deployment MUST document any deviation.

## 1. Trust boundaries

V.eco separates the Core/API, MQTT broker, Manager UI, device agents and optional integrations. Home Assistant is not a trust anchor and is not required for authentication or authorization.

A device is untrusted until enrollment completes. A successful MQTT connection alone MUST NOT grant access to Manager or Core APIs.

## 2. Enrollment

1. An administrator creates a short-lived enrollment invitation scoped to one installation and a limited set of capabilities/platforms.
2. The invitation is represented by a high-entropy, single-use token or QR code containing an HTTPS enrollment URL and opaque token. It MUST NOT contain a permanent device credential.
3. The agent exchanges the invitation over TLS and submits its public device metadata.
4. The Core validates expiry, scope and single-use status, then creates a stable device identity and individual credentials.
5. The agent stores its credential using the platform secure storage available (Android Keystore, OS credential store, or protected file with restrictive permissions).
6. The invitation is invalidated after successful use. Administrators can revoke the device credential at any time.

Enrollment tokens SHOULD expire within 10 minutes and MUST be single-use. They MUST be redacted from logs and analytics.

## 3. Authentication

- Every device MUST have a unique credential.
- API access MUST use authenticated TLS.
- MQTT credentials MUST be unique per device and revocable.
- Secrets MUST NOT be committed to source control, included in QR payloads after enrollment, or written to application logs.
- Passwords, if supported for human accounts, MUST be stored using a modern password hashing algorithm such as Argon2id.

## 4. Authorization

Authorization MUST be enforced by the Core and broker ACLs, not merely by the Manager UI.

- Device: publish only its own availability/state/capabilities/telemetry/events/command-results topics; subscribe only to its own commands topic.
- Manager/API: access is scoped by installation membership and role.
- Integrations: receive only the minimum scopes needed for their operation.
- Commands MUST be checked against the target device's currently declared capability and action allowlist.
- A device MUST reject unknown actions and commands past `expires_at`.

## 5. Command safety

Commands MUST include a unique `command_id`, target one device, and have an expiry. State-changing commands SHOULD include an idempotency key. The Core SHOULD record issuer, target, action, creation time, expiry and outcome in an audit trail.

A command result MUST distinguish accepted/running from a terminal outcome. A timeout is not proof that the command did not execute; callers SHOULD query the command record before retrying.

## 6. Transport and content

- TLS MUST be used for network traffic outside a trusted local process boundary.
- MQTT MUST NOT be exposed publicly without authenticated TLS and strict ACLs.
- ADB, debug ports, device-control endpoints and raw camera streams MUST NOT be exposed directly to the Internet.
- Media and file URLs MUST be authenticated, short-lived where practical, and scoped to the intended device/user.
- Implementations SHOULD validate content type, size and checksum for uploaded/downloaded files.

## 7. Operations

- Administrators MUST be able to revoke a device credential and disable a device.
- Security-sensitive actions SHOULD be audited.
- Logs MUST avoid tokens, passwords, private media URLs and personal content.
- Backups containing credentials or personal data MUST be encrypted and access-controlled.
- Updates SHOULD be signed and agents SHOULD verify signatures before installation.
- Rate limits SHOULD protect enrollment, authentication and command endpoints.

## 8. Threats not solved by the protocol

The protocol does not by itself secure a compromised operating system, malicious administrator, insecure broker configuration, vulnerable third-party integration or physically compromised device. Deployments remain responsible for patching, network segmentation, backups and key management.
