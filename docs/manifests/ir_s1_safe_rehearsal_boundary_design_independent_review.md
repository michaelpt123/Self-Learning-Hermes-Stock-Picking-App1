# IR-S1 Safe Rehearsal Boundary Design — Independent Review

**Review timestamp:** September 9, 2026 17:42 EDT  
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`  
**Verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`  
**Review type:** fresh, read-only, exact-byte design review  
**Execution status:** `NOT_EXECUTED / NO_FIREWALL_ACCESS / NO_ELEVATION / NO_NETWORK_CONTACT`  
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact reviewed artifacts

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `docs/adr/0012-ir-r1-offline-windows-egress-boundary.md` | 38,398 | `042C21EB79EE0CDC57735F1602E10561A8C00BB42C4E1DDE1B04044EE9F0AA66` |
| `docs/sources/IR_R1_RUNTIME_TRUST_BOUNDARY.md` | 21,202 | `4BC7E72A240468B5E0325A96863B01941C1EFE3CC7D86721985E68658C7512CC` |
| `docs/manifests/ir_s1_first_broker_candidate_rejection.md` | 3,204 | `EB0DAA1961F4B3DC6CD2EB857E1ABCB6C926643A4046710E801A744B9F3D4880` |

The verdict applies only to those exact bytes. It approves the offline design as the
implementation contract; it does not approve or execute a broker, coordinator,
firewall rule, host-security change, source request, or IR-R1 retrieval.

## Review reconciliation

- The mandatory preauthorization `REHEARSE_TOOL` uses the exact future coordinator
  and broker entry paths with a non-elevated fake policy backend and harmless child
  fixtures before any Tier 1 request.
- `PASS_SYNTHETIC` truthfully records no host-boundary or source authority and no host
  mutation. `PASS_CLEAN` is reserved for the later separately authorized real-host
  boundary proof.
- The non-elevated coordinator owns suspended child creation and Job Object
  assignment; the elevated broker cannot launch tests and can only query or
  terminate the exact job.
- Policy readiness is sequence-bound and monotonic, with continuous full firewall,
  filter, BFE, service, and profile revalidation.
- Authority and state are canonical, globally one-use, fully scope-bound, reparse
  checked with retained identities, and conservative across mutate-then-throw.
- Cleanup follows Job Object termination/reconciliation and removes only exact,
  fully fingerprinted rule instances. Recovery requires separate Tier 1 authority.
- The exact 32-key launcher result and the synthetic-destination cleanup proof are
  explicitly frozen.
- A real-firewall proof cannot transition directly to acceptance: its complete
  evidence must enter a new exact bundle, receive fresh independent
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, and then receive explicit user acceptance.

## Controlling next gate

Implementation may proceed only offline under IR-S1. Before any Tier 1 authority is
requested, the exact implementation and its deterministic `REHEARSE_TOOL` evidence
must pass the dedicated complete IR-S1 gate and fresh independent exact-byte review.
