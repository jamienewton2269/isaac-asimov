# Capability discovery — draft 0.1

Discovery is advisory, not authorization or exclusive authority. No central registry is required.

An authenticated provider advertises its stable provider identity, instance identifier, capability identifier, supported contract major versions, and bounded lease duration. The receiver binds provider identity to authenticated transport authorization, never to self-asserted identity alone. Use receiver monotonic time for lease expiry; do not extend leases from duplicate advertisements. On restart, discard cached availability and rediscover. A withdrawal applies only to the authenticated provider and matching instance. Transport adapters must prevent replay of stale advertisements; retained advertisements alone are not proof of liveness.

Consumers intersect their supported major versions with the provider's advertised versions and choose the highest mutually supported version. No intersection means incompatible. Multiple compatible providers may coexist; consumer-local policy chooses among them. Never infer exclusive command authority from discovery. Optional capabilities may be absent without preventing core operation.

Acceptance: compatible and incompatible versions, multiple providers, expiry, duplicate advertisement, withdrawal, restart, unauthorized identity, stale replay, optional absence. No live deployment until transport authentication and replay controls are verified.

This draft does not replace existing application interfaces or mandate a shared SDK. Wire encoding and transport binding remain pending compatibility review.
