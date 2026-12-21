# V.eco MQTT Topics — v1

**Status:** Draft. This document is normative for topic layout in Protocol v1.

## 1. Namespace

All topics MUST use this shape:

`veco/v1/{installation_id}/devices/{device_id}/{channel}`

Identifiers MUST be URL-safe path segments: lowercase ASCII letters, digits, hyphen and underscore. A client MUST NOT publish outside the installation and device scope granted to its credential.

## 2. Channels

| Channel | Direction | QoS | Retained | Purpose |
|---|---|---:|---|---|
| `availability` | device → Core | 1 | yes | online/offline presence; use a Last Will for offline |
| `state` | device → Core | 1 | yes | latest reported state snapshot |
| `capabilities` | device → Core | 1 | yes | supported capability identifiers and versions |
| `telemetry` | device → Core | 0 or 1 | no | measurements; high-frequency data may use QoS 0 |
| `events` | device → Core | 1 | no | discrete event stream |
| `commands` | Core → device | 1 | no | requested action |
| `command-results` | device → Core | 1 | no | command lifecycle and final result |

QoS is a delivery setting, not an exactly-once guarantee. Consumers MUST deduplicate messages by `message_id`; command handlers MUST additionally deduplicate by `command_id`.

## 3. Example topics

```text
veco/v1/inst_demo/devices/android_living_room/availability
veco/v1/inst_demo/devices/android_living_room/state
veco/v1/inst_demo/devices/android_living_room/capabilities
veco/v1/inst_demo/devices/android_living_room/telemetry
veco/v1/inst_demo/devices/android_living_room/events
veco/v1/inst_demo/devices/android_living_room/commands
veco/v1/inst_demo/devices/android_living_room/command-results
```

## 4. Connection behavior

- Devices MUST connect using TLS when the broker is reachable over a network.
- Each device MUST use its own credential; shared fleet credentials are forbidden.
- The device MUST publish retained `availability` with status `online` after connecting.
- The device MUST configure a retained Last Will on its availability topic with status `offline`.
- The Core MUST subscribe only to authorized installation/device namespaces.
- A device MUST subscribe only to its own `commands` topic.
- A device MUST NOT subscribe to wildcard topics that expose other devices' commands.

## 5. Message envelope

Every channel payload MUST be a Protocol v1 envelope. The envelope's `type` MUST match the channel:

| Channel | Envelope type |
|---|---|
| availability | availability |
| state | state |
| capabilities | capabilities |
| telemetry | telemetry |
| events | event |
| commands | command |
| command-results | command_result |

Timestamps MUST be RFC 3339 date-time strings in UTC. Receivers SHOULD reject messages whose timestamps are implausibly far in the future and MUST enforce command expiry using `expires_at`.

## 6. Ordering and replay

MQTT ordering is scoped to a connection and topic and MUST NOT be treated as a global event order. Consumers SHOULD use the envelope timestamp and an application-level sequence where strict ordering matters. Retained messages represent the latest snapshot, not an event history.

## 7. Payload size

Implementations SHOULD keep control messages below 64 KiB. Large media, camera frames, recordings and files MUST use authenticated HTTP(S) transfer or a dedicated streaming transport; they MUST NOT be embedded in MQTT payloads.
