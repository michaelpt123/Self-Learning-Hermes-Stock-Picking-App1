# IR-S1 First Broker Candidate Rejection

**Date:** September 9, 2026  
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`  
**Verdict:** `REJECT / EIGHT_P1 / FIVE_P2 / TWO_P3`  
**Execution status:** `NOT_EXECUTED / NO_FIREWALL_ACCESS / NO_ELEVATION / NO_NETWORK_CONTACT`  
**Authority status:** `NO_TIER_1_AUTHORITY_CREATED / NO_AUTHORITY_CONSUMED`

## Candidate identity

- Path: `scripts/ir_r1_no_egress_broker.ps1`
- State: uncommitted implementation draft; never an authorized or executable candidate
- Byte count: `19,031`
- SHA-256: `F910EF38BBB5F1CEB32E817A9F5ADDA49C233DDE16E64F02A59DD9773A4828AA`
- Disposition: rejected and removed from the active script surface after review

ADR 0012 remains a design record. This rejected draft is not evidence that the
documented boundary works and must not be restored, authorized, or executed.

#### Blocking findings

1. The broker could restore connectivity without independently terminating and
   reconciling the required Job Object, allowing a surviving child to regain egress.
2. Firewall policy and rule shape were not revalidated throughout the lease.
3. A pre-existing stop record could trigger immediate cleanup after readiness.
4. Caller-selected state paths made the one-use host authority replayable.
5. Authorization validation did not bind the full host, user, root, commit, scope,
   controller, runtime, command, rule, Job Object, evidence, and recovery identities.
6. Elevated path checks were lexical and did not reject reparse traversal or retain
   verified directory/file identities.
7. Cleanup matched only rule name and group rather than the complete recorded rule
   and filter fingerprints.
8. A mutate-then-throw result from `New-NetFirewallRule` could underreport authority
   consumption.

The five P2 findings covered incomplete effective-policy and BFE/profile/filter
validation, missing separate recovery authority, wall-clock rather than monotonic
deadlines, incomplete evidence bindings, and unreserved terminal/stop identities.
The two P3 findings covered duplicate emergency cleanup and stale ADR/schema status.

## Required replacement architecture

A replacement must use a non-elevated coordinator-created, kill-on-close,
no-breakaway named Job Object. Processes must be created suspended, assigned and
verified before first instruction, and resumed only under a sequence-bound fresh
broker lease. The elevated broker may query and terminate the job but may never
launch the test tree. It must prove zero active processes before firewall cleanup.

The authorization and canonical one-use state must bind every material identity,
reject every pre-existing artifact, use monotonic deadlines, record consumed-or-
possible mutation intent before the first firewall call, continuously revalidate
the complete IPv4/IPv6 effective-policy fingerprints, and remove only exact verified
rule instances. Residual-rule recovery requires a separately reviewed and
separately authorized Tier 1 action.

No external connectivity probe is allowed. Future proof may claim only verified
firewall configuration and lifecycle containment unless a separately governed test
supports a stronger claim.
