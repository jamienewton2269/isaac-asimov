# Concord protocol — draft 0.1

Status: proposed, not production-ready. The charter and stewardship principle govern this specification.

## Roles and contracts
Consumers address capabilities, not product names. Each contract defines a stable role identifier, major version, input/output schemas, semantics, authorization and failure behavior. Providers advertise supported versions; discovery is not authorization. Multiple providers may coexist. Exclusive authority requires an independently enforced fencing mechanism; no automatic takeover until that mechanism is validated.

## Envelope
Use CloudEvents 1.0 JSON structured messages as the initial candidate. Required attributes: specversion, id, source, type, time, datacontenttype, data. The source must match authenticated publisher permissions. Message types include a major contract version. Deduplicate by source and id; durable consumers must atomically record effects and deduplication state or use an equivalent idempotent mechanism.

## Transport
MQTT 5 is the initial candidate, not a constitutional requirement. Use certificate-only mutual TLS, hostname verification, DNS names and IPv6 preference. Broker authorization must isolate clubs and roles. QoS 1 does not guarantee exactly-once business effects. Never retain commands; enforce command expiry, correlation and authorization. No plaintext or password fallback.

## Compatibility
Additive optional fields may be introduced only if semantics remain compatible. Breaking changes require a new major contract version. Unknown major versions must not trigger actions. Preserve earlier specifications and test fixtures.

## Acceptance gates
1. Two independent providers satisfy the same role contract without consumer source changes.
2. Missing optional provider does not prevent core operation.
3. Duplicate delivery does not repeat business effects.
4. Unauthorized publisher, cross-club message and expired command are rejected.
5. Broker outage and recovery preserve documented delivery guarantees.
6. Exclusive authority handover rejects stale owners and reconciles state.

## Open decisions
Validate against current JNS MQTT-HA and Certificate Manager implementations before binding transport details. Choose a license explicitly before distributing reusable code. Do not publish credentials, personal data or deployment secrets. Keep the first implementation small; defer automatic authority transfer until its safety properties are demonstrated.
