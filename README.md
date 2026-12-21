# V.eco Protocol

**The open communication contract for the V.eco Connected Device Ecosystem.**

V.eco is an open-source, modular platform for discovering, managing, observing and controlling devices across Android, Windows, Linux and Home Assistant. The protocol is designed to work with or without Home Assistant.

This repository defines the interoperable contracts shared by V.eco Core and device agents. It is implementation-neutral: agents written in Kotlin, Python, .NET or other languages should be able to implement the same protocol.

> **Status:** early design / pre-release. Protocol v1 is a working draft, not yet a stable compatibility promise.

## Design goals

- **Standalone first:** Home Assistant is an integration, not a runtime dependency.
- **Stable identity:** each enrolled installation and device receives a stable identifier and individual credentials.
- **Capability-driven:** agents declare supported features; the Core does not assume every device supports every feature.
- **Event-oriented:** state changes and telemetry are events; commands have explicit identifiers and results.
- **Secure by default:** per-device credentials, scoped authorization, TLS, revocation and auditability.
- **Transport separation:** MQTT carries control and event messages; HTTPS handles enrollment, metadata and media/file transfer.
- **Versioned contracts:** schemas and compatibility rules are explicit.
- **Extensible:** optional capabilities can evolve without breaking basic connectivity.

## Protocol overview

The v1 draft uses MQTT for device presence, state, capabilities, telemetry, commands, results and events; HTTPS for enrollment, API operations and media/file transfer; JSON payloads; and JSON Schema for validation. Timestamps use UTC RFC 3339 format.

Default MQTT topic layout:

```text
veco/v1/{installation_id}/devices/{device_id}/availability
veco/v1/{installation_id}/devices/{device_id}/state
veco/v1/{installation_id}/devices/{device_id}/capabilities
veco/v1/{installation_id}/devices/{device_id}/telemetry
veco/v1/{installation_id}/devices/{device_id}/events
veco/v1/{installation_id}/devices/{device_id}/commands
veco/v1/{installation_id}/devices/{device_id}/command-results
```

See [docs/protocol-v1.md](docs/protocol-v1.md) for the detailed draft and [schemas/v1/envelope.schema.json](schemas/v1/envelope.schema.json) for the common message-envelope schema.

## Planned ecosystem repositories

| Repository | Responsibility |
|---|---|
| `veco-protocol` | Protocol specification, schemas and interoperability examples |
| `veco-core` | API, enrollment, identity, authorization, device registry and orchestration |
| `veco-manager` | Web administration interface (Vue 3) |
| `veco-android` | Native Android agent (Kotlin) |
| `veco-windows` | Windows agent |
| `veco-linux` | Linux agent |
| `veco-homeassistant` | Home Assistant integration |
| `veco-documentation` | User, operator and contributor documentation |

## Security principles

1. Do not use a shared password or broker credential for all devices.
2. Do not expose MQTT, ADB or device-control endpoints directly to the public Internet.
3. Require TLS outside isolated development environments.
4. Authorize every command against device identity and declared capabilities.
5. Include command IDs and expiry times to prevent stale or ambiguous execution.
6. Support credential rotation, device revocation and auditable administrative actions.
7. Treat device-reported names, metadata and payloads as untrusted input.

## Contributing

Until v1 is declared stable, open an issue before proposing a breaking contract change. Include examples and compatibility impact, and update documentation and schemas together. The protocol document is currently a draft; implementations must not claim stable v1 conformance yet.

## License

MIT. See [LICENSE](LICENSE).
