# V.eco Core — Architecture Decision

**Status:** Accepted baseline for the first implementation  
**Target:** V.eco Core 0.1.x

## 1. Responsibility

V.eco Core is the standalone control plane. It owns installation and device identity, enrollment, credentials, capability registry, command lifecycle, audit records and integration APIs. Home Assistant is an optional adapter and MUST NOT be required for Core startup or normal operation.

## 2. Initial deployment shape

Start as a modular monolith to keep deployment and operations modest:

- **API:** FastAPI, Python 3.12+, REST endpoints and OpenAPI.
- **Persistence:** PostgreSQL; SQLAlchemy 2 and Alembic migrations.
- **Broker:** MQTT 5-compatible broker (Mosquitto supported).
- **MQTT adapter:** isolated module translating broker messages into application services.
- **Background worker:** initial process can run with the API deployment; split into a worker when throughput requires it.
- **Manager:** separate Vue 3 application consuming the REST API and WebSocket/SSE updates.

The first release should be runnable with Docker Compose on a single Linux host.

## 3. Logical modules

| Module | Owns |
|---|---|
| identity | installations, users, roles and device identities |
| enrollment | invitations, QR enrollment, expiry and one-time redemption |
| credentials | issuance, rotation, revocation and credential metadata |
| devices | device records, platform metadata and lifecycle |
| capabilities | capability declarations and versions |
| messaging | MQTT connection, topic mapping and envelope validation |
| commands | authorization, dispatch, expiry, deduplication and results |
| audit | security-sensitive actions and command history |
| integrations | adapters such as Home Assistant |

Modules communicate through application services and explicit interfaces. MQTT callbacks MUST NOT contain business rules or access database models directly.

## 4. Runtime boundaries

- REST is the control-plane API for Manager, enrollment and integrations.
- MQTT carries device presence, state, capability announcements, telemetry, events and commands.
- WebSocket or Server-Sent Events may stream Core changes to Manager; they are not a replacement for MQTT device transport.
- Large files, media and camera streams use authenticated HTTP(S) or dedicated streaming services, never MQTT payloads.

## 5. Data model baseline

The initial relational model should include:

- installations
- users
- installation_memberships
- devices
- device_credentials (store hashes/metadata, never plaintext secrets)
- enrollment_invitations (store token hashes)
- device_capabilities
- commands
- command_results
- audit_events

All tenant-owned records MUST include installation scope. Foreign keys and authorization checks MUST prevent cross-installation access.

## 6. Reliability

- MQTT messages are validated before persistence or dispatch.
- Consumers deduplicate by message_id; command execution deduplicates by command_id.
- Command expiry is enforced by Core and again by the agent.
- A command timeout is recorded as unknown/expired according to observed state; it MUST NOT be reported as successful.
- Database transactions own durable state transitions; MQTT publication occurs through an outbox or equivalent retryable mechanism.
- Liveness and readiness endpoints expose service health without leaking secrets.

## 7. Security baseline

Implement the requirements in [Security Model v1](security-model-v1.md). In particular, use per-device credentials and broker ACLs. Never ship a shared MQTT username/password in agents.

## 8. First implementation milestones

1. Application configuration and health endpoints.
2. Database connection and initial migrations.
3. Installation and device models/repositories.
4. Enrollment invitation creation and redemption.
5. Per-device credential issuance and revocation.
6. MQTT adapter and device presence ingestion.
7. Capability registration and command dispatch.
8. Integration tests using a disposable PostgreSQL database and MQTT broker.

## 9. Explicit non-goals for 0.1

- Microservices or Kubernetes.
- Public cloud dependency.
- Full remote desktop.
- Continuous microphone capture.
- Media transcoding or camera recording.
- Mandatory Home Assistant installation.

These features belong in later modules after the secure device lifecycle is reliable.
