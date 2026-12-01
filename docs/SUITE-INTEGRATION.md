# Concord suite integration directive — v0.1
Status: approved transition policy; technical protocol remains draft. Not a production cutover authorization.

## Instructions for every development thread
Retrieve this document, CHARTER.md, STEWARDSHIP.md and docs/PROTOCOL-DRAFT-0.1.md from this repository before implementing an adapter. Inspect the current application source and preserve working functionality. Record the exact Concord revision used. Continue independent development; do not block on unfinished Concord components.

## Integration rules
Concord is a versioned agreement, not a central controller. Expose capabilities through small replaceable adapters; keep domain logic and data ownership inside each application. No shared database credentials, mandatory SDK, or mandatory central coordinator. Existing interfaces remain until compatibility, rollback and acceptance tests pass. Preserve superseded source in verified Git history or archives; redundant copies may be removed when needed. Never archive secrets.

Use JNS Certificate Manager (Smallstep) for identity and JNS MQTT HA for candidate transport; do not duplicate either. Verify their current implementation before integration. Certificate-only mTLS, hostname verification, DNS-first, IPv6 preference, least privilege, club isolation. Discovery is not authorization. No automatic authority transfer until fencing and recovery are proven. Keep backup/recovery and security bootstrap independent of Concord availability.

## Application readiness register
All entries initially pending source audit and adapter acceptance.
| Application | Candidate capabilities |
|---|---|
| Certificate Manager | Trust metadata and lifecycle status; restricted management remains separate |
| MQTT HA | Transport health and availability; transport bootstrap remains independent |
| Backup Recovery Manager | Backup status, authorized backup/restore requests |
| RaceDay Manager | Race state, courses, results, authorized race commands |
| RaceCam | Telemetry and video availability metadata; video stream remains separate |
| Handicap engine | Versioned calculation requests/results |
| Club Manager | Authorized minimal membership/vessel data |
| YBM | Resource availability and booking events |
| Communications Manager | Notification requests and delivery status |
| VEYRA | Display content references and status |
| Adaptive Guidance | Optional guidance capabilities |
| Ships Watch | Optional watch/time events |
| V.A.D. | Optional automation capabilities |
| Home Assistant | Optional scoped integration |

## Required per-project deliverable
Record existing interfaces, offered/consumed capabilities, schemas and version, identity/authorization boundaries, offline behavior, migration and rollback plan, tests and blockers in a project-local CONCORD-INTEGRATION.md. Link evidence in the central register when verified. Do not report readiness from documentation alone.

## Acceptance gates
Contract fixtures, independent provider substitution, optional provider absence, duplicate/replay handling, incompatible versions, malformed messages, unauthorized/cross-club traffic, outage/recovery and rollback. Network deployment additionally requires verified certificate and broker acceptance. No destructive migration or production cutover without explicit approval.

## Standing development direction — 1 December 2026
Approved by the owner: all projects continue independently against structured, versioned communication contracts. Concord is a lightweight replaceable adapter where needed, not a prerequisite for ongoing application development or a mandatory runtime. Preserve existing interfaces and business logic; integrate progressively and verify compatibility before assuming a simple adapter change. Do not wait for Concord completion or repeatedly seek approval for established decisions. Escalate genuine security, data integrity or technical dependency blockers. Existing acceptance and production cutover gates remain unchanged. This directive applies to every current and future JNSystems and Sailing-UK software development project.

## KISS clarification — 1 December 2026
Concord is a logical interoperability agreement, not a deployed application. No permanent Concord installation, daemon, central registry or mandatory SDK is required. Use existing application interfaces and authenticated transport where appropriate. Exchange only essential capability metadata, bounded requests, results and relevant events. Bulk data (video, backups, databases) stays on suitable direct interfaces; exchange scoped references only when necessary. Avoid routing internal processing through the bus. Apply bounded payloads, rate limits and timeouts proportionate to each contract; no universal limits are imposed without evidence. Preserve existing prototypes and acceptance records. Continue independent application development; test adapters in existing environments. The previous standalone Node C installation objective is withdrawn.

## Security-first interoperability — mandatory
Open contracts do not imply open access. Network participants must use unique certificates through JNS Certificate Manager, mutual TLS (1.3 preferred, 1.2 minimum), hostname verification and deny-by-default capability authorization. Bind claimed identity and club scope to authenticated credentials and enforce permissions at the receiving application; discovery never grants authority. Reject malformed, oversized, stale, replayed and unauthorized messages before dispatch. Bound queues, identity state, payloads, rates and timeouts; test resource exhaustion. No arbitrary code execution, generic shell, unrestricted administrative interface, shared database credentials, embedded secrets or insecure fallback through Concord. Use existing certificate and transport components; do not invent cryptography. Revocation and compromised-session termination must be tested before network acceptance. Audit security-relevant actions without recording secrets or unnecessary personal data. Preserve local independent operation where safe; deny unauthorized operations even during outages. Review dependency and adapter attack surfaces and test cross-club isolation, spoofing, replay, malformed input and denial-of-service before enabling network integration. Local prototype tests are not security acceptance. No production exposure until these gates pass.

## Operator transparency and connection control — mandatory
Discovery is not consent. Every application must expose detected authenticated peers and permitted interconnections to its authorized operator, explaining verified identity, capabilities, purpose and benefits to either product, exact categories of data sent and received, permitted actions, and connection status. Distinguish potential sharing from actual sharing. New interconnections default closed until explicitly approved by an authorized operator; approval is scoped to peer identity, club, capability, direction and contract permissions. Material expansion requires renewed approval. Provide a prominent persistent per-peer connection switch and an application-wide disable control. Closing a connection must enforce denial in the local communication adapter and receiving authorization boundary, stop outgoing application data, reject incoming requests, cancel or quarantine queued work, and terminate relevant active sessions or subscriptions where applicable without disrupting unrelated peers. Do not silently reopen after restart, rediscovery or upgrade. Minimal authenticated discovery metadata may remain visible when an individual connection is closed; the application-wide disable control stops Concord discovery and communication. Explain any operational consequences and preserve independent local operation where safe. Record approval, revocation and attempted unauthorized access without secrets or unnecessary personal data. Test closed-by-default behavior, persistence, permission expansion, in-flight work, reconnect attempts and actual denial in both directions. A visual switch alone is not acceptance. Implement within existing application settings and guidance; no central Concord service required.
