# V.eco Enrollment API — v1 draft

**Status:** Draft contract for Core implementation.

## 1. Create invitation

`POST /api/v1/installations/{installation_id}/enrollment-invitations`

Requires an authenticated administrator with device-enrollment permission.

Example request:

```json
{
  "expires_in_seconds": 600,
  "max_uses": 1,
  "platforms": ["android"],
  "allowed_capabilities": ["device.info", "media.player"]
}
```

The server returns an opaque invitation URL and a QR-compatible value. The raw token is shown only at creation time and MUST NOT be persisted in plaintext or logged.

Example response:

```json
{
  "invitation_id": "b9a7d5ef-14d4-4c0f-b5c2-6f9a9b8e40a1",
  "enrollment_url": "https://core.example.test/enroll#token=ONE_TIME_SECRET",
  "expires_at": "2026-12-20T22:20:00Z",
  "max_uses": 1
}
```

The example domain and token are placeholders, not usable credentials.

## 2. Redeem invitation

`POST /api/v1/enrollment/redeem`

No existing device credential is required. TLS is mandatory.

Example request:

```json
{
  "token": "ONE_TIME_SECRET",
  "device": {
    "device_name": "Living room tablet",
    "platform": "android",
    "platform_version": "13",
    "agent_version": "0.1.0",
    "public_key": "BASE64_ENCODED_PUBLIC_KEY"
  }
}
```

The agent SHOULD generate its key pair locally and submit only the public key. The private key MUST remain on the device.

Example response:

```json
{
  "installation_id": "8e4d9d5e-2e42-4f76-a9bd-5cba1c2a9e10",
  "device_id": "f8ab43e2-7e85-4a14-bc22-1d1b7f35e310",
  "credential_id": "cred_01JEVCO000000000000000001",
  "mqtt": {
    "host": "mqtt.example.test",
    "port": 8883,
    "tls": true,
    "username": "device-scoped-username",
    "password": "ONE_TIME_RETURNED_SECRET"
  },
  "issued_at": "2026-12-20T22:10:00Z"
}
```

The response illustrates the contract only. Production implementations SHOULD prefer certificate/public-key-based authentication or a secure broker credential exchange. If a password is returned, it MUST be displayed once, stored only in OS secure storage, and never logged.

## 3. Invitation errors

| HTTP | Code | Meaning |
|---:|---|---|
| 400 | invalid_request | malformed request |
| 401 | unauthorized | missing/invalid human authentication |
| 403 | forbidden | user lacks enrollment permission |
| 404 | invitation_not_found | unknown invitation |
| 410 | invitation_expired | expired or exhausted invitation |
| 409 | invitation_already_used | single-use invitation was redeemed |
| 429 | rate_limited | enrollment throttled |

Responses SHOULD use a consistent JSON error shape with a stable machine-readable code and a safe human-readable message.

## 4. Security and lifecycle

- Tokens MUST have at least 128 bits of cryptographic entropy.
- Store only a cryptographic hash of the token.
- Compare token hashes in constant time where applicable.
- Enforce expiry and max_uses atomically in a database transaction.
- Rate-limit redemption by source and invitation.
- Bind the new device to the installation and allowed platform/capability scope.
- A redeemed invitation MUST NOT be reusable.
- Device credentials MUST be independently revocable.
- Never put permanent MQTT credentials in QR codes.

## 5. Open implementation decisions

The first Core implementation should choose one broker credential strategy and document it. The API shape above intentionally keeps broker provisioning behind the Core so it can evolve without changing the device enrollment UX.
