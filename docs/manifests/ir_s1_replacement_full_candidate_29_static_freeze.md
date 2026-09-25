# IR-S1 Replacement Full Candidate 29 — Unexecuted Static Freeze

**Freeze date:** `2026-09-25`
**Preparation timestamp:** `2026-09-25T14:41:58-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `5d8c9312b84b01abe703738b4f89d4f118ddfb87`
**User authorization:** `I explicitly authorize a bounded Candidate 29 offline correction for both P2 defects.`
**Scope:** bounded Tier 3 correction of Candidate 28's two regression-fidelity P2 findings
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,381 | `5D9D6866A81DA63822BCB319CDF5FF90876178882B7FA0DAC9B1B101A9C5407D` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,841 | `715508B3BC2D6588850AF4BB02C4778C857A6C44B18284D506FDCF7FDDF32F79` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 234,527 | `B19CCA643CC13DB00F4FF3D1FBC1C0A5D414DC3DEB1E06D99C48F522CAD34321` |
| `src/mrie/doctor.py` | 39,387 | `02F23361E127ABAB2C867EDD92A0803269F919FA40169757CA839BC5B24E3923` |
| `tests/test_cli.py` | 12,444 | `B88D846E4B3C45ED834E78ABCCCAA3A5B26B89D88AF0F74155261C6C2F47F8E8` |
| `tests/test_doctor.py` | 43,191 | `E1E3776CAFE49EAB297BF945F2E85EFF6F7D4A645EE8D875155A29964E708854` |
| `tests/test_ir_s1_synthetic_gate.py` | 232,841 | `775311F070A517BCD5E966E6CD93D88ECEF0B6834298FC9677D621D7AB9AE900` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`CD6510FA1A6D44535E35BC8E343905593B9B28533DAEF13EC61182EDD3BF65DC`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Candidate 28 rejection preserved

Candidate 28 remains `REJECTED / ZERO_P1 / TWO_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`. Its reviewed commit
is `38d84c39ace332002ee376619f77dfb9664a026e`, parent
`7010ba1751513e5e0fefc9bb28072bd0819d5067`, tree
`ed59556a47d34edef7546f915a87e1526162cef6`, and exact 1,175-byte ordered-
manifest SHA-256 is
`E8FDEC060C15BE7AF1565DC4130ABB868A99E1E382F19EF369219E6CD735DA1D`.
Its rejection evidence is recorded by preparation parent
`5d8c9312b84b01abe703738b4f89d4f118ddfb87` in
`ir_s1_replacement_full_candidate_28_rejection.md`.

Candidate 28's exact freeze, three-track review, two P2 findings, positive
evidence, limitations, and never-execute disposition remain immutable.
Candidate 28 was not edited, substituted, tested, accepted, or executed. The
Candidate 29 correction changes no production coordinator, broker, check,
security, adversarial-test, runtime-guard, or parent-death-cleanup byte.
Candidate 25 was not rerun; its truncation boundary, historical `INFERRED` path
cause, and `DATA_INSUFFICIENT` remainder remain unchanged.

## P2 closure — restricted pre-anchor fall-through grammar

The production coordinator and its correct ordinal-ignore-case runtime guard
remain byte-identical. Candidate 29 strengthens the PowerShell AST regression so
that the separately repinnable startup-prefix digest is not the only rejection
of a same-slot pre-anchor termination or nontermination mutation. The AST
contract requires:

- no script requirements and the parsed root `EndBlock` as the direct parent;
- unique retained-reuse anchor assignment at root statement index 72;
- exact error-preference assignment, strict-mode command, and normalized
  unexpected-arguments guard as the first three root statements;
- simple root variable assignments only from indices 3 through 72, including
  exact critical assignments at indices 69 through 72;
- the exact reviewed pre-anchor command, binary-expression, member-expression,
  type-expression, and throw surfaces within a restricted node grammar;
- definition-before-use for variables within the reviewed startup grammar;
- the exact immediately adjacent post-anchor root check, expected-runtime
  assignment, runtime guard, three executable-presence checks, and following
  function boundary; and
- rejection of script-scope swallowing traps and all unreviewed pre-anchor AST
  forms, including loops and method calls.

The exact-source contract still binds both normalized runtime operands, both
negations, both `OrdinalIgnoreCase` comparisons, the required `-or`, the exact
rejecting throw, all three executable-presence checks, and the normalized 7,142-
byte startup prefix.

The focused regression contains exactly 34 named runtime counterfactuals. Each
parses successfully and the combined contract returns `INEXACT`:

1. `self_comparison`
2. `duplicated_operand`
3. `swapped_operand`
4. `missing_negation`
5. `and_instead_of_or`
6. `unconditional_acceptance`
7. `unconditional_rejection`
8. `moved_below_top_level`
9. `unreachable`
10. `pre_anchor_return`
11. `pre_anchor_exit`
12. `pre_anchor_environment_exit`
13. `pre_anchor_subexpression_return`
14. `pre_anchor_swallowing_trap`
15. `same_slot_throw`
16. `same_slot_while`
17. `same_slot_environment_exit`
18. `assignment_wrapped_environment_exit`
19. `assignment_wrapped_throw`
20. `assignment_wrapped_while`
21. `assignment_wrapped_undefined_variable`
22. `assignment_wrapped_divide_by_zero`
23. `same_slot_constant_false_target`
24. `same_slot_readonly_pid_target`
25. `assignment_wrapped_false_if_project_root`
26. `assignment_wrapped_readonly_pshome_target`
27. `expected_root_array`
28. `terminating_unexpected_arguments_default`
29. `validate_mode_drift`
30. `using_module_before_guard`
31. `named_begin_exit_before_end`
32. `surrounding_false_block`
33. `surrounding_true_block`
34. `surrounding_swallowing_handler`

For the 17 direct-AST cases at items 15 through 31, the PowerShell AST predicate is
also asserted directly to return `INEXACT`, independent of the exact-source
prefix digest.

## P2 closure — exact cleanup proof closure and protected bindings

The exact current parent-death cleanup remains byte-identical and
failure-complete. Candidate 29 strengthens only its static Python AST regression.
The outer predicate pins the complete `ast.dump` surface of the adversarial
module. A digest-independent structural predicate then binds the complete
governed proof closure through five transparent canonical-source chunks whose
31 full `FunctionDef` ASTs must exactly equal the actual top-level definitions,
plus a sixth transparent canonical source for the exact session-autouse fixture.
It separately requires:

- exactly one direct `import pytest`, no alternate binding or dynamic import,
  and only the reviewed `fixture`, `mark.parametrize`, and `raises` load paths;
- the exact decorated-function inventory and no definition-time pytest mutation;
- the fixed ordered 31-name `Name(Load)`-derived dependency closure, 66 exact
  dependency edges, and reachability of every governed function from the target;
- exactly 32 protected top-level definitions: the 31-function closure plus the
  session fixture, with no alternate/nested definition, argument binding,
  Name/Attribute Store or Del, Global/Nonlocal binding, or import binding;
- exactly five Attribute stores and five Subscript stores across the complete
  adversarial module, with exact targets and no Store/Del additions;
- exactly the reviewed sole `pytest.mark.parametrize` decorator, including the
  three parameter names, `PARENT_DEATH_CASES`, and exact `ids` expression;
- exactly three typed positional parameters and the exact `None` return
  annotation, with no defaults, keyword-only parameters, variadics, type
  comment, or type parameters;
- exactly one top-level Store or Del binding of the exact literal four-row
  `PARENT_DEATH_CASES` tuple; and
- the previously reviewed exact launch prefix, complete immediate
  cleanup-bearing outer try, no return or swallowing handler/else path, and
  exact nested-finally cleanup ordering.

The exact-contract regression contains exactly 25 named cleanup
counterfactuals. Each parses successfully and the cleanup predicate rejects it:

1. `typed_noop_decorator`
2. `pytest_provider_rebinding`
3. `aliased_pytest_provider_rebinding`
4. `helper_return_pytest_provider_rebinding`
5. `definition_time_provider_rebinding`
6. `target_code_rebinding`
7. `fixture_target_code_rebinding`
8. `fixture_name_rebinding`
9. `split_module_fixture_code_swap`
10. `vacuous_try_body`
11. `cleanup_helper_vacuous_body`
12. `signature_drift`
13. `case_table_drift`
14. `return_before_try`
15. `return_inside_try`
16. `swallowing_outer_handler`
17. `outer_else`
18. `missing_wait`
19. `conditional_wait`
20. `already_closed_only`
21. `reordered_closes`
22. `unreachable_wait`
23. `misnested_wait`
24. `misnested_closes`
25. `missing_stderr_close`

All 25 counterfactuals call the digest-independent structural predicate directly
and the outer full-module wrapper; both return `INEXACT` for every case. The
strongest decorator/provider/callable counterfactual sources also pass the
locked Ruff lint check. The transparent 31-function closure, exact fixture, 32
protected bindings, and exact write surface close the helper no-op, fixture-name
rebind, split-module callable swap, and vacuous governed-proof-body bypasses
found during preparation. The full-module identity remains the comprehensive
exact freeze; any future module-pin change still requires a new freeze and fresh
exact-byte review. Comment-only AST-equivalent edits remain semantically neutral.

## Preserved correction and security boundaries

The production doctor-result block and Candidate 26 deterministic nonzero-doctor
harness semantics are preserved. Doctor status advances only to Candidate 29,
retains Candidate 28's frozen anchor, records Candidate 28's rejection, and adds
Candidate 29's frozen/pending-review anchor. The coordinator, broker, complete
check script, security script, adversarial test, captured-process function,
focused-gate function, production runtime guard, parent-death cleanup,
68-selector inventory, no-egress surface, 90% coverage floors, omission policy,
and authority boundary are not weakened.

The exact unchanged coordinator, broker, adversarial, check, and security
identities remain pinned. No security-file or production-entry repin was
required.

## Exact static fingerprints and inventory

The established contiguous-source convention includes the separator newlines
immediately before the next named surface. The parser-program row hashes the
decoded Python string value; the startup-prefix row hashes normalized LF UTF-8
text. The canonical-function row hashes the five decoded chunks joined by one
LF; the fixture row hashes its decoded source value; and the edge row hashes the
ordered pair inventory as compact JSON with no insignificant whitespace. All
digests use SHA-256 over UTF-8 bytes.

| Function or block surface | UTF-8 bytes | SHA-256 |
| --- | ---: | --- |
| normalized `Test-IrS1EntryContracts` | 25,035 | `6CF94DA402571F1A53D1EC1C93E708F693BB7657DD75AC2ED94E17F8E964E638` |
| `Invoke-IrS1CapturedProcess` | 1,882 | `E6A9E593CC17325B9E27A26353B62D111C513EB1A35B4DF8FAEC1867A05E94B9` |
| `Invoke-IrS1FocusedPytestGate` | 3,478 | `F997C5A674B3E52253658F00CFF22EBF05D060F53A56A70B67611FD0FE0E46D6` |
| production doctor-result block | 3,258 | `278004A70F6129AB57AC07D3DE9A3D2B03F10DCB9F334CD52B82BB77FDB9E89C` |
| normalized runtime-path guard | 611 | `D67C1393C5C2735E1CAD7364D302479DC0D59696BBC373FD70786391E25EDF77` |
| normalized coordinator startup prefix | 7,142 | `D0ED392D10CDB92E8D9728227B94BD2BD84CB566B2F4594724381E92C799824E` |
| parent-death test function | 3,151 | `A52AEF5EE35B6B5A7DA91D309711CE00BB0AA9BBF3B5D752B869C9F28C7CD1BC` |
| runtime-guard PowerShell parser program value | 17,095 | `46DC71B945340517D5CBA91CC694CADF169DA9E99B4ADA00CD9E62DA0E3E789B` |
| runtime-guard contract function slice | 3,052 | `AAA13C44C7ACFC0DB1A0B28438B5D8C8123AA5EF42F67D585BBFC33EB70F0EA5` |
| normalized coordinator `ParamBlock` extent | 1,964 | `9C4CCFECF2B6232209A1532E7B2827279E253DA6C87919FBB4B0AF736CD248B5` |
| complete adversarial-module `ast.dump` surface | 549,265 | `97BFA825B2A3698DBFB08A0C803B0B7D7F431D34370C6EFB2601139904A94752` |
| transparent 31-function canonical-source corpus | 58,326 | `D4C0945A816C1409C387ABB221387893B2A822C798F6516180EAFDF33C742D8B` |
| transparent session-autouse fixture source | 4,146 | `F412A5FFED361A9FE1521AA02244F0D0DA2D7B1029338F3DB1018CC56D9953ED` |
| compact ordered 66-edge dependency inventory | 3,951 | `743DA4CBCA05930B63296A409AE37855917932811413149C3721405328F9177B` |
| parent-death cleanup predicate | 94,092 | `41846C098F5F524EB42F40C72B89122BFF38A964B1C600C2DE726A51957A974B` |
| runtime-guard focused regression | 16,559 | `E5F7AA761002B5B989D398D26C56E42B98D35D88699F99CD03440710604455B3` |
| exact-contract focused regression | 20,952 | `D8121AD46786744A883C4AF3F0C5C7EDBED82E098213054AB411A55006E783D1` |

The focused inventory remains exactly 68 unique selectors: 15 synthetic plus 53
adversarial. No selector was added, removed, renamed, skipped, xfailed, or
deselected. Coordinator and broker command inventories remain 37 and 76. The
coverage floors remain 90% and no omission entries exist. The direct Windows
PowerShell parser command is 17,380 UTF-16 code units, below the 32,767-unit
process command-line limit; coordinator source is supplied through standard
input and not appended to the command line.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification for all four PowerShell files;
- parser-only evaluation of the exact runtime source and all 34 named runtime
  counterfactuals, including direct AST-predicate rejection of the 17 new
  same-slot, nested, entry-surface, assignment-target/value, and named-block cases;
- Python AST-only evaluation of the exact cleanup source, all five canonical
  function chunks, the canonical fixture, 31-function/66-edge closure, 32
  protected bindings, exact five-plus-five write surface, and all 25 named
  cleanup counterfactuals through both the structural and outer predicates;
- locked Ruff lint and format checks for all five Python files and separate
  locked Ruff lint checks of the strongest decorator/provider/callable
  counterfactuals;
- exact code-surface and fingerprint reconciliation;
- 68-selector, 15/53 split, 37/76 command, coverage-floor, and omission-policy
  reconciliation;
- Git whitespace, timeline-prefix, governance, and runtime-residue checks; and
- preservation of Candidates 25 through 28 evidence and authority boundaries.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. No runtime result or `PASS_SYNTHETIC` evidence exists.

## Review and execution boundary

Candidate 29 is frozen only for fresh independent exact-byte static review. It
is unexecuted, not accepted, not executable, and static only. Review must verify
the exact commit, parent, tree, nine ordinary Git blobs and worktree files,
ordered-manifest digest, both P2 closures, all 59 named counterfactuals,
complete adversarial-module AST pin, transparent 31-function proof closure,
exact fixture, protected bindings, dependency and write-surface inventories,
Candidate 28 rejection preservation, Candidate 25 failure preservation, static
fingerprints, 68-selector inventory, propagated pins, and unchanged security,
no-egress, coverage, omission, and authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user acceptance
of the exact reviewed commit and manifest can make Candidate 29 eligible for a
later separate execution-authorization decision. Static review or acceptance
alone cannot authorize execution.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
