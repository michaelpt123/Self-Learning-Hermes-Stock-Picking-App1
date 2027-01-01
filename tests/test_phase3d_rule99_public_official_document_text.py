"""Static-only Rule 180 contract tests.

These tests inspect source and fixture bytes.  They never import or execute the
JavaScript transport, PowerShell entry point, a provider connector, or another
project runtime component.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TRANSPORT = ROOT / "scripts" / "phase3d_rule99_public_official_document_text_transport.mjs"
ENTRY = ROOT / "scripts" / "phase3d_rule99_public_official_document_text_entry.ps1"
FIXTURE = (
    ROOT
    / "tests"
    / "fixtures"
    / "phase3d_rule99_public_official_document_text_inert_response.v1.json"
)
RULE148_ACTION_ROOT = (
    ROOT
    / "reports"
    / "phase3d-rule99-public-official-document-text"
    / "actions"
    / "inert-official-document-text-rehearsal"
    / "a7c2f0e69b1d4c5388e7f420d36a9b15"
    / "attempt-000001"
)
RULE148_PLAN = (
    ROOT
    / "reports"
    / "phase3d-rule99-public-official-document-text"
    / "plans"
    / "inert-official-document-text-rehearsal"
    / "a7c2f0e69b1d4c5388e7f420d36a9b15"
    / "attempt-000001"
    / "action-plan.json"
)
RULE155_ACTION_ROOT = (
    ROOT
    / "reports"
    / "phase3d-rule99-public-official-document-text"
    / "actions"
    / "inert-official-document-text-rehearsal"
    / "6c9b2ff520fe1a0433b9e0cf2cdfc107"
    / "attempt-000001"
)
RULE154_PLAN = (
    ROOT
    / "reports"
    / "phase3d-rule99-public-official-document-text"
    / "plans"
    / "inert-official-document-text-rehearsal"
    / "6c9b2ff520fe1a0433b9e0cf2cdfc107"
    / "attempt-000001"
    / "action-plan.json"
)

# Current live identities.  Historical Rule 174 source identities remain
# separate so accepted plans, terminals, and predecessor reconstruction never
# reinterpret the permanent Rule 208 v4/17-name correction as historical fact.
RULE174_ACCEPTED_SOURCE_IDENTITIES = {
    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (
        102_263,
        "39901F9781610037355BC0AC210110ACC00B3496779456D07A15EEF884971604",
    ),
    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (
        150_288,
        "B74DD905032B44B347056D2A1D8148377C2F3CCECD3BDEC062CFAF0BEF603F12",
    ),
}

FROZEN_IDENTITIES = {
    ".gitattributes": (543, "A6087FDFB73BA5745B623DDE6059ABF43059E382B9888A486609D26E309D37B1"),
    "scripts/check.ps1": (
        162_837,
        "95F550A58F847A49D7ADDD3DD45F997586E20868C14504353E6FDE66F3411887",
    ),
    "scripts/security_check.ps1": (
        640_800,
        "CD40DF8164E89FA17B5CC2750152D050CB5B7038D7A411F6CD8A588713EA0DB0",
    ),
    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (
        121_271,
        "4E8DA3F0DEEF7D86096D1AF63A6AAF6FDEDEC837F79B9B136EBE1891BB03670D",
    ),
    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (
        149_958,
        "FABF63A459CB7069A6E6175041A604BEBE2B3BF292AD4EAD503613321491F79A",
    ),
    "tests/fixtures/phase3d_rule99_public_official_document_text_inert_response.v1.json": (
        352,
        "D5779BBD8DCF043D05F7B99BAD23503E435FF1738DAB91466AACE8D207DC80D1",
    ),
}

RULE168_ACCEPTED_ENTRY_IDENTITY = (
    84_543,
    "9DA179EFA000EFB0511B5820C632A9740DA307AA462EAA39CA9F0040375425E2",
)
RULE168_ACCEPTED_TRANSPORT_IDENTITY = (
    115_347,
    "A073601FF79B2484F7C36841F177AEFD9550B0DD7B5FDC1952F464D9FDAC961D",
)

RULE164_ACCEPTED_ENTRY_IDENTITY = (
    83_783,
    "807A5900498BDB8237EB887FF94176782F8A6EA04015EE25925BA123531E8F8B",
)
RULE164_ACCEPTED_TRANSPORT_IDENTITY = (
    115_347,
    "BCA7BA9C429E17D649A30A76ABBC44B1EC55F0015FFFB13FE561A4358765CDB6",
)
RULE168_ACCEPTED_FOCUSED_TEST_IDENTITY = (
    208_664,
    "C5EBF8804423B8D70A47617A6DF04356167AEBE368D5A2377C943FC5E4D38D71",
)
RULE169_FOCUSED_TEST_REVERSE_LIMITATION = (
    "BYTE_EXACT_INVERSE_UNAVAILABLE__REPLACED_RULE168_FUNCTION_BODIES_AND_"
    "REMOVED_SOURCE_BYTES_NOT_RETAINED_IN_AUTHORIZED_ROOT__SHA256_NOT_"
    "REVERSIBLE__DO_NOT_FABRICATE_PREIMAGE"
)
RULE169_FOCUSED_TEST_REVERSE_INVENTORY = (
    ("REPLACE_LITERAL_GROUP", "module_docstring_frozen_identities_environment_reads"),
    ("REMOVE_CONSTANT_GROUP", "RULE168_ACCEPTED_ENTRY_IDENTITY"),
    ("REMOVE_CONSTANT_GROUP", "RULE169_CURRENT_DOCUMENT_IDENTITIES"),
    (
        "REPLACE_WITH_UNRETAINED_RULE168_FUNCTION_BYTES",
        "test_rule169_reconstructs_rule168_then_rule164_entry_and_transport_preimages",
    ),
    (
        "REPLACE_WITH_UNRETAINED_RULE168_FUNCTION_BYTES",
        "test_entry_parser_boundary_emergency_guard_and_normal_readiness_are_exact",
    ),
    (
        "REMOVE_FUNCTION",
        "test_entry_emergency_publisher_is_self_contained_and_emits_exact_v3_tuples",
    ),
    (
        "REMOVE_FUNCTION",
        "test_entry_emergency_create_once_move_readback_cleanup_and_deadlines_are_exact",
    ),
    (
        "REMOVE_FUNCTION",
        "test_transport_rule169_pin_only_preserves_outcome_validators_byte_exact",
    ),
    (
        "REPLACE_WITH_UNRETAINED_RULE168_FUNCTION_BYTES",
        "test_entry_outcome_schema_paths_polarity_and_sole_transport_ownership_are_exact",
    ),
    ("REMOVE_HELPER", "_remove_synchronized_status_block"),
    (
        "REPLACE_WITH_UNRETAINED_RULE168_FUNCTION_BYTES",
        "test_synchronized_rule161_documentation_and_exact_timeline_append",
    ),
    (
        "REPLACE_WITH_UNRETAINED_RULE168_FUNCTION_BYTES",
        "test_synchronized_rule165_documentation_and_exact_timeline_append",
    ),
    (
        "REMOVE_FUNCTION",
        "test_synchronized_rule169_snapshot_reconstructs_rule168_and_owns_timeline_tail",
    ),
    (
        "REMOVE_FUNCTION_AND_REVERSE_INVENTORY_CONSTANTS",
        "test_rule169_focused_test_reverse_inventory_discloses_unavailable_preimage_bytes",
    ),
)

CURRENT_GOVERNANCE_IDENTITIES = {
    "AGENTS.md": (208_412, "1A9110F6215A2F0528BB9EE062BC4989AF2D66521FC7C641EFF22FAD755D9E6E"),
    "docs/OPERATING_MODEL.md": (
        193_270,
        "F55B4FF08B8482A6CD1D4AC20B75CFFDB1EBFB08E052F52EEB2C24E967E3A753",
    ),
    "docs/adr/0011-content-hash-evidence-invariant-and-tiered-authority.md": (
        242_765,
        "FD2B838548C91205F5D2295BA98C8F450819F973D5E0E82483D87D63BE281FB2",
    ),
}

EXPECTED_MODES = {
    "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL": (
        "mrie.rule99.public_official_document_text.inert_plan.v1",
        "inert-official-document-text-rehearsal",
    ),
    "RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE": (
        "mrie.rule99.public_official_document_text.live_plan.v1",
        "public-official-document-text-evidence",
    ),
}

RULE170_PLAN_KEYS = {
    "action_id",
    "action_root",
    "allowed_content_encoding",
    "application_retry_count",
    "attempt",
    "body_byte_limit",
    "canonical_uri",
    "canonical_uri_allowlist",
    "capture_root",
    "canonical_origin",
    "connector_arguments",
    "connector_operation",
    "entry_byte_count",
    "entry_path",
    "entry_sha256",
    "evidence_path",
    "evidence_pending_path",
    "entry_publication_deadline_seconds",
    "entry_work_deadline_seconds",
    "expected_media_type",
    "fixture_byte_count",
    "fixture_path",
    "fixture_sha256",
    "freshness_not_after_utc",
    "freshness_not_before_utc",
    "host_cancellation_deadline_seconds",
    "host_termination_deadline_seconds",
    "http_deadline_seconds",
    "intent_path",
    "intent_pending_path",
    "intent_schema",
    "method",
    "mode",
    "outcome_path",
    "outcome_pending_path",
    "outcome_schema",
    "outer_deadline_seconds",
    "plan_path",
    "product_label",
    "provider_label",
    "preflight_deadline_seconds",
    "publication_reserve_seconds",
    "read_buffer_bytes",
    "request_headers",
    "redirect_policy",
    "request_schema",
    "response_header_byte_limit",
    "response_schema",
    "returned_text_schema",
    "schema",
    "stderr_capture_path",
    "stderr_capture_pending_path",
    "stdout_capture_path",
    "stdout_capture_pending_path",
    "temp_root",
    "terminal_path",
    "terminal_pending_path",
    "termination_reserve_seconds",
    "terminal_schema",
    "terminal_states",
    "transport_byte_count",
    "transport_path",
    "transport_sha256",
    "uri_ascii_byte_limit",
    "work_root",
    "exclusions",
}
PLAN_KEYS = RULE170_PLAN_KEYS | {
    "diagnostic_stderr_byte_limit",
    "diagnostic_stderr_path",
    "diagnostic_stderr_pending_path",
}

RULE170_PATH_BINDING_KEYS = (
    "plan_path",
    "action_root",
    "work_root",
    "temp_root",
    "capture_root",
    "stdout_capture_path",
    "stdout_capture_pending_path",
    "stderr_capture_path",
    "stderr_capture_pending_path",
    "evidence_path",
    "evidence_pending_path",
    "intent_path",
    "intent_pending_path",
    "outcome_path",
    "outcome_pending_path",
    "terminal_path",
    "terminal_pending_path",
    "entry_path",
    "transport_path",
)
PATH_BINDING_KEYS = RULE170_PATH_BINDING_KEYS + (
    "diagnostic_stderr_path",
    "diagnostic_stderr_pending_path",
)

REQUEST_HEADERS = {
    "Accept": "text/html, text/plain, application/json",
    "Accept-Charset": "utf-8",
    "Accept-Encoding": "identity",
    "Cache-Control": "no-store, no-cache",
    "Connection": "close",
    "User-Agent": "MRIE-Rule99-StageA/1.0",
}

LIVE_PROVIDER_ORIGINS = {
    "GITHUB_ACTIONS": "https://docs.github.com",
    "MICROSOFT_AZURE_PIPELINES": "https://learn.microsoft.com",
    "AWS_CODEBUILD": "https://docs.aws.amazon.com",
}

ENTRY_OUTCOME_SCHEMA = "mrie.rule99.public_official_document_text.entry_outcome.v4"

EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER = (
    "MRIE_RULE99_STAGEA_ACTION_ID",
    "MRIE_RULE99_STAGEA_ATTEMPT",
    "MRIE_RULE99_STAGEA_ENTRY_PATH",
    "MRIE_RULE99_STAGEA_ENTRY_SHA256",
    "MRIE_RULE99_STAGEA_MODE",
    "MRIE_RULE99_STAGEA_PLAN_PATH",
    "MRIE_RULE99_STAGEA_PLAN_SHA256",
    "MRIE_RULE99_STAGEA_TRANSPORT_PATH",
    "MRIE_RULE99_STAGEA_TRANSPORT_SHA256",
    "PATH",
    "PATHEXT",
    "PSEXECUTIONPOLICYPREFERENCE",
    "PSMODULEPATH",
    "SYSTEMDRIVE",
    "SYSTEMROOT",
    "TEMP",
    "TMP",
)
EXPECTED_STAGE_A_ENVIRONMENT_NAMES = set(EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER)
LITERAL_EMPTY_STAGE_A_ENVIRONMENT_NAMES: tuple[str, ...] = ()
REMOVED_STAGE_A_ENVIRONMENT_NAMES = (
    "HOMEDRIVE",
    "HOMEPATH",
    "USERDOMAIN",
    "USERNAME",
    "USERPROFILE",
)
BINDING_EMPTY_STAGE_A_ENVIRONMENT_NAMES = (
    "MRIE_RULE99_STAGEA_ENTRY_SHA256",
    "MRIE_RULE99_STAGEA_PLAN_PATH",
    "MRIE_RULE99_STAGEA_TRANSPORT_SHA256",
    "TEMP",
    "TMP",
)

ENTRY_OUTCOME_KEYS = {
    "action_id",
    "actual_name_count",
    "attempt",
    "authority_consumed",
    "authority_disposition",
    "cleanup_disposition",
    "contact_phase",
    "content_encoding",
    "content_length",
    "content_type",
    "environment_validation_disposition",
    "environment_values_persisted",
    "evidence_byte_count",
    "evidence_path",
    "evidence_sha256",
    "entry_sha256",
    "entry_status",
    "expected_name_count",
    "intent_byte_count",
    "intent_path",
    "intent_sha256",
    "missing_names",
    "mode",
    "observed_status_code",
    "plan_sha256",
    "refusal_code",
    "retrieval_clock_assurance",
    "retrieval_time_disposition",
    "retrieval_time_utc",
    "schema",
    "surplus_names",
    "terminal_ownership",
    "transport_sha256",
    "value_drift_names",
}

TERMINAL_V1_KEYS = {
    "action_id",
    "attempt",
    "authority_consumed",
    "authority_disposition",
    "candidate_disposition",
    "certificate_contact_disposition",
    "child_process_absence",
    "clean_environment_proof",
    "cleanup_disposition",
    "contact_phase",
    "content_encoding",
    "content_length",
    "content_type",
    "deadline_epoch_disposition",
    "entry_publication_deadline_seconds",
    "entry_exit_code",
    "entry_sha256",
    "entry_status",
    "entry_work_deadline_seconds",
    "evidence_byte_count",
    "evidence_path",
    "evidence_sha256",
    "filesystem_access_evidence",
    "filesystem_containment",
    "fixture_sha256",
    "hermeticity",
    "host_cancellation_accepted",
    "host_cancellation_requested",
    "host_close_observed",
    "host_cancellation_deadline_seconds",
    "host_exit_observed",
    "host_signal",
    "host_spawn_observed",
    "host_termination_deadline_seconds",
    "host_termination_disposition",
    "identity_assurance",
    "intent_byte_count",
    "intent_path",
    "intent_sha256",
    "mode",
    "network_egress_protection",
    "observed_status_code",
    "os_dns_tls_certificate_network_closure",
    "outcome_byte_count",
    "outcome_path",
    "outcome_sha256",
    "outcome_validation_disposition",
    "outside_root_contact_extent",
    "outer_deadline_seconds",
    "plan_sha256",
    "process_tree_containment",
    "preflight_deadline_seconds",
    "product_label",
    "provider_label",
    "raw_header_bytes",
    "refusal_code",
    "retrieval_clock_assurance",
    "retrieval_time_disposition",
    "retrieval_time_utc",
    "returned_text_schema",
    "result_assurance",
    "schema",
    "source_identifier_sha256",
    "status",
    "stderr_byte_count",
    "stderr_path",
    "stderr_sha256",
    "stdout_byte_count",
    "stdout_path",
    "stdout_sha256",
    "stage_a_assurance",
    "terminal_ownership",
    "terminal_self_publication_attestation",
    "text_representation",
    "tls_auxiliary",
    "transport_assurance",
    "transport_sha256",
    "truncation_disposition",
    "trusted_host_assurance",
    "trusted_host_substrate_assurance",
    "wire_observation_disposition",
    "wire_framing",
}
TERMINAL_V2_KEYS = TERMINAL_V1_KEYS | {
    "preoutcome_diagnostic_assurance",
    "preoutcome_diagnostic_disposition",
    "raw_child_capture_identity_persisted",
    "raw_child_capture_overwrite_disposition",
    "raw_child_capture_persisted",
}
TERMINAL_KEYS = TERMINAL_V2_KEYS | {
    "diagnostic_stderr_byte_count",
    "diagnostic_stderr_path",
    "diagnostic_stderr_sha256",
    "diagnostic_stderr_storage_state",
}
DIAGNOSTIC_STORAGE_STATES = {
    "FINAL_EXACT_DIAGNOSTIC",
    "FINAL_EXACT_FAILURE_MATERIAL",
    "PENDING_EXACT_FAILURE_MATERIAL",
    "FINAL_IDENTITY_UNPROVED_FAILURE_MATERIAL",
    "PENDING_IDENTITY_UNPROVED_FAILURE_MATERIAL",
    "LOCATION_OR_ABSENCE_UNPROVED_FAILURE_MATERIAL",
    "ABSENCE_PROVED_NO_RAW_LEAF",
}
PREOUTCOME_DIAGNOSTIC_DISPOSITIONS = {
    "NOT_APPLICABLE_NONINERT_MODE",
    "NOT_RUN_ENTRY_OUTCOME_NOT_EXACTLY_ABSENT",
    "NOT_RUN_HOST_OR_CAPTURE_LIFECYCLE_UNPROVED",
    "NOT_RUN_FINAL_ARTIFACT_ABSENCE_UNPROVED",
    "RAW_STDOUT_NONEMPTY_WITHHELD",
    "RAW_STDERR_EMPTY",
    "RAW_STDERR_OVER_LIMIT_WITHHELD",
    "ENTRY_OUTCOME_PUBLICATION_SIGNATURE",
    "POWERSHELL_PARSE_OR_COMPILATION_SIGNATURE",
    "POWERSHELL_PARAMETER_BINDING_SIGNATURE",
    "POWERSHELL_POLICY_OR_AUTHORIZATION_SIGNATURE",
    "POWERSHELL_SCRIPT_OR_COMMAND_RESOLUTION_SIGNATURE",
    "POWERSHELL_TYPE_OR_ASSEMBLY_RESOLUTION_SIGNATURE",
    "POWERSHELL_HOST_OR_ENGINE_INITIALIZATION_SIGNATURE",
    "POWERSHELL_SCRIPT_RUNTIME_SIGNATURE",
    "CLR_OR_NATIVE_FATAL_SIGNATURE",
    "MULTIPLE_SIGNATURE_FAMILIES_WITHHELD",
    "NONEMPTY_UNCLASSIFIED_WITHHELD",
    "CLASSIFIER_FAILURE_WITHHELD",
    "RAW_BUFFER_OVERWRITE_UNCONFIRMED_WITHHELD",
    "DIAGNOSTIC_STDERR_PUBLICATION_OR_READBACK_FAILED",
}
RAW_OVERWRITE_DISPOSITIONS = {
    "TRANSPORT_OWNED_BUFFERS_FILLED_ZERO_AND_VERIFIED_BEFORE_PERSISTENCE",
    "TRANSPORT_OWNED_CAPTURE_BUFFERS_FILLED_ZERO_AND_VERIFIED_AFTER_RULE173_DIAGNOSTIC_PERSISTENCE",
    "TRANSPORT_OWNED_CAPTURE_BUFFERS_FILLED_ZERO_AND_VERIFIED_AFTER_RULE173_DIAGNOSTIC_ATTEMPT",
    "NO_SAFE_RAW_BUFFERS_AVAILABLE",
    "OVERWRITE_UNCONFIRMED_DIAGNOSTIC_WITHHELD",
}
PREOUTCOME_SIGNATURE_FAMILIES = {
    "POWERSHELL_PARSE_OR_COMPILATION_SIGNATURE": (
        "ParserError",
        "ParseException",
        "IncompleteParseException",
    ),
    "POWERSHELL_PARAMETER_BINDING_SIGNATURE": (
        "ParameterBindingException",
        "ParameterBindingValidationException",
        "ParameterBindingArgumentTransformationException",
    ),
    "POWERSHELL_POLICY_OR_AUTHORIZATION_SIGNATURE": (
        "PSSecurityException",
        "AuthorizationManager",
        "UnauthorizedAccessException",
    ),
    "POWERSHELL_SCRIPT_OR_COMMAND_RESOLUTION_SIGNATURE": (
        "CommandNotFoundException",
        "ItemNotFoundException",
    ),
    "POWERSHELL_TYPE_OR_ASSEMBLY_RESOLUTION_SIGNATURE": (
        "TypeNotFound",
        "FileNotFoundException",
        "FileLoadException",
        "BadImageFormatException",
    ),
    "POWERSHELL_HOST_OR_ENGINE_INITIALIZATION_SIGNATURE": (
        "TypeInitializationException",
        "HostException",
        "PSInvalidOperationException",
    ),
    "POWERSHELL_SCRIPT_RUNTIME_SIGNATURE": (
        "MethodInvocationException",
        "PropertyNotFoundException",
    ),
    "CLR_OR_NATIVE_FATAL_SIGNATURE": (
        "SEHException",
        "AccessViolationException",
        "StackOverflowException",
        "OutOfMemoryException",
    ),
}

DOCS_WITH_SYNCHRONIZED_BLOCK = (
    "README.md",
    "docs/CURRENT_PHASE.md",
    "docs/PROJECT_COMPLETION_PLAN.md",
    "docs/PROJECT_MEMORY.md",
    "docs/ROADMAP.md",
    "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md",
)
RULE136_START = b"<!-- RULE136_STATUS_BLOCK_START -->\n"
RULE136_END = b"<!-- RULE136_STATUS_BLOCK_END -->\n"
RULE136_BLOCK_BYTES = 8_251
RULE136_BLOCK_SHA256 = "ADB1EBC7FEA07F9FD683A63C0396F04F2F9A55B21606C9128BDF248ED76119F9"
TIMELINE_PREFIX_BYTES = 1_685_239
TIMELINE_PREFIX_SHA256 = "8F6C595B7C03ACA13AF18A06B16B8173DAA569A1F51E20594BA81812759E57FC"
RULE161_START = b"<!-- RULE161_STATUS_BLOCK_START -->"
RULE161_END = b"<!-- RULE161_STATUS_BLOCK_END -->"
RULE161_BLOCK_BYTES = 13_983
RULE161_BLOCK_SHA256 = "C68228CF3B04232FD1299B6F67BB73ED019C44CAF675993F61B14AF0C8DA4F9E"
RULE161_TIMELINE_PREFIX_BYTES = 2_104_113
RULE161_TIMELINE_PREFIX_SHA256 = (
    "BD80AE12F451EC3D20CDD20F0FBE50C2981124D58F00B42245DB8F46E9F72437"
)
RULE160_START = b"<!-- RULE160_STATUS_BLOCK_START -->"
RULE160_END = b"<!-- RULE160_STATUS_BLOCK_END -->"
RULE160_BLOCK_BYTES = 15_771
RULE160_BLOCK_SHA256 = "9A8B6BFD5DDC5396017D55446E2AA6B9613A7B5F5544F01033126311862F1EE4"
RULE160_ACCEPTED_DOCUMENT_IDENTITIES = {
    "README.md": (
        1_028_005,
        "EE89CC7483A7D47BCEF78C09B46B1928AB75DF14859FE5EDA6C4D8BB40C4A8FE",
    ),
    "docs/CURRENT_PHASE.md": (
        1_451_008,
        "F932BCCFC514D05C387E69C250FE2849EA3E0177426C0C157A1902F386C48C24",
    ),
    "docs/PROJECT_COMPLETION_PLAN.md": (
        1_003_437,
        "7A6DEB4FC4FAFA0D7009FECF67B7109A2967C7A06ACBD00913928E6C91DE3698",
    ),
    "docs/PROJECT_MEMORY.md": (
        1_576_776,
        "7045ABDDD62FA5EF9EDF59B12DB344AB051559810454C6DE2D7282DF4E1EFA89",
    ),
    "docs/ROADMAP.md": (
        1_011_404,
        "8E25F80C96775B64D48E1DFF4D45E64E818E6F7867EBB1EF0EAF3EA353882F6B",
    ),
    "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md": (
        1_343_761,
        "794666CE8B1913F581B10BB3D7699C5CE1D23B75D1AFE6471191F36D94E4C4B7",
    ),
}
RULE165_START = b"<!-- RULE165_STATUS_BLOCK_START -->"
RULE165_END = b"<!-- RULE165_STATUS_BLOCK_END -->"
RULE165_BLOCK_BYTES = 16_692
RULE165_BLOCK_SHA256 = "96AEBB5AD196E49AACA5DC839A3D59B3DE2F8F8A1721D1C28E8DF9A0E0B98D59"
RULE165_TIMELINE_PREFIX_BYTES = 2_167_454
RULE165_TIMELINE_PREFIX_SHA256 = (
    "FD262B63F4513F4BA958B790B62B386A4DFF72F79EC544AC26A22FB044F837D9"
)
RULE164_START = b"<!-- RULE164_STATUS_BLOCK_START -->"
RULE164_END = b"<!-- RULE164_STATUS_BLOCK_END -->"
RULE164_BLOCK_BYTES = 16_386
RULE164_BLOCK_SHA256 = "99A712ED116F9A88909455243C2165AE0341B2B2CE20494F8EFD40B486A3EE52"
RULE164_ACCEPTED_DOCUMENT_IDENTITIES = {
    "README.md": (
        1_091_346,
        "365AD9E5A97565AA94C64C5787C7EE3C1FE9C53A91A020B276DE3A104E00DF1F",
    ),
    "docs/CURRENT_PHASE.md": (
        1_514_349,
        "A60895C3397D629FFB8DCB2269B08A07CB8033B1C9472C710A2E4DF9750F05C5",
    ),
    "docs/PROJECT_COMPLETION_PLAN.md": (
        1_066_778,
        "A9BF582BB862F0AAD0F788055F0A607295F045A4029264259ABB1E4AF3C5D6EC",
    ),
    "docs/PROJECT_MEMORY.md": (
        1_640_117,
        "82FEBAE74B15BBD0DFD8B9233F9BA4A726EC1C0947506135E87E6C499E737700",
    ),
    "docs/ROADMAP.md": (
        1_074_745,
        "785986123077D328536D09B9FA62C3D7D97A8EA9CBC3A5D1B096A573C81A3B47",
    ),
    "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md": (
        1_407_102,
        "910FE6A8E3F18E67390E1D32D4CDC5DC7869401FE7305324BC57104ED9511DBA",
    ),
}
RULE169_START = b"<!-- RULE169_STATUS_BLOCK_START -->"
RULE169_END = b"<!-- RULE169_STATUS_BLOCK_END -->"
RULE169_BLOCK_BYTES = 18_774
RULE169_BLOCK_SHA256 = "F2E64456E294638285E72EC317C7C2CDE0520F9502BFC29B696454C260DC34AB"
RULE169_TIMELINE_PREFIX_BYTES = 2_234_962
RULE169_TIMELINE_PREFIX_SHA256 = (
    "5B524EABEFD244EB4D90D55B44C3FAEB81FB4CC9D9AFAC943653DBCCA5A45981"
)
RULE168_START = b"<!-- RULE168_STATUS_BLOCK_START -->"
RULE168_END = b"<!-- RULE168_STATUS_BLOCK_END -->"
RULE168_BLOCK_BYTES = 15_266
RULE168_BLOCK_SHA256 = "3A062A873AB38E26161BA7D09D4658E0D7397FBAB5F37CA8306C8CB114B2F51A"
RULE169_CURRENT_DOCUMENT_IDENTITIES = {
    "README.md": (
        1_177_629,
        "F76766283733C5B407D9CA4CA713C54B5A2CE5EADA50C4D329DA72A7863AC7D3",
    ),
    "docs/CURRENT_PHASE.md": (
        1_600_632,
        "F7C10AAC4C12CB8EE695A0E184233F4C044F6BA44F1BB401B1B0A2F2495BA0F8",
    ),
    "docs/PROJECT_COMPLETION_PLAN.md": (
        1_153_061,
        "0063D8ED17DD92C9B9C947B7ABB725A01DF230213AA8331F5CAC427480D0C682",
    ),
    "docs/PROJECT_MEMORY.md": (
        1_726_400,
        "E67DDE90FBF6577499B9B6366522E8DA502CFAA06B66F9AD32102E56A2D070C9",
    ),
    "docs/ROADMAP.md": (
        1_161_028,
        "9722E43385C6E2BC4DF9C94B965A2C11D49CC8B95C9DC9F82854CDAAE5721855",
    ),
    "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md": (
        1_493_385,
        "2F3880369B241411AA91A957AAFC37FD0D06E7BADFD2B9AD35886B170D0CE400",
    ),
    "docs/timeline/PROJECT_TIMELINE.md": (
        2_253_737,
        "2BD779B0ACA7623BBFE4D04403B3B48F099FC5B9D47DF98D3C38523901479651",
    ),
}
RULE168_ACCEPTED_DOCUMENT_IDENTITIES = {
    "README.md": (
        1_158_854,
        "DE37E237AF47955B6670BDF8F0623B0C42A5592DAA53DA4EA1D01BDDDDBFB33E",
    ),
    "docs/CURRENT_PHASE.md": (
        1_581_857,
        "50A1B7BC9B2D02DD28C9D0AC9EDDF5E609852D5804934AE293F762625E50BA60",
    ),
    "docs/PROJECT_COMPLETION_PLAN.md": (
        1_134_286,
        "0B8AEA1D3A3076449457612CBF0D0EE065E09F588956C4F3DBAEC4F20E388362",
    ),
    "docs/PROJECT_MEMORY.md": (
        1_707_625,
        "421FAFC6142AC3AB5108246FA61D3AFFAD6B1FAF48EAF90F4CAB30946980C479",
    ),
    "docs/ROADMAP.md": (
        1_142_253,
        "72F2758A1D804D908587589818AB28487459DAD7827A5FEFCD9550C8482227BA",
    ),
    "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md": (
        1_474_610,
        "8E2D7F95789D046ACEFA627DE6055638A302E7A8C35AA1C2C1C08F094C46FBC5",
    ),
    "docs/timeline/PROJECT_TIMELINE.md": (
        RULE169_TIMELINE_PREFIX_BYTES,
        RULE169_TIMELINE_PREFIX_SHA256,
    ),
}


def test_entry_and_transport_bind_exact_case_sensitive_provider_origins() -> None:
    entry = _text("scripts/phase3d_rule99_public_official_document_text_entry.ps1")
    transport = _text("scripts/phase3d_rule99_public_official_document_text_transport.mjs")

    entry_normalized = entry.replace("\r\n", "\n")
    entry_map_start = entry_normalized.index("$LiveProviderOrigins = [ordered]@{")
    entry_map_end = entry_normalized.index("\n}", entry_map_start)
    entry_map = entry_normalized[entry_map_start:entry_map_end]
    entry_pairs = re.findall(
        r"^\s*([A-Z_]+)\s*=\s*'([^']+)'\s*$", entry_map, re.MULTILINE
    )
    assert len(entry_pairs) == len(LIVE_PROVIDER_ORIGINS)
    assert dict(entry_pairs) == LIVE_PROVIDER_ORIGINS
    assert "$LiveProviders = @('GITHUB_ACTIONS','MICROSOFT_AZURE_PIPELINES','AWS_CODEBUILD')" in entry
    assert "$LiveProviders -cnotcontains $Plan.provider_label" in entry
    assert "$Plan.product_label -cne $Plan.provider_label" in entry
    assert (
        "$Plan.canonical_origin -cne [string] $LiveProviderOrigins[$Plan.provider_label]"
        in entry
    )
    assert "$Plan.canonical_origin -cne $ExpectedOrigin" in entry

    transport_normalized = transport.replace("\r\n", "\n")
    transport_map_start = transport_normalized.index("const LIVE_PROVIDER_ORIGINS = new Map([")
    transport_map_end = transport_normalized.index("\n]);", transport_map_start)
    transport_map = transport_normalized[transport_map_start:transport_map_end]
    transport_pairs = re.findall(
        r'^\s*\["([A-Z_]+)",\s*"([^"]+)"\],?\s*$',
        transport_map,
        re.MULTILINE,
    )
    assert len(transport_pairs) == len(LIVE_PROVIDER_ORIGINS)
    assert dict(transport_pairs) == LIVE_PROVIDER_ORIGINS
    validate_plan = _function_block(transport, "validatePlan")
    assert "!LIVE_PROVIDERS.has(record.provider_label)" in validate_plan
    assert "record.product_label !== record.provider_label" in validate_plan
    assert (
        "record.canonical_origin !== LIVE_PROVIDER_ORIGINS.get(record.provider_label)"
        in validate_plan
    )


def test_entry_and_transport_plan_validators_bind_every_exact_record_schema() -> None:
    entry = _text("scripts/phase3d_rule99_public_official_document_text_entry.ps1")
    transport = _text("scripts/phase3d_rule99_public_official_document_text_transport.mjs")
    schemas = {
        "Request": "mrie.rule99.public_official_document_text.request.v1",
        "Response": "mrie.rule99.public_official_document_text.response_metadata.v1",
        "ReturnedText": "mrie.rule99.public_official_document_text.returned_text.v1",
        "Outcome": ENTRY_OUTCOME_SCHEMA,
    }
    transport_names = {
        "Request": "REQUEST_SCHEMA",
        "Response": "RESPONSE_SCHEMA",
        "ReturnedText": "RETURNED_TEXT_SCHEMA",
        "Outcome": "ENTRY_OUTCOME_SCHEMA",
    }
    plan_members = {
        "Request": "request_schema",
        "Response": "response_schema",
        "ReturnedText": "returned_text_schema",
        "Outcome": "outcome_schema",
    }
    for name, schema in schemas.items():
        assert f"${name}Schema = '{schema}'" in entry
        assert f"$Plan.{plan_members[name]} -cne ${name}Schema" in entry
        assert f'const {transport_names[name]} = "{schema}";' in transport

    for suffix in ("V2", "V3"):
        version = suffix[-1]
        schema = f"mrie.rule99.public_official_document_text.terminal.v{version}"
        assert f"$TerminalSchema{suffix} = '{schema}'" in entry
        assert f'const TERMINAL_SCHEMA_{suffix} = "{schema}";' in transport
    assert "$Plan.terminal_schema -cne $Contract.terminal_schema" in entry

    assert "schema=$OutcomeSchema" in entry
    validate_plan = _function_block(transport, "validatePlan")
    validate_outcome = _function_block(transport, "validateEntryOutcome")
    for name, member in plan_members.items():
        assert f"record.{member} !== {transport_names[name]}" in validate_plan
    assert "record.terminal_schema !== config.terminalSchema" in validate_plan
    assert "record.schema !== ENTRY_OUTCOME_SCHEMA" in validate_outcome

    runner = transport[
        transport.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    assert "returnedTextSchema: plan.returned_text_schema" in runner
    terminal = _function_block(transport, "buildTerminalRecord")
    assert "returned_text_schema: binding.returnedTextSchema" in terminal


def test_source_identifier_is_computed_once_and_crossbound_through_intent_and_terminal() -> None:
    entry = _text(ENTRY)
    transport = _text(TRANSPORT)
    runner = transport[
        transport.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    _ordered(
        runner,
        "const sourceIdentifierSha256 = upperSha256(",
        'Buffer.from(plan.canonical_uri, "utf8")',
        '"PREFLIGHT_SOURCE_IDENTIFIER"',
        "sourceIdentifierSha256,",
        "sourceIdentifierSha256: binding.sourceIdentifierSha256",
    )
    assert runner.count("const sourceIdentifierSha256 = upperSha256(") == 1
    assert runner.count("sourceIdentifierSha256: binding.sourceIdentifierSha256") == 1
    assert (
        "source_identifier_sha256=(Get-MrieUpperSha256 "
        "($Utf8NoBomStrict.GetBytes([string] $Plan.canonical_uri)) "
        "$WorkDeadlineMilliseconds)"
    ) in entry
    outcome_reader = _function_block(transport, "readOutcomeArtifacts")
    terminal = _function_block(transport, "buildTerminalRecord")
    assert (
        "intentRecord.source_identifier_sha256 !== binding.sourceIdentifierSha256"
        in outcome_reader
    )
    assert "source_identifier_sha256: result.sourceIdentifierSha256" in terminal


def test_live_retrieval_clock_disclosure_is_exact_and_crossbound() -> None:
    entry = _text("scripts/phase3d_rule99_public_official_document_text_entry.ps1")
    transport = _text("scripts/phase3d_rule99_public_official_document_text_transport.mjs")

    entity_reader = _function_block(entry, "Read-MrieExactEntityBytes")
    _ordered(
        entity_reader,
        "$script:RetrievalTime = [DateTimeOffset]::UtcNow",
        "$script:RetrievalTimeDisposition = 'CAPTURED_IMMEDIATELY_AFTER_PROVED_ENTITY_EOF'",
        "$script:RetrievalClockAssurance = 'UNAUTHENTICATED_HOST_WALL_CLOCK'",
        "$script:ContactPhase = 'ENTITY_EOF_COMPLETED'",
    )

    validate_outcome = _function_block(transport, "validateEntryOutcome")
    terminal_builder = _function_block(transport, "buildTerminalRecord")
    assert (
        'record.retrieval_clock_assurance !== "UNAUTHENTICATED_HOST_WALL_CLOCK"'
        in validate_outcome
    )
    assert (
        "retrieval_clock_assurance: outcome.retrieval_clock_assurance"
        in terminal_builder
    )


def test_transport_retrieval_freshness_refusal_pairing_matches_entry_order() -> None:
    transport = _text(TRANSPORT)
    validate_outcome = _function_block(transport, "validateEntryOutcome")
    pre_freshness_refusals = _js_array_literals(
        validate_outcome, "const exactPreFreshnessRefusal = new Set(["
    )
    assert pre_freshness_refusals == (
        "COOPERATIVE_DEADLINE_EXPIRED",
        "MALFORMED_UTF8",
        "UTF8_BOM_REFUSED",
    )
    _ordered(
        validate_outcome,
        'parseExactUtcTicks(record.retrieval_time_utc, "ENTRY_OUTCOME_RETRIEVAL_TIME")',
        "const retrievalOutsideFreshnessWindow =",
        "record.retrieval_time_utc < binding.freshnessNotBefore",
        "record.retrieval_time_utc > binding.freshnessNotAfter",
        "const exactPreFreshnessRefusal = new Set([",
        "]).has(record.refusal_code)",
        "(success && retrievalOutsideFreshnessWindow)",
        "(!success && retrievalOutsideFreshnessWindow &&",
        'record.refusal_code !== "FRESHNESS_POLICY_REFUSED"',
        "!exactPreFreshnessRefusal)",
        "(!success && !retrievalOutsideFreshnessWindow &&",
        'record.refusal_code === "FRESHNESS_POLICY_REFUSED")',
        'throw refuse("ENTRY_OUTCOME_RETRIEVAL_TUPLE_MISMATCH")',
    )


def test_transport_collision_membership_matches_all_bound_paths_exactly() -> None:
    transport = _text("scripts/phase3d_rule99_public_official_document_text_transport.mjs")
    validate_plan = _function_block(transport, "validatePlan")
    plan_keys = _js_array_literals(validate_plan, "const keys = [")
    assert len(plan_keys) == len(RULE170_PLAN_KEYS)
    assert set(plan_keys) == RULE170_PLAN_KEYS
    for diagnostic_key in PLAN_KEYS - RULE170_PLAN_KEYS:
        assert f'"{diagnostic_key}"' in validate_plan
    assert "if (config.diagnosticEnabled)" in validate_plan

    expected_marker = validate_plan.index("const expected = {")
    expected_opening = validate_plan.index("{", expected_marker)
    expected_region = _balanced_region(
        validate_plan, expected_opening, "{", "}", powershell=False
    )
    expected_path_keys = tuple(
        re.findall(r"(?m)^    ([a-z_]+):", expected_region)
    )
    assert len(expected_path_keys) == len(RULE170_PATH_BINDING_KEYS)
    assert set(expected_path_keys) == set(RULE170_PATH_BINDING_KEYS)
    assert "expected.diagnostic_stderr_path" in validate_plan
    assert "expected.diagnostic_stderr_pending_path" in validate_plan

    marker = validate_plan.index("const collisionPathKeys = [")
    opening = validate_plan.index("[", marker)
    region = _balanced_region(
        validate_plan, opening, "[", "]", powershell=False
    )
    collision_keys = tuple(re.findall(r'"([a-z_]+)"', region))
    assert len(collision_keys) == len(RULE170_PATH_BINDING_KEYS)
    assert set(collision_keys) == set(RULE170_PATH_BINDING_KEYS)
    assert (
        'collisionPathKeys.push("diagnostic_stderr_path", '
        '"diagnostic_stderr_pending_path")' in re.sub(r"\s+", " ", validate_plan)
    )


def test_deadline_epoch_values_algebra_and_entry_http_cap_are_exact() -> None:
    entry = _text("scripts/phase3d_rule99_public_official_document_text_entry.ps1")
    transport = _text("scripts/phase3d_rule99_public_official_document_text_transport.mjs")

    for token in (
        "const PRESPAWN_DEADLINE_MS = 30_000;",
        "const HOST_CANCELLATION_MS = 240_000;",
        "const TERMINATION_OBSERVATION_MS = 270_000;",
        "const OUTER_DEADLINE_MS = 300_000;",
    ):
        assert token in transport
    validate_plan = _function_block(transport, "validatePlan")
    for token in (
        "record.http_deadline_seconds < 1",
        "record.http_deadline_seconds > 120",
        "record.preflight_deadline_seconds !== 30",
        "record.entry_work_deadline_seconds !== 180",
        "record.entry_publication_deadline_seconds !== 210",
        "record.host_cancellation_deadline_seconds !== 240",
        "record.host_termination_deadline_seconds !== 270",
        "record.publication_reserve_seconds !== 30",
        "record.termination_reserve_seconds !== 30",
        "record.outer_deadline_seconds !== 300",
        "record.entry_publication_deadline_seconds - record.entry_work_deadline_seconds !==",
        "record.preflight_deadline_seconds + record.entry_publication_deadline_seconds !==",
        "record.host_termination_deadline_seconds - record.host_cancellation_deadline_seconds !==",
        "record.outer_deadline_seconds - record.host_termination_deadline_seconds !== 30",
    ):
        assert token in validate_plan

    terminal_builder = _function_block(transport, "buildTerminalRecord")
    assert (
        '"TRANSPORT_PHASES_SINGLE_PERFORMANCE_EPOCH / " +'
        in terminal_builder
    )
    assert (
        '"ENTRY_PHASES_SEPARATE_ENTRY_STOPWATCH_BOUNDED_BY_HOST_CANCELLATION"'
        in terminal_builder
    )
    for token in (
        "entry_publication_deadline_seconds: binding.entryPublicationDeadlineSeconds,",
        "entry_work_deadline_seconds: binding.entryWorkDeadlineSeconds,",
        "host_cancellation_deadline_seconds: binding.hostCancellationDeadlineSeconds,",
        "host_termination_deadline_seconds: binding.hostTerminationDeadlineSeconds,",
        "outer_deadline_seconds: binding.outerDeadlineSeconds,",
        "preflight_deadline_seconds: binding.preflightDeadlineSeconds,",
    ):
        assert token in terminal_builder

    assert "$PublicationDeadlineMilliseconds = 210000L" in entry
    assert "$WorkDeadlineMilliseconds = 180000L" in entry
    plan_validator = _function_block(entry, "Assert-MriePlan")
    for token in (
        "$Plan.http_deadline_seconds -lt 1L -or $Plan.http_deadline_seconds -gt 120L",
        "$Plan.application_retry_count -ne 0L -or $Plan.preflight_deadline_seconds -ne 30L -or",
        "$Plan.entry_work_deadline_seconds -ne 180L -or $Plan.entry_publication_deadline_seconds -ne 210L -or",
        "$Plan.host_cancellation_deadline_seconds -ne 240L -or $Plan.host_termination_deadline_seconds -ne 270L -or",
    ):
        assert token in plan_validator
    http_deadline_sequence = (
        "Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'HTTP_BODY_TIMER_START_IMMEDIATELY_BEFORE'",
        "$RequestedHttpDeadline = $Stopwatch.ElapsedMilliseconds + ([int64] $Plan.http_deadline_seconds * 1000L)",
        "$script:HttpDeadlineMilliseconds = [Math]::Min($WorkDeadlineMilliseconds, $RequestedHttpDeadline)",
        "$HttpRemaining = $HttpDeadlineMilliseconds - $Stopwatch.ElapsedMilliseconds",
        "if ($HttpRemaining -le 0L) { throw (New-MrieStageARefusal 'HTTP_BODY_DEADLINE_EXPIRED') }",
        "$Cancellation.CancelAfter([int] [Math]::Min($HttpRemaining, [int]::MaxValue))",
        "Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'HTTP_BODY_TIMER_START_IMMEDIATELY_AFTER'",
    )
    for token in http_deadline_sequence:
        assert entry.count(token) == 1
    _ordered(entry, *http_deadline_sequence)


def test_entry_sha256_helper_requires_and_propagates_governing_deadlines() -> None:
    entry = _text("scripts/phase3d_rule99_public_official_document_text_entry.ps1")
    helper = _function_block(entry, "Get-MrieUpperSha256")

    assert "param([byte[]] $Bytes, [int64] $DeadlineMilliseconds)" in helper
    _ordered(
        helper,
        "$LocalFailure = $null",
        "try { Assert-MrieStageADeadline $DeadlineMilliseconds 'SHA256_BEFORE' }",
        "catch { $LocalFailure = $_ }",
        "if ($null -eq $LocalFailure)",
        "[System.Security.Cryptography.SHA256]::Create()",
        "$Hasher.ComputeHash($Bytes)",
        "catch { $LocalFailure = $_ }",
        "Close-MrieStageADisposable",
        "try { Assert-MrieStageADeadline $DeadlineMilliseconds 'SHA256_AFTER' }",
        "catch { if ($null -eq $LocalFailure) { $LocalFailure = $_ } }",
        "if ($null -ne $LocalFailure) { throw $LocalFailure }",
        "return $Result",
    )
    assert helper.count("catch { $LocalFailure = $_ }") == 2
    for call in (
        "$Hash = Get-MrieUpperSha256 $Bytes $DeadlineMilliseconds",
        "$ExpectedHash = Get-MrieUpperSha256 $Bytes $PublicationDeadlineMilliseconds",
        "source_identifier_sha256=(Get-MrieUpperSha256 ($Utf8NoBomStrict.GetBytes([string] $Plan.canonical_uri)) $WorkDeadlineMilliseconds)",
    ):
        assert call in entry
    assert entry.count("Get-MrieUpperSha256") == 4


def test_entry_http_wait_and_entity_text_validation_preserve_primary() -> None:
    source = _text(ENTRY)
    wait = _function_block(source, "Wait-MrieHttpTask")
    task_canceled_catch = (
        "catch [System.Threading.Tasks.TaskCanceledException] "
        "{ throw (New-MrieStageARefusal 'HTTP_BODY_DEADLINE_EXPIRED') }"
    )
    operation_canceled_catch = (
        "catch [System.OperationCanceledException] "
        "{ throw (New-MrieStageARefusal 'HTTP_BODY_DEADLINE_EXPIRED') }"
    )
    _ordered(
        wait,
        "$StagePrefix = $null",
        "switch -CaseSensitive ($Stage)",
        "'SEND' { $StagePrefix = 'HTTP_SEND'; break }",
        "'RESPONSE_STREAM_ACQUIRE' { $StagePrefix = 'HTTP_RESPONSE_STREAM_ACQUIRE'; break }",
        "'ENTITY_READ' { $StagePrefix = 'HTTP_ENTITY_READ'; break }",
        "'ENTITY_EOF_READ' { $StagePrefix = 'HTTP_ENTITY_EOF_READ'; break }",
        "default { throw (New-MrieStageARefusal 'HTTP_TASK_STAGE_REFUSED') }",
        "$Primary = $null",
        "($Stage + '_WORK_BEFORE')",
        "catch { $Primary = $_ }",
        "if ($null -eq $Primary)",
        "$WaitFailed = $false",
        "$Task.Wait([int] [Math]::Min($Remaining, [int]::MaxValue))",
        "catch { $WaitFailed = $true; $Completed = $true }",
        "$Task.GetAwaiter().GetResult()",
        task_canceled_catch,
        operation_canceled_catch,
        "catch { throw (New-MrieStageARefusal ($StagePrefix + '_TASK_RESULT_REFUSED')) }",
        "if ($WaitFailed) { throw (New-MrieStageARefusal ($StagePrefix + '_TASK_WAIT_REFUSED')) }",
        "catch { $Primary = $_ }",
        "($Stage + '_WORK_AFTER')",
        "catch { if ($null -eq $Primary) { $Primary = $_ } }",
        "$Stopwatch.ElapsedMilliseconds -ge $HttpDeadlineMilliseconds",
        "($null -ne $Cancellation -and $Cancellation.IsCancellationRequested)",
        "if ($null -ne $Cancellation -and -not $Cancellation.IsCancellationRequested) { $Cancellation.Cancel() }",
        "catch { if ($null -eq $Primary) { $Primary = $_ } }",
        "if ($null -ne $Primary) { throw $Primary }",
        "return $Result",
    )
    assert wait.count(task_canceled_catch) == 1
    assert wait.count(operation_canceled_catch) == 1
    assert wait.count("catch { $Primary = $_ }") == 2
    assert wait.count("catch { if ($null -eq $Primary) { $Primary = $_ } }") == 2
    assert wait.count("switch -CaseSensitive ($Stage)") == 1
    assert wait.count("HTTP_TASK_STAGE_REFUSED") == 1
    assert wait.count("_TASK_WAIT_REFUSED") == 1
    assert wait.count("_TASK_RESULT_REFUSED") == 1
    assert "$WaitFailure" not in wait
    assert "catch { $WaitFailed = $true; $Completed = $true }" in wait

    entity = _function_block(source, "Read-MrieExactEntityBytes")
    _ordered(
        entity,
        "$script:RetrievalTime = [DateTimeOffset]::UtcNow",
        "$TextValidationFailure = $null",
        "ENTITY_TEXT_VALIDATION_IMMEDIATELY_BEFORE",
        "catch { $TextValidationFailure = $_ }",
        "if ($null -eq $TextValidationFailure)",
        "UTF8_BOM_REFUSED",
        "$Utf8NoBomStrict.GetString($Bytes)",
        "catch { $TextValidationFailure = $_ }",
        "ENTITY_TEXT_VALIDATION_IMMEDIATELY_AFTER",
        "catch { if ($null -eq $TextValidationFailure) { $TextValidationFailure = $_ } }",
        "if ($null -ne $TextValidationFailure) { throw $TextValidationFailure }",
        "return $Bytes",
    )
    assert entity.count("catch { $TextValidationFailure = $_ }") == 2


def test_content_type_parameters_are_exactly_bounded_and_unknowns_refuse() -> None:
    entry = _text("scripts/phase3d_rule99_public_official_document_text_entry.ps1")
    tokens = (
        "$MediaParameters = @($Media.Parameters)",
        "$MediaParameters.Length -gt 1",
        "$MediaParameters.Length -eq 1",
        "$MediaParameters[0].Name -cne 'charset'",
        "([string] $MediaParameters[0].Value).Trim('\"') -cne 'utf-8'",
        "$Media.CharSet.Trim('\"') -cne 'utf-8'",
        "New-MrieStageARefusal 'CONTENT_TYPE_PARAMETER_REFUSED'",
    )
    for token in tokens:
        assert token in entry
    _ordered(entry, *tokens)


def _bytes(relative: str) -> bytes:
    return (ROOT / relative).read_bytes()


def _text(path: Path | str) -> str:
    candidate = ROOT / path if isinstance(path, str) else path
    raw = candidate.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert b"\x00" not in raw
    assert b"\r" not in raw
    assert raw.endswith(b"\n")
    return raw.decode("utf-8", errors="strict")


def _identity(relative: str) -> tuple[int, str]:
    raw = _bytes(relative)
    return len(raw), hashlib.sha256(raw).hexdigest().upper()


def _remove_synchronized_status_block(raw: bytes, rule: int) -> bytes:
    start_marker = f"<!-- RULE{rule}_STATUS_BLOCK_START -->".encode("ascii")
    end_marker = f"<!-- RULE{rule}_STATUS_BLOCK_END -->".encode("ascii")
    assert raw.count(start_marker) == 1
    assert raw.count(end_marker) == 1
    start = raw.index(start_marker)
    marker_end = raw.index(end_marker, start) + len(end_marker)
    assert raw[marker_end : marker_end + 2] == b"\n\n"
    return raw[:start] + raw[marker_end + 2 :]


def _unique_span(source: str, start_token: str, end_token: str) -> str:
    assert source.count(start_token) == 1, start_token
    start = source.index(start_token)
    assert source.count(end_token, start + len(start_token)) == 1, end_token
    end = source.index(end_token, start + len(start_token))
    return source[start:end]


def _function_block(source: str, name: str) -> str:
    pattern = re.compile(rf"(?m)^(?:async\s+)?function\s+{re.escape(name)}\b")
    matches = list(pattern.finditer(source))
    assert len(matches) == 1, name
    start = matches[0].start()
    opening = source.index("{", matches[0].end())
    region = _balanced_region(
        source,
        opening,
        "{",
        "}",
        powershell="$ErrorActionPreference" in source,
    )
    return source[start : opening + len(region)]


def _ordered(source: str, *tokens: str) -> None:
    cursor = -1
    for token in tokens:
        position = source.find(token, cursor + 1)
        assert position > cursor, token
        cursor = position


def _balanced_region(
    source: str,
    opening: int,
    opening_character: str,
    closing_character: str,
    *,
    powershell: bool,
) -> str:
    assert source[opening] == opening_character
    depth = 0
    quote: str | None = None
    escaped = False
    index = opening
    while index < len(source):
        character = source[index]
        following = source[index + 1] if index + 1 < len(source) else ""
        if quote is not None:
            if powershell and quote == "'" and character == "'" and following == "'":
                index += 2
                continue
            if escaped:
                escaped = False
            elif (powershell and quote == '"' and character == "`") or (
                not powershell and character == "\\"
            ):
                escaped = True
            elif character == quote:
                quote = None
            index += 1
            continue
        if character in {"'", '"'} or (not powershell and character == "`"):
            quote = character
        elif character == opening_character:
            depth += 1
        elif character == closing_character:
            depth -= 1
            if depth == 0:
                return source[opening : index + 1]
        index += 1
    raise AssertionError("unbalanced source region")


def _ps_array_literals(source: str, assignment: str) -> tuple[str, ...]:
    assert source.count(assignment) == 1, assignment
    marker = source.index(assignment)
    opening = source.index("(", marker + len(assignment) - 1)
    region = _balanced_region(source, opening, "(", ")", powershell=True)
    return tuple(value.replace("''", "'") for value in re.findall(r"'((?:''|[^'])*)'", region))


def _js_array_literals(source: str, assignment: str) -> tuple[str, ...]:
    assert source.count(assignment) == 1, assignment
    marker = source.index(assignment)
    opening = source.index("[", marker + len(assignment) - 1)
    region = _balanced_region(source, opening, "[", "]", powershell=False)
    return tuple(re.findall(r'"([^"\\]*)"', region))


def _ps_hashtable_keys(source: str, assignment: str) -> tuple[str, ...]:
    assert source.count(assignment) == 1, assignment
    marker = source.index(assignment)
    opening = source.index("{", marker + len(assignment) - 1)
    region = _balanced_region(source, opening, "{", "}", powershell=True)
    return tuple(
        re.findall(r"(?m)(?:^|[;{\n])\s*([A-Za-z][A-Za-z0-9_]*)\s*=", region)
    )


def _extract_js_string_constant(source: str, name: str) -> str:
    pattern = re.compile(
        rf'(?m)^const\s+{re.escape(name)}\s*=\s*(?:\n\s*)?"([^"]+)";'
    )
    matches = pattern.findall(source)
    assert len(matches) == 1, name
    return matches[0]


def _extract_js_integer_constant(source: str, name: str) -> int:
    pattern = re.compile(rf"(?m)^const\s+{re.escape(name)}\s*=\s*([0-9_]+);$")
    matches = pattern.findall(source)
    assert len(matches) == 1, name
    return int(matches[0].replace("_", ""))


def _assert_tight_order(source: str, tokens: tuple[str, ...], maximum_gap: int) -> None:
    cursor = -1
    for token in tokens:
        position = source.find(token, cursor + 1)
        assert position > cursor, token
        if cursor >= 0:
            assert position - cursor <= maximum_gap, (tokens, source[cursor:position])
        cursor = position


def test_frozen_source_fixture_and_gate_identities() -> None:
    for relative, expected in FROZEN_IDENTITIES.items():
        assert _identity(relative) == expected


def test_current_governance_whole_file_identities_are_exact() -> None:
    for relative, expected in RULE180_CURRENT_GOVERNANCE_IDENTITIES.items():
        assert _identity(relative) == expected


def test_rule148_closed_refusal_evidence_remains_byte_exact_and_immutable() -> None:
    expected_directories = {"capture", "evidence", "temp", "work"}
    expected_files = {
        "capture/stderr.bin": (
            35,
            "0FD9FCF15D1A58C19DE16CBFD3AE2C68978623BD591754776676A0AEAC6AADA8",
        ),
        "capture/stdout.bin": (
            0,
            "E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855",
        ),
        "evidence/entry-outcome.json": (
            1_011,
            "AFD451569EDA24CDB0A72AE0D3D4BB651BC7C3EDB9CEC2BD311A693E07DEB771",
        ),
        "evidence/terminal.json": (
            5_367,
            "6855ADB919F29599D954A35E7A406D13226553398126948E1FC5877A2410872A",
        ),
    }
    actual_directories = {
        path.relative_to(RULE148_ACTION_ROOT).as_posix()
        for path in RULE148_ACTION_ROOT.rglob("*")
        if path.is_dir()
    }
    actual_files = {
        path.relative_to(RULE148_ACTION_ROOT).as_posix()
        for path in RULE148_ACTION_ROOT.rglob("*")
        if path.is_file()
    }
    assert actual_directories == expected_directories
    assert actual_files == set(expected_files)
    for relative, expected in expected_files.items():
        raw = (RULE148_ACTION_ROOT / relative).read_bytes()
        assert (len(raw), hashlib.sha256(raw).hexdigest().upper()) == expected
    plan = RULE148_PLAN.read_bytes()
    assert (len(plan), hashlib.sha256(plan).hexdigest().upper()) == (
        7_569,
        "A17DD97DC783F7CDD5F91F3855B52B5404BDFAED0B65FEAB1104BAADB77A667D",
    )
    assert (RULE148_ACTION_ROOT / "capture" / "stderr.bin").read_bytes() == (
        b"ENTRY_OUTCOME_CROSSBINDING_MISMATCH"
    )
    assert (RULE148_ACTION_ROOT / "capture" / "stdout.bin").read_bytes() == b""
    outcome_raw = (RULE148_ACTION_ROOT / "evidence" / "entry-outcome.json").read_bytes()
    terminal_raw = (RULE148_ACTION_ROOT / "evidence" / "terminal.json").read_bytes()
    outcome = json.loads(outcome_raw.decode("ascii"))
    terminal = json.loads(terminal_raw.decode("ascii"))
    for raw, record in ((outcome_raw, outcome), (terminal_raw, terminal)):
        assert raw == (
            json.dumps(record, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode(
                "ascii"
            )
            + b"\n"
        )
    assert outcome["schema"] == "mrie.rule99.public_official_document_text.entry_outcome.v1"
    assert outcome["entry_status"] == "ENTRY_REFUSED"
    assert outcome["refusal_code"] == "UNKNOWN_ENVIRONMENT_NAME"
    assert outcome["entry_sha256"] == "NOT_APPLICABLE"
    assert outcome["transport_sha256"] == "NOT_APPLICABLE"
    assert terminal["schema"] == "mrie.rule99.public_official_document_text.terminal.v1"
    assert terminal["status"] == "REFUSED"
    assert terminal["refusal_code"] == "ENTRY_OUTCOME_CROSSBINDING_MISMATCH"
    assert terminal["outcome_sha256"] == expected_files["evidence/entry-outcome.json"][1]


def test_rule155_closed_refusal_evidence_remains_byte_exact_and_terminal_v1() -> None:
    expected_directories = {"capture", "evidence", "temp", "work"}
    expected_files = {
        "capture/stderr.bin": (
            21,
            "750DBE046F23044D9B9D453B57D98DE806064ACC6AF10E4FF0CCE7F8CA6EF9FD",
        ),
        "capture/stdout.bin": (
            0,
            "E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855",
        ),
        "evidence/terminal.json": (
            5_076,
            "C4BA314F8426BEF0B7EE51F7727705C692C5582239E10FFB433B4861521B3B54",
        ),
    }
    actual_directories = {
        path.relative_to(RULE155_ACTION_ROOT).as_posix()
        for path in RULE155_ACTION_ROOT.rglob("*")
        if path.is_dir()
    }
    actual_files = {
        path.relative_to(RULE155_ACTION_ROOT).as_posix()
        for path in RULE155_ACTION_ROOT.rglob("*")
        if path.is_file()
    }
    assert actual_directories == expected_directories
    assert actual_files == set(expected_files)
    for relative, expected in expected_files.items():
        raw = (RULE155_ACTION_ROOT / relative).read_bytes()
        assert (len(raw), hashlib.sha256(raw).hexdigest().upper()) == expected

    plan = RULE154_PLAN.read_bytes()
    assert (len(plan), hashlib.sha256(plan).hexdigest().upper()) == (
        7_570,
        "A19DF04FB7CE723E1FE3F83929D43E9149AEA1BA4D06E2F089E60AAE22F32E82",
    )
    assert (RULE155_ACTION_ROOT / "capture" / "stderr.bin").read_bytes() == (
        b"ENTRY_OUTCOME_MISSING"
    )
    assert (RULE155_ACTION_ROOT / "capture" / "stdout.bin").read_bytes() == b""

    terminal_raw = (RULE155_ACTION_ROOT / "evidence" / "terminal.json").read_bytes()
    terminal = json.loads(terminal_raw.decode("ascii"))
    assert terminal_raw == (
        json.dumps(terminal, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode(
            "ascii"
        )
        + b"\n"
    )
    assert set(terminal) == TERMINAL_V1_KEYS
    assert terminal["schema"] == "mrie.rule99.public_official_document_text.terminal.v1"
    assert terminal["status"] == "REFUSED"
    assert terminal["refusal_code"] == "ENTRY_OUTCOME_MISSING"
    assert terminal["entry_status"] == "ENTRY_OUTCOME_UNAVAILABLE"
    assert terminal["outcome_validation_disposition"] == (
        "OUTCOME_OR_ARTIFACT_VALIDATION_FAILED"
    )
    assert terminal["cleanup_disposition"] == "CLEANUP_FAILURE"
    assert terminal["terminal_ownership"] == "OUTER_TRANSPORT_SOLE_OWNER"
    assert terminal["action_id"] == "6c9b2ff520fe1a0433b9e0cf2cdfc107"
    assert terminal["attempt"] == "attempt-000001"
    for v2_only in TERMINAL_V2_KEYS - TERMINAL_V1_KEYS:
        assert v2_only not in terminal


def test_fixture_is_exact_one_lf_canonical_ascii_json() -> None:
    raw = FIXTURE.read_bytes()
    assert len(raw) == 352
    assert hashlib.sha256(raw).hexdigest().upper() == FROZEN_IDENTITIES[
        "tests/fixtures/phase3d_rule99_public_official_document_text_inert_response.v1.json"
    ][1]
    assert raw.endswith(b"\n") and not raw.endswith(b"\n\n")
    assert all(32 <= value <= 126 for value in raw[:-1])
    fixture = json.loads(raw.decode("ascii"))
    expected = {
        "body_chunks": [
            [77, 82, 73, 69, 32, 73, 78, 69, 82, 84, 10],
            [78, 79, 32, 67, 79, 78, 84, 65, 67, 84, 10],
        ],
        "content_encoding": "",
        "content_length": 22,
        "content_range": "",
        "content_type": "text/plain; charset=utf-8",
        "http_version": "1.1",
        "location": "",
        "schema": "mrie.rule99.public_official_document_text.inert_response.v1",
        "status_code": 200,
        "trailer": "",
        "transfer_encoding": "",
    }
    assert fixture == expected
    assert list(fixture) == sorted(fixture)
    assert raw == (
        json.dumps(fixture, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode("ascii")
        + b"\n"
    )
    payload = bytes(value for chunk in fixture["body_chunks"] for value in chunk)
    assert payload == b"MRIE INERT\nNO CONTACT\n"
    assert len(payload) == fixture["content_length"]


def test_transport_internal_entry_and_fixture_pins_match_actual_bytes() -> None:
    source = _text(TRANSPORT)
    entry_source = _text(ENTRY)
    entry_identity = _identity(
        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"
    )
    entry_pin = _extract_js_string_constant(source, "EXPECTED_ENTRYPOINT_SHA256")
    assert entry_pin == entry_identity[1]
    assert source.count(entry_pin) == 1
    assert source.count("const EXPECTED_ENTRYPOINT_SHA256 =") == 1
    assert source.count("const EXPECTED_ENTRYPOINT_BYTES =") == 1
    assert "DD18015775DBE0529377B4BF63846B942F946D8EE54D0E92F852A92186DD3B0D" not in source
    assert _extract_js_string_constant(source, "EXPECTED_FIXTURE_SHA256") == _identity(
        "tests/fixtures/phase3d_rule99_public_official_document_text_inert_response.v1.json"
    )[1]
    assert _extract_js_integer_constant(source, "EXPECTED_ENTRYPOINT_BYTES") == entry_identity[0]
    assert _extract_js_integer_constant(source, "EXPECTED_FIXTURE_BYTES") == _identity(
        "tests/fixtures/phase3d_rule99_public_official_document_text_inert_response.v1.json"
    )[0]
    plan = _function_block(source, "validatePlan")
    for token in (
        "record.entry_sha256 !== identities.entry.sha256",
        "record.entry_byte_count !== identities.entry.size",
        "record.transport_sha256 !== identities.transport.sha256",
        "record.transport_byte_count !== identities.transport.size",
        "record.fixture_sha256 !== identities.fixture.sha256",
        "record.fixture_byte_count !== identities.fixture.size",
    ):
        assert plan.count(token) == 1
    entry_main = _unique_span(entry_source, "$Plan = [ordered]@{", "catch {\n    $Failure = $_")
    _ordered(
        entry_main,
        "$PlanIdentity = Read-MrieBoundedDirectFile",
        "$Plan = ConvertFrom-MrieStageACanonicalJsonBytes",
        "$Validated = Assert-MriePlan",
        "$EntryIdentity = Read-MrieBoundedDirectFile $EntryPath",
        "$TransportIdentity = Read-MrieBoundedDirectFile $TransportPath",
        "$EntryIdentity.byte_count -ne [int64] $Plan.entry_byte_count",
        "$TransportIdentity.byte_count -ne [int64] $Plan.transport_byte_count",
    )


# RULE212_TRANSPORT_PREDECESSOR_HELPER_START
RULE209_ACCEPTED_CURRENT_TRANSPORT_IDENTITY = (
    149_944,
    "DA31BD4170E826557E1D7D8A767E4B30818C2D57DE43B8C032E4C588CC8202D8",
)


def _rule212_reconstructed_rule209_transport() -> bytes:
    raw = _rule215_reconstructed_rule212_transport()
    assert _identity(
        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"
    ) == FROZEN_IDENTITIES[
        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"
    ]
    current = br'''  const environment = Object.freeze({
    MRIE_RULE99_STAGEA_ACTION_ID: actionId,
    MRIE_RULE99_STAGEA_ATTEMPT: attempt,
    MRIE_RULE99_STAGEA_ENTRY_PATH: ENTRYPOINT,
    MRIE_RULE99_STAGEA_ENTRY_SHA256: entry.sha256,
    MRIE_RULE99_STAGEA_MODE: mode,
    MRIE_RULE99_STAGEA_PLAN_PATH: expectedPlanPath,
    MRIE_RULE99_STAGEA_PLAN_SHA256: planSha256,
    MRIE_RULE99_STAGEA_TRANSPORT_PATH: EXPECTED_TRANSPORT_SOURCE,
    MRIE_RULE99_STAGEA_TRANSPORT_SHA256: transport.sha256,
    Path: "",
    PATHEXT: "",
    PSExecutionPolicyPreference: "Bypass",
    PSModulePath: "",
    SystemDrive: "C:",
    SystemRoot: "C:\\Windows",
    TEMP: paths.tempRoot,
    TMP: paths.tempRoot,
  });
'''
    predecessor = br'''  const childEnvironmentPairs = Object.freeze([
    Object.freeze(["MRIE_RULE99_STAGEA_ACTION_ID", actionId]),
    Object.freeze(["MRIE_RULE99_STAGEA_ATTEMPT", attempt]),
    Object.freeze(["MRIE_RULE99_STAGEA_ENTRY_PATH", ENTRYPOINT]),
    Object.freeze(["MRIE_RULE99_STAGEA_ENTRY_SHA256", entry.sha256]),
    Object.freeze(["MRIE_RULE99_STAGEA_MODE", mode]),
    Object.freeze(["MRIE_RULE99_STAGEA_PLAN_PATH", expectedPlanPath]),
    Object.freeze(["MRIE_RULE99_STAGEA_PLAN_SHA256", planSha256]),
    Object.freeze(["MRIE_RULE99_STAGEA_TRANSPORT_PATH", EXPECTED_TRANSPORT_SOURCE]),
    Object.freeze(["MRIE_RULE99_STAGEA_TRANSPORT_SHA256", transport.sha256]),
    Object.freeze(["Path", ""]),
    Object.freeze(["PATHEXT", ""]),
    Object.freeze(["PSExecutionPolicyPreference", "Bypass"]),
    Object.freeze(["PSModulePath", ""]),
    Object.freeze(["SystemDrive", "C:"]),
    Object.freeze(["SystemRoot", "C:\\Windows"]),
    Object.freeze(["TEMP", paths.tempRoot]),
    Object.freeze(["TMP", paths.tempRoot]),
  ]);
  if (childEnvironmentPairs.length !== EXPECTED_ENVIRONMENT_NAMES.length) {
    throw refuse("CHILD_ENVIRONMENT_PAIR_COUNT_MISMATCH");
  }
  const observedEnvironmentNames = new Set();
  for (let index = 0; index < childEnvironmentPairs.length; index += 1) {
    const pair = childEnvironmentPairs[index];
    if (!Array.isArray(pair) || !Object.isFrozen(pair) || pair.length !== 2) {
      throw refuse("CHILD_ENVIRONMENT_PAIR_INVALID");
    }
    const [name, value] = pair;
    if (typeof name !== "string" || typeof value !== "string") {
      throw refuse("CHILD_ENVIRONMENT_PAIR_INVALID");
    }
    const normalizedName = name.toUpperCase();
    if (normalizedName !== EXPECTED_ENVIRONMENT_NAMES[index]) {
      throw refuse("CHILD_ENVIRONMENT_PAIR_ORDER_MISMATCH");
    }
    if (observedEnvironmentNames.has(normalizedName)) {
      throw refuse("CHILD_ENVIRONMENT_PAIR_DUPLICATE");
    }
    observedEnvironmentNames.add(normalizedName);
  }
  for (const name of LITERAL_EMPTY_ENVIRONMENT_NAMES) {
    const index = EXPECTED_ENVIRONMENT_NAMES.indexOf(name);
    if (index < 0 || childEnvironmentPairs[index][1] !== "") {
      throw refuse("CHILD_ENVIRONMENT_LITERAL_EMPTY_MISMATCH");
    }
  }
  const childEnvironment = Object.create(null);
  for (const [name, value] of childEnvironmentPairs) {
    Object.defineProperty(childEnvironment, name, {
      configurable: false,
      enumerable: true,
      value,
      writable: false,
    });
  }
  const environment = Object.freeze(childEnvironment);
  if (Object.getPrototypeOf(environment) !== null || Object.keys(environment).length !== 17) {
    throw refuse("CHILD_ENVIRONMENT_OBJECT_MISMATCH");
  }
  for (const name of LITERAL_EMPTY_ENVIRONMENT_NAMES) {
    if (!Object.hasOwn(environment, name) || environment[name] !== "") {
      throw refuse("CHILD_ENVIRONMENT_LITERAL_EMPTY_MISMATCH");
    }
  }
'''
    assert raw.count(current) == 1
    raw = raw.replace(current, predecessor, 1)
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE209_ACCEPTED_CURRENT_TRANSPORT_IDENTITY
    return raw
# RULE212_TRANSPORT_PREDECESSOR_HELPER_END


# RULE209_SOURCE_PREDECESSOR_HELPER_START
def _rule209_reconstructed_rule174_source(relative: str) -> bytes:
    raw = (
        _rule212_reconstructed_rule209_transport()
        if relative.endswith("_transport.mjs")
        else (
            _rule215_reconstructed_rule212_entry()
            if relative.endswith("_entry.ps1")
            else _bytes(relative)
        )
    )
    assert _identity(relative) == FROZEN_IDENTITIES[relative]
    if relative.endswith("_entry.ps1"):
        edits = (
            (
                b"mrie.rule99.public_official_document_text.entry_outcome.v4",
                b"mrie.rule99.public_official_document_text.entry_outcome.v3",
                2,
            ),
            (b"$ExpectedEnvironmentNameCount = 17L", b"$ExpectedEnvironmentNameCount = 22L", 1),
            (b',"expected_name_count":17', b',"expected_name_count":22', 1),
            (
                b"    $Expected = [ordered]@{\n"
                b"        MRIE_RULE99_STAGEA_ACTION_ID = $ActionId\n",
                b"    $Expected = [ordered]@{\n"
                b"        HOMEDRIVE = ''\n"
                b"        HOMEPATH = ''\n"
                b"        MRIE_RULE99_STAGEA_ACTION_ID = $ActionId\n",
                1,
            ),
            (
                b"        TMP = $ExpectedTempRoot\n"
                b"    }\n",
                b"        TMP = $ExpectedTempRoot\n"
                b"        USERDOMAIN = ''\n"
                b"        USERNAME = ''\n"
                b"        USERPROFILE = ''\n"
                b"    }\n",
                1,
            ),
            (b"EXACT_17_MEMBER_MATCH", b"EXACT_22_MEMBER_MATCH", 1),
        )
    elif relative.endswith("_transport.mjs"):
        edits = (
            (
                b"4C97C91F174C16A4A6804DE1686E4DD324023FA46733DE2E53FAE3D2F7F69F93",
                b"39901F9781610037355BC0AC210110ACC00B3496779456D07A15EEF884971604",
                1,
            ),
            (b"const EXPECTED_ENTRYPOINT_BYTES = 102_147;", b"const EXPECTED_ENTRYPOINT_BYTES = 102_263;", 1),
            (
                b"mrie.rule99.public_official_document_text.entry_outcome.v4",
                b"mrie.rule99.public_official_document_text.entry_outcome.v3",
                1,
            ),
            (
                b"const EXPECTED_ENVIRONMENT_NAMES = Object.freeze([\n"
                b'  "MRIE_RULE99_STAGEA_ACTION_ID",\n',
                b"const EXPECTED_ENVIRONMENT_NAMES = Object.freeze([\n"
                b'  "HOMEDRIVE",\n'
                b'  "HOMEPATH",\n'
                b'  "MRIE_RULE99_STAGEA_ACTION_ID",\n',
                1,
            ),
            (
                b'  "TMP",\n]);\n'
                b"const LITERAL_EMPTY_ENVIRONMENT_NAMES = Object.freeze([]);",
                b'  "TMP",\n'
                b'  "USERDOMAIN",\n'
                b'  "USERNAME",\n'
                b'  "USERPROFILE",\n'
                b"]);\n"
                b"const LITERAL_EMPTY_ENVIRONMENT_NAMES = Object.freeze([\n"
                b'  "HOMEDRIVE",\n'
                b'  "HOMEPATH",\n'
                b'  "USERDOMAIN",\n'
                b'  "USERNAME",\n'
                b'  "USERPROFILE",\n'
                b"]);",
                1,
            ),
            (b"EXACT_17_MEMBER_MATCH", b"EXACT_22_MEMBER_MATCH", 3),
            (
                b"  const childEnvironmentPairs = Object.freeze([\n"
                b'    Object.freeze(["MRIE_RULE99_STAGEA_ACTION_ID", actionId]),\n',
                b"  const childEnvironmentPairs = Object.freeze([\n"
                b'    Object.freeze(["HOMEDRIVE", ""]),\n'
                b'    Object.freeze(["HOMEPATH", ""]),\n'
                b'    Object.freeze(["MRIE_RULE99_STAGEA_ACTION_ID", actionId]),\n',
                1,
            ),
            (
                b'    Object.freeze(["TMP", paths.tempRoot]),\n'
                b"  ]);",
                b'    Object.freeze(["TMP", paths.tempRoot]),\n'
                b'    Object.freeze(["USERDOMAIN", ""]),\n'
                b'    Object.freeze(["USERNAME", ""]),\n'
                b'    Object.freeze(["USERPROFILE", ""]),\n'
                b"  ]);",
                1,
            ),
            (
                b"Object.keys(environment).length !== 17",
                b"Object.keys(environment).length !== 22",
                1,
            ),
        )
    else:
        raise AssertionError(relative)
    for current, predecessor, expected_count in edits:
        assert raw.count(current) == expected_count
        raw = raw.replace(current, predecessor)
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE174_ACCEPTED_SOURCE_IDENTITIES[relative]
    return raw
# RULE209_SOURCE_PREDECESSOR_HELPER_END


def test_rule169_reconstructs_rule168_then_rule164_entry_and_transport_preimages() -> None:
    entry_source = _rule209_reconstructed_rule174_source(
        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"
    ).decode("utf-8")
    emergency_start_token = "$script:EmergencyOutcomePublicationArmed = $false"
    parser_start_token = "try {\n$RawEntryArguments = @($args)"
    assert entry_source.count(emergency_start_token) == 1
    assert entry_source.count(parser_start_token) == 1
    emergency_start = entry_source.index(emergency_start_token)
    parser_start = entry_source.index(parser_start_token, emergency_start)
    rule168_entry_source = entry_source[:emergency_start] + entry_source[parser_start:]
    rule168_entry_source = rule168_entry_source.replace(
        "$RawEntryArguments = $null\n"
        "$script:EmergencyOutcomePublicationArmed = $true\n",
        "$RawEntryArguments = $null\n",
        1,
    )
    rule168_entry_source = rule168_entry_source.replace(
        "$DerivedOutcomePendingPath = $DerivedOutcomePath + '.pending'\n"
        "$script:NormalOutcomePublicationReady = $true\n",
        "$DerivedOutcomePendingPath = $DerivedOutcomePath + '.pending'\n",
        1,
    )
    emergency_guard_start_token = (
        "    if (-not $script:EmergencyOutcomePublicationArmed) {"
    )
    normal_outer_catch_start_token = (
        "    try {\n"
        "        $FailureVariable = Get-Variable -Name Failure -Scope Script "
        "-ErrorAction SilentlyContinue"
    )
    assert rule168_entry_source.count(emergency_guard_start_token) == 1
    guard_start = rule168_entry_source.index(emergency_guard_start_token)
    guard_end = rule168_entry_source.index(normal_outer_catch_start_token, guard_start)
    rule168_entry_source = (
        rule168_entry_source[:guard_start] + rule168_entry_source[guard_end:]
    )
    rule168_entry = rule168_entry_source.encode("utf-8")
    assert (len(rule168_entry), hashlib.sha256(rule168_entry).hexdigest().upper()) == (
        RULE168_ACCEPTED_ENTRY_IDENTITY
    )

    manual_start = rule168_entry_source.index(parser_start_token)
    body_start = rule168_entry_source.index(
        "$script:PSModuleAutoLoadingPreference = 'None'", manual_start
    )
    old_binding_prefix = """[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][ValidateSet(
        'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL',
        'RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE'
    )][string] $Mode,
    [Parameter(Mandatory = $true)][ValidatePattern('^[0-9a-f]{32}$')][string] $ActionId,
    [Parameter(Mandatory = $true)][ValidatePattern('^attempt-000001$')][string] $Attempt,
    [Parameter(Mandatory = $true)][ValidatePattern('^[0-9A-F]{64}$')][string] $PlanSha256
)

try {
"""
    reconstructed_entry = (
        rule168_entry_source[:manual_start]
        + old_binding_prefix
        + rule168_entry_source[body_start:]
    ).encode("utf-8")
    assert len(reconstructed_entry) == RULE164_ACCEPTED_ENTRY_IDENTITY[0]
    assert (
        hashlib.sha256(reconstructed_entry).hexdigest().upper()
        == RULE164_ACCEPTED_ENTRY_IDENTITY[1]
    )

    transport_source = _rule209_reconstructed_rule174_source(
        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"
    ).decode("utf-8")
    current_entry_identity = RULE174_ACCEPTED_SOURCE_IDENTITIES[
        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"
    ]
    rule168_entry_hash = RULE168_ACCEPTED_ENTRY_IDENTITY[1]
    assert transport_source.count(current_entry_identity[1]) == 1
    assert transport_source.count("const EXPECTED_ENTRYPOINT_BYTES = 102_263;") == 1
    rule168_transport_source = transport_source.replace(
        current_entry_identity[1], rule168_entry_hash, 1
    ).replace(
        "const EXPECTED_ENTRYPOINT_BYTES = 102_263;",
        "const EXPECTED_ENTRYPOINT_BYTES = 84_543;",
        1,
    )
    rule168_transport = rule168_transport_source.encode("utf-8")
    assert (
        len(rule168_transport),
        hashlib.sha256(rule168_transport).hexdigest().upper(),
    ) == RULE168_ACCEPTED_TRANSPORT_IDENTITY

    old_entry_hash = RULE164_ACCEPTED_ENTRY_IDENTITY[1]
    assert rule168_transport_source.count(rule168_entry_hash) == 1
    assert rule168_transport_source.count(
        "const EXPECTED_ENTRYPOINT_BYTES = 84_543;"
    ) == 1
    reconstructed_transport = rule168_transport_source.replace(
        rule168_entry_hash, old_entry_hash, 1
    ).replace(
        "const EXPECTED_ENTRYPOINT_BYTES = 84_543;",
        "const EXPECTED_ENTRYPOINT_BYTES = 83_783;",
        1,
    ).encode("utf-8")
    assert len(reconstructed_transport) == RULE164_ACCEPTED_TRANSPORT_IDENTITY[0]
    assert (
        hashlib.sha256(reconstructed_transport).hexdigest().upper()
        == RULE164_ACCEPTED_TRANSPORT_IDENTITY[1]
    )


def test_rule169_focused_test_reverse_inventory_discloses_unavailable_preimage_bytes() -> None:
    source = _rule170_reconstructed_focused_test_preimage().decode(
        "utf-8", errors="strict"
    )
    assert RULE168_ACCEPTED_FOCUSED_TEST_IDENTITY[0] == 208_664
    assert re.fullmatch(
        r"[0-9A-F]{64}", RULE168_ACCEPTED_FOCUSED_TEST_IDENTITY[1]
    )
    assert RULE169_FOCUSED_TEST_REVERSE_LIMITATION == (
        "BYTE_EXACT_INVERSE_UNAVAILABLE__REPLACED_RULE168_FUNCTION_BODIES_AND_"
        "REMOVED_SOURCE_BYTES_NOT_RETAINED_IN_AUTHORIZED_ROOT__SHA256_NOT_"
        "REVERSIBLE__DO_NOT_FABRICATE_PREIMAGE"
    )
    assert "RULE168_FOCUSED_TEST_PREIMAGE_" + "BYTES" not in source

    function_names = set(
        re.findall(r"(?m)^def\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", source)
    )
    for action, anchor in RULE169_FOCUSED_TEST_REVERSE_INVENTORY:
        assert action in {
            "REPLACE_LITERAL_GROUP",
            "REMOVE_CONSTANT_GROUP",
            "REPLACE_WITH_UNRETAINED_RULE168_FUNCTION_BYTES",
            "REMOVE_FUNCTION",
            "REMOVE_HELPER",
            "REMOVE_FUNCTION_AND_REVERSE_INVENTORY_CONSTANTS",
        }
        if "FUNCTION" in action:
            assert anchor in function_names
        elif action == "REMOVE_HELPER":
            assert anchor in function_names
        else:
            assert anchor in {
                "module_docstring_frozen_identities_environment_reads",
                "RULE168_ACCEPTED_ENTRY_IDENTITY",
                "RULE169_CURRENT_DOCUMENT_IDENTITIES",
            }

    assert source.count(RULE168_ACCEPTED_FOCUSED_TEST_IDENTITY[1]) == 1
    assert "REPLACED_RULE168_FUNCTION_BODIES" in RULE169_FOCUSED_TEST_REVERSE_LIMITATION
    assert "DO_NOT_FABRICATE_PREIMAGE" in RULE169_FOCUSED_TEST_REVERSE_LIMITATION


def test_entry_modes_plan_keys_paths_and_collisions_are_exact() -> None:
    source = _text(ENTRY)
    argument_parser = _unique_span(
        source,
        "$RawEntryArguments = @($args)",
        "$script:PSModuleAutoLoadingPreference",
    )
    for mode in EXPECTED_MODES:
        assert argument_parser.count(f"'{mode}'") == 1

    mode_contract = _function_block(source, "Get-MrieModeContract")
    assert mode_contract.count("'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL'") == 1
    assert "'RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE'" not in mode_contract
    for schema, slug in EXPECTED_MODES.values():
        assert mode_contract.count(f"'{schema}'") == 1
        assert mode_contract.count(f"'{slug}'") == 1
    expected_mode_contract_literals = {
        value
        for schema, slug in EXPECTED_MODES.values()
        for value in (schema, slug)
    }
    expected_mode_contract_literals.add("INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL")
    assert set(re.findall(r"'([^']+)'", mode_contract)) == expected_mode_contract_literals
    assert "terminal_schema = $TerminalSchemaV3" in mode_contract
    assert "terminal_schema = $TerminalSchemaV2" in mode_contract

    plan = _function_block(source, "Assert-MriePlan")
    plan_keys = _ps_array_literals(plan, "$Keys = @(")
    assert len(plan_keys) == len(RULE170_PLAN_KEYS)
    assert set(plan_keys) == RULE170_PLAN_KEYS
    for diagnostic_key in PLAN_KEYS - RULE170_PLAN_KEYS:
        assert f"'{diagnostic_key}'" in plan
    binding_keys = _ps_hashtable_keys(plan, "$Bindings = [ordered]@{")
    assert set(binding_keys) == set(RULE170_PATH_BINDING_KEYS)
    assert len(binding_keys) == len(RULE170_PATH_BINDING_KEYS)
    assert "$Bindings.diagnostic_stderr_path" in plan
    assert "$Bindings.diagnostic_stderr_pending_path" in plan
    assert "foreach ($Key in $Bindings.Keys)" in plan
    assert "$PathSet.Add([string] $Plan[$Key])" in plan
    assert "PLAN_PATH_COLLISION" in plan
    for name in (
        "stdout.bin",
        "stderr.bin",
        "returned-text.bin",
        "returned-text.bin.pending",
        "source-intent.json",
        "source-intent.json.pending",
        "terminal.json",
        "terminal.json.pending",
        "action-plan.json",
        "raw-child-stderr.bin",
        "raw-child-stderr.bin.pending",
    ):
        assert name in plan

    for integer_member in (
        "body_byte_limit",
        "entry_byte_count",
        "fixture_byte_count",
        "http_deadline_seconds",
        "outer_deadline_seconds",
        "publication_reserve_seconds",
        "read_buffer_bytes",
        "response_header_byte_limit",
        "termination_reserve_seconds",
        "transport_byte_count",
        "uri_ascii_byte_limit",
        "diagnostic_stderr_byte_limit",
    ):
        assert integer_member in plan
    assert "TryParseExact" in plan
    assert "URI_ALLOWLIST_NOT_SINGLETON" in plan
    assert "INERT_SOURCE_BINDING_MISMATCH" in plan
    assert "LIVE_SOURCE_BINDING_MISMATCH" in plan
    assert "$Plan.request_headers -isnot [System.Collections.IDictionary]" in plan
    assert "$Plan.canonical_uri_allowlist -isnot [System.Array]" in plan
    assert (
        "Assert-MrieExactStringArray $Plan.canonical_uri_allowlist "
        "@([string] $Plan.canonical_uri) 'URI_ALLOWLIST_NOT_SINGLETON'"
        in plan
    )


def test_entry_environment_and_framework_binding_are_exact() -> None:
    source = _text(ENTRY)
    assert source.index("$script:PSModuleAutoLoadingPreference = 'None'") < source.index(
        "$ErrorActionPreference = 'Stop'"
    )
    assert source.index("$global:PSModuleAutoLoadingPreference = 'None'") < source.index(
        "$ErrorActionPreference = 'Stop'"
    )
    environment = _function_block(source, "Assert-MrieExactEnvironment")
    expected_names = {
        "MRIE_RULE99_STAGEA_ACTION_ID",
        "MRIE_RULE99_STAGEA_ATTEMPT",
        "MRIE_RULE99_STAGEA_ENTRY_PATH",
        "MRIE_RULE99_STAGEA_ENTRY_SHA256",
        "MRIE_RULE99_STAGEA_MODE",
        "MRIE_RULE99_STAGEA_PLAN_PATH",
        "MRIE_RULE99_STAGEA_PLAN_SHA256",
        "MRIE_RULE99_STAGEA_TRANSPORT_PATH",
        "MRIE_RULE99_STAGEA_TRANSPORT_SHA256",
        "PATHEXT",
        "Path",
        "PSExecutionPolicyPreference",
        "PSModulePath",
        "SystemDrive",
        "SystemRoot",
        "TEMP",
        "TMP",
    }
    environment_keys = _ps_hashtable_keys(environment, "$Expected = [ordered]@{")
    assert set(environment_keys) == expected_names
    assert len(environment_keys) == len(expected_names) == 17
    assert {name.upper() for name in environment_keys} == EXPECTED_STAGE_A_ENVIRONMENT_NAMES
    assert tuple(name.upper() for name in environment_keys) == EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER
    assert LITERAL_EMPTY_STAGE_A_ENVIRONMENT_NAMES == ()
    for removed_name in REMOVED_STAGE_A_ENVIRONMENT_NAMES:
        assert removed_name not in EXPECTED_STAGE_A_ENVIRONMENT_NAMES
        assert f"{removed_name} =" not in environment
    assert "HOME" not in EXPECTED_STAGE_A_ENVIRONMENT_NAMES
    assert "WINDIR" not in EXPECTED_STAGE_A_ENVIRONMENT_NAMES
    assert "[Environment]::GetEnvironmentVariables('Process')" in environment
    assert "DUPLICATE_ENVIRONMENT_NAME" in environment
    assert "UNKNOWN_ENVIRONMENT_NAME" in environment
    assert "MISSING_ENVIRONMENT_NAME" in environment
    assert "ENVIRONMENT_VALUE_DRIFT" in environment
    assert "TEMP_TMP_MISMATCH" in environment
    assert "PSExecutionPolicyPreference = 'Bypass'" in environment
    assert "Path = ''" in environment
    assert "PATHEXT = '.MRIE_SENTINEL'" in environment
    assert "PSModulePath = ''" in environment
    assert "SystemRoot = 'C:\\Windows'" in environment

    configure = _function_block(source, "New-MrieConfiguredHttpObjects")
    assert source.count("[System.Reflection.Assembly]::Load(") == 1
    assert "$Assembly = [System.Reflection.Assembly]::Load($AssemblyName)" in configure
    assert (
        "System.Net.Http, Version=4.0.0.0, Culture=neutral, "
        "PublicKeyToken=b03f5f7f11d50a3a"
    ) in configure
    assert "$Assembly.FullName -cne $AssemblyName" in configure


def test_entry_environment_v4_diagnostic_is_bounded_name_only_and_early_bound() -> None:
    source = _text(ENTRY)
    environment = _function_block(source, "Assert-MrieExactEnvironment")
    outcome = _function_block(source, "New-MrieEntryOutcomeRecord")
    assert "$EnvironmentValidationDisposition = 'NOT_REACHED'" in source
    assert source.count("$ExpectedEnvironmentNameCount = 17L") == 1
    assert source.index("$ExpectedEnvironmentNameCount = 17L") < source.index(
        "function Assert-MrieExactEnvironment"
    )
    assert "$ActualEnvironmentNameCount = -1L" in source
    assert "$EnvironmentValuesPersisted = $false" in source
    assert "[System.StringComparer]::OrdinalIgnoreCase" in environment
    assert "[string] $ExpectedPlanPath" in environment
    assert "[string] $ExpectedTempRoot" in environment
    assert "MRIE_RULE99_STAGEA_PLAN_PATH = $ExpectedPlanPath" in environment
    assert "TEMP = $ExpectedTempRoot" in environment
    assert "TMP = $ExpectedTempRoot" in environment
    assert "$RawNameIsAscii = $Key.Length -ge 1 -and $Key.Length -le 128" in environment
    assert "foreach ($NameCharacter in $Key.ToCharArray())" in environment
    assert "if ([int] $NameCharacter -gt 127)" in environment
    assert "$NormalizedKey = $Key.ToUpperInvariant()" in environment
    assert "'^[A-Z_][A-Z0-9_]{0,127}$'" in environment
    assert environment.count("[System.Array]::Sort(") == 4
    assert environment.count("[System.StringComparer]::Ordinal)") == 6
    assert "$RawActualCount -gt 64L" in environment
    assert "$script:ActualEnvironmentNameCount = -1L" in environment
    assert "OBSERVED_ENVIRONMENT_OVER_LIMIT" in environment
    assert "LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME" in environment
    assert "EXACT_17_MEMBER_MATCH" in environment
    assert "KEYSET_DRIFT" in environment
    assert "VALUE_DRIFT" in environment
    assert "Get-MrieUpperSha256" not in environment
    assert "[Console]" not in environment
    assert "Write-Mrie" not in environment
    assert "$ActualValue" not in outcome
    assert "$ExpectedValue" not in outcome
    assert "environment_values_persisted=[bool] $EnvironmentValuesPersisted" in outcome
    assert "missing_names=[string[]] $MissingEnvironmentNames" in outcome
    assert "surplus_names=[string[]] $SurplusEnvironmentNames" in outcome
    assert "value_drift_names=[string[]] $ValueDriftEnvironmentNames" in outcome
    _ordered(
        environment,
        "$Key = [string] $KeyObject",
        "$RawNameIsAscii = $Key.Length -ge 1 -and $Key.Length -le 128",
        "foreach ($NameCharacter in $Key.ToCharArray())",
        "if ([int] $NameCharacter -gt 127)",
        "if (-not $RawNameIsAscii)",
        "$script:EnvironmentValidationDisposition = 'LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME'",
        "$script:MissingEnvironmentNames = [string[]] @()",
        "$script:SurplusEnvironmentNames = [string[]] @()",
        "$script:ValueDriftEnvironmentNames = [string[]] @()",
        "New-MrieStageARefusal 'UNREPORTABLE_ENVIRONMENT_NAME'",
        "$NormalizedKey = $Key.ToUpperInvariant()",
    )
    raw_long_s = "\N{LATIN SMALL LETTER LONG S}URPLUS"
    assert raw_long_s.upper() == "SURPLUS"
    assert not raw_long_s.isascii()
    _ordered(
        environment,
        "$Actual = [Environment]::GetEnvironmentVariables('Process')",
        "$RawActualCount = [int64] $Actual.Count",
        "$Seen = [System.Collections.Generic.HashSet[string]]::new",
        "$NormalizedKey = $Key.ToUpperInvariant()",
        "$MissingArray = [string[]] $Missing.ToArray()",
        "$SurplusArray = [string[]] $Surplus.ToArray()",
        "$script:EnvironmentValidationDisposition = 'KEYSET_DRIFT'",
        "$script:MissingEnvironmentNames = $MissingArray",
        "$script:SurplusEnvironmentNames = $SurplusArray",
        "New-MrieStageARefusal 'UNKNOWN_ENVIRONMENT_NAME'",
        "$ActualValue = [string] $Actual[$KeyObject]",
    )
    assert "$ValueDrift.Add($NormalizedKey)" in environment
    assert "$ValueDrift.Add($Key.ToUpperInvariant())" not in environment
    assert "$Seen = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)" in environment
    assert "if (-not $Seen.Contains([string] $Key))" in environment
    assert "$ActualValue = [string] $Actual[$KeyObject]" in environment
    assert "$ExpectedValue = [string] $Expected[$Key]" in environment
    assert "[string]::Equals($ActualValue, $ExpectedValue, [System.StringComparison]::Ordinal)" in environment
    classifier = _unique_span(
        environment,
        "$GovernedBindingNames = [System.Collections.Generic.HashSet[string]]::new(",
        "$HookNames = @(",
    )
    assert _ps_array_literals(
        classifier,
        "foreach ($GovernedBindingName in @(",
    ) == BINDING_EMPTY_STAGE_A_ENVIRONMENT_NAMES
    assert environment.count("$Actual = [Environment]::GetEnvironmentVariables('Process')") == 1
    assert environment.count("foreach ($KeyObject in $Actual.Keys)") == 2
    assert "$Expected.MRIE_RULE99_STAGEA_ENTRY_SHA256" not in classifier
    assert "$Expected.MRIE_RULE99_STAGEA_TRANSPORT_SHA256" not in classifier
    assert "$Expected.MRIE_RULE99_STAGEA_PLAN_PATH" not in classifier
    assert "$Expected.TEMP" not in classifier
    assert "$Expected.TMP" not in classifier
    assert re.findall(
        r"throw \(New-MrieStageARefusal '([A-Z0-9_]+)'\)", classifier
    ) == [
        "ENVIRONMENT_BINDING_EMPTY",
        "TEMP_TMP_MISMATCH",
        "ENVIRONMENT_VALUE_DRIFT",
    ]
    _ordered(
        classifier,
        "$ValueDrift = [System.Collections.Generic.List[string]]::new()",
        "$EmptyGovernedBindings = [System.Collections.Generic.List[string]]::new()",
        "$ActualTempValue = $null",
        "$ActualTmpValue = $null",
        "foreach ($KeyObject in $Actual.Keys)",
        "$NormalizedKey = $Key.ToUpperInvariant()",
        "$ValueDrift.Add($NormalizedKey)",
        "$GovernedBindingNames.Contains($NormalizedKey)",
        "[string]::IsNullOrEmpty($ActualValue)",
        "$EmptyGovernedBindings.Add($NormalizedKey)",
        "$NormalizedKey -ceq 'TEMP'",
        "$ActualTempValue = $ActualValue",
        "$NormalizedKey -ceq 'TMP'",
        "$ActualTmpValue = $ActualValue",
        "$ValueDriftArray = [string[]] $ValueDrift.ToArray()",
        "$EmptyGovernedBindingArray = [string[]] $EmptyGovernedBindings.ToArray()",
        "if ($EmptyGovernedBindingArray.Length -gt 0)",
        "$script:ValueDriftEnvironmentNames = $EmptyGovernedBindingArray",
        "New-MrieStageARefusal 'ENVIRONMENT_BINDING_EMPTY'",
        "$ExactTempTmpDrift = (",
        "$ValueDriftArray.Length -eq 2",
        "$ValueDriftArray[0] -ceq 'TEMP'",
        "$ValueDriftArray[1] -ceq 'TMP'",
        "if ($ExactTempTmpDrift -and",
        "-not [string]::IsNullOrEmpty([string] $ActualTempValue)",
        "-not [string]::IsNullOrEmpty([string] $ActualTmpValue)",
        "-not [string]::Equals(",
        "[string] $ActualTempValue,",
        "[string] $ActualTmpValue,",
        "New-MrieStageARefusal 'TEMP_TMP_MISMATCH'",
        "if ($ValueDriftArray.Length -gt 0)",
        "$script:ValueDriftEnvironmentNames = $ValueDriftArray",
        "New-MrieStageARefusal 'ENVIRONMENT_VALUE_DRIFT'",
    )
    for token in (
        "[Environment]::SetEnvironmentVariable",
        "$env:",
        ".Remove(",
        ".Clear(",
    ):
        assert token not in environment

    captured_environment_names = re.findall(
        r"\[Environment\]::GetEnvironmentVariable\(\s*'([^']+)'",
        source,
    )
    assert captured_environment_names == [
        "MRIE_RULE99_STAGEA_ENTRY_SHA256",
        "MRIE_RULE99_STAGEA_TRANSPORT_SHA256",
        "MRIE_RULE99_STAGEA_ENTRY_SHA256",
        "MRIE_RULE99_STAGEA_TRANSPORT_SHA256",
    ]
    lifecycle = source[source.index("$Stopwatch = $null") :]
    _ordered(
        lifecycle,
        "$RawLaunchEntrySha256Binding = [string] [Environment]::GetEnvironmentVariable(",
        "$RawLaunchTransportSha256Binding = [string] [Environment]::GetEnvironmentVariable(",
        "$LaunchEntrySha256Binding = 'NOT_APPLICABLE'",
        "$LaunchTransportSha256Binding = 'NOT_APPLICABLE'",
        "function Assert-MrieExactEnvironment",
        "$Plan = [ordered]@{",
        "entry_sha256=$LaunchEntrySha256Binding",
        "transport_sha256=$LaunchTransportSha256Binding",
        "$ModeContract = Get-MrieModeContract",
        "$DerivedPlanPath = [System.IO.Path]::Combine(",
        "$DerivedActionRoot = [System.IO.Path]::Combine(",
        "$DerivedTempRoot = [System.IO.Path]::Combine(",
        "$RawLaunchEntrySha256Binding -cnotmatch '^[0-9A-F]{64}$'",
        "$RawLaunchTransportSha256Binding -cnotmatch '^[0-9A-F]{64}$'",
        "New-MrieStageARefusal 'LAUNCH_SHA256_BINDING_INVALID'",
        "$LaunchEntrySha256Binding = $RawLaunchEntrySha256Binding",
        "$LaunchTransportSha256Binding = $RawLaunchTransportSha256Binding",
        "$Plan.entry_sha256 = $LaunchEntrySha256Binding",
        "$Plan.transport_sha256 = $LaunchTransportSha256Binding",
        "$Environment = Assert-MrieExactEnvironment $DerivedPlanPath $DerivedTempRoot",
        "$Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()",
        "Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'ENTRY_START'",
        "[Environment]::CurrentDirectory",
        "Assert-MrieExistingDirectPath ([string] $Environment.TEMP) 'Directory'",
        "$PlanIdentity = Read-MrieBoundedDirectFile",
    )
    main = source[source.index("$Plan = [ordered]@{") :]
    environment_call = main.index(
        "$Environment = Assert-MrieExactEnvironment $DerivedPlanPath $DerivedTempRoot"
    )
    assert main.index("$Plan.entry_sha256 = $LaunchEntrySha256Binding") < environment_call
    assert main.index("$Plan.transport_sha256 = $LaunchTransportSha256Binding") < environment_call
    for later_token in (
        "$Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()",
        "Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'ENTRY_START'",
        "[Environment]::CurrentDirectory",
        "Assert-MrieExistingDirectPath ([string] $Environment.TEMP) 'Directory'",
        "$PlanIdentity = Read-MrieBoundedDirectFile",
        "New-MrieConfiguredHttpObjects $Plan $Validated.uri",
        "Write-MrieCreateOnceRecord $Plan.evidence_pending_path",
    ):
        assert environment_call < main.index(later_token)
    assert main.count("$Environment = Assert-MrieExactEnvironment") == 1
    assert source.count("$Stopwatch = $null") == 1
    assert source.count("$Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()") == 1
    assert source.count("$script:Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()") == 1
    assert source.count("if ($null -eq $Stopwatch)") == 1
    assert source.count("if ($null -ne $Stopwatch)") == 1
    assert source.count("Get-Variable -Name Stopwatch") == 0
    assert source.index("$Stopwatch = $null") < source.index(
        "$Environment = Assert-MrieExactEnvironment $DerivedPlanPath $DerivedTempRoot"
    )
    main_lifecycle = source[
        source.index("try {\n    if ($RawLaunchEntrySha256Binding -cnotmatch '^[0-9A-F]{64}$'") :
    ]
    _ordered(
        main_lifecycle,
        "$Environment = Assert-MrieExactEnvironment $DerivedPlanPath $DerivedTempRoot",
        "$Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()",
        "finally {",
        "catch {\n    $OuterFailure = $_",
        "$OutcomeAttempted = $true",
        "if ($null -eq $Stopwatch)",
        "$script:Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()",
    )
    assert source.count("$RawLaunchEntrySha256Binding") == 3
    assert source.count("$RawLaunchTransportSha256Binding") == 3
    assert source.count("$Plan.entry_sha256 = $LaunchEntrySha256Binding") == 1
    assert source.count("$Plan.transport_sha256 = $LaunchTransportSha256Binding") == 1
    invalid_hash_branch = main_lifecycle[
        : main_lifecycle.index(
            "$LaunchEntrySha256Binding = $RawLaunchEntrySha256Binding"
        )
    ]
    assert "New-MrieStageARefusal 'LAUNCH_SHA256_BINDING_INVALID'" in invalid_hash_branch
    assert "$Plan.entry_sha256" not in invalid_hash_branch
    assert "$Plan.transport_sha256" not in invalid_hash_branch
    assert "$RawLaunchEntrySha256Binding" not in outcome
    assert "$RawLaunchTransportSha256Binding" not in outcome
    fallback_plan = _unique_span(source, "$Plan = [ordered]@{", "$ModeContract = Get-MrieModeContract")
    assert "$RawLaunchEntrySha256Binding" not in fallback_plan
    assert "$RawLaunchTransportSha256Binding" not in fallback_plan
    assert "entry_sha256=$LaunchEntrySha256Binding" in fallback_plan
    assert "transport_sha256=$LaunchTransportSha256Binding" in fallback_plan
    assert "entry_sha256=[string] $Plan.entry_sha256" in outcome
    assert "transport_sha256=[string] $Plan.transport_sha256" in outcome

    namespace_root = (
        r"C:\Projects\Market Rotation Intelligence Engine"
        r"\reports\phase3d-rule99-public-official-document-text"
    )
    action_id = "0123456789abcdef0123456789abcdef"
    attempt = "attempt-000001"
    slug = "inert-official-document-text-rehearsal"
    derived_plan_path = (
        namespace_root + rf"\plans\{slug}\{action_id}\{attempt}\action-plan.json"
    )
    derived_temp_root = (
        namespace_root + rf"\actions\{slug}\{action_id}\{attempt}\temp"
    )
    expected_derived_values = {
        "MRIE_RULE99_STAGEA_PLAN_PATH": derived_plan_path,
        "TEMP": derived_temp_root,
        "TMP": derived_temp_root,
    }
    drifted_observed_values = {
        "MRIE_RULE99_STAGEA_PLAN_PATH": derived_plan_path + ".drift",
        "TEMP": r"C:\Projects\Market Rotation Intelligence Engine",
        "TMP": r"C:\Projects\Market Rotation Intelligence Engine",
    }
    assert tuple(
        sorted(
            name
            for name, expected_value in expected_derived_values.items()
            if drifted_observed_values[name] != expected_value
        )
    ) == ("MRIE_RULE99_STAGEA_PLAN_PATH", "TEMP", "TMP")


def test_transport_v4_environment_diagnostic_polarity_preserves_original_refusal() -> None:
    source = _text(TRANSPORT)
    entry = _text(ENTRY)
    names = _js_array_literals(
        source,
        "const EXPECTED_ENVIRONMENT_NAMES = Object.freeze([",
    )
    assert len(names) == 17
    assert tuple(names) == EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER
    assert set(names) == EXPECTED_STAGE_A_ENVIRONMENT_NAMES
    assert _js_array_literals(
        source,
        "const LITERAL_EMPTY_ENVIRONMENT_NAMES = Object.freeze([",
    ) == LITERAL_EMPTY_STAGE_A_ENVIRONMENT_NAMES
    validate_names = _function_block(source, "validateEnvironmentNameArray")
    validate_diagnostic = _function_block(source, "validateEnvironmentDiagnostic")
    validate_outcome = _function_block(source, "validateEntryOutcome")
    expected_not_reached_codes = (
        "LAUNCH_SHA256_BINDING_INVALID",
        "EXPECTED_ENVIRONMENT_NAME_COUNT_MISMATCH",
        "STAGE_A_UNCLASSIFIED_REFUSAL",
    )
    assert _js_array_literals(
        source,
        "const NOT_REACHED_ENVIRONMENT_REFUSAL_CODES = new Set([",
    ) == expected_not_reached_codes
    reserved_refusal_dispositions = {
        "LAUNCH_SHA256_BINDING_INVALID": "NOT_REACHED",
        "EXPECTED_ENVIRONMENT_NAME_COUNT_MISMATCH": "NOT_REACHED",
        "ENVIRONMENT_NAME_COUNT_BOUND_EXCEEDED": "OBSERVED_ENVIRONMENT_OVER_LIMIT",
        "UNREPORTABLE_ENVIRONMENT_NAME": "LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME",
        "DUPLICATE_ENVIRONMENT_NAME": "LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME",
        "ENVIRONMENT_DIAGNOSTIC_NAME_BOUND_EXCEEDED": "OBSERVED_ENVIRONMENT_OVER_LIMIT",
        "UNKNOWN_ENVIRONMENT_NAME": "KEYSET_DRIFT",
        "MISSING_ENVIRONMENT_NAME": "KEYSET_DRIFT",
        "ENVIRONMENT_BINDING_EMPTY": "VALUE_DRIFT",
        "TEMP_TMP_MISMATCH": "VALUE_DRIFT",
        "ENVIRONMENT_VALUE_DRIFT": "VALUE_DRIFT",
        "CONFIGURATION_HOOK_PRESENT": None,
        "CONFIGURATION_HOOK_PREFIX_PRESENT": None,
    }
    reserved_map = _unique_span(
        source,
        "const RESERVED_ENVIRONMENT_REFUSAL_DISPOSITIONS = new Map([",
        "const EXCLUSIONS = Object.freeze([",
    )
    reserved_map_pairs = re.findall(
        r'^\s*\["([A-Z0-9_]+)", (?:(?:"([A-Z0-9_]+)")|(null))\],$',
        reserved_map,
        re.MULTILINE,
    )
    assert tuple(
        (code, disposition if disposition else None)
        for code, disposition, _null_literal in reserved_map_pairs
    ) == tuple(reserved_refusal_dispositions.items())

    entry_pre_environment = _unique_span(
        entry,
        "try {\n    if ($RawLaunchEntrySha256Binding -cnotmatch '^[0-9A-F]{64}$'",
        "$Environment = Assert-MrieExactEnvironment",
    )
    environment = _function_block(entry, "Assert-MrieExactEnvironment")
    environment_pre_observation = environment[: environment.index(
        "$Actual = [Environment]::GetEnvironmentVariables('Process')"
    )]
    normalize = _function_block(entry, "Get-MrieStageACode")
    source_derived_not_reached = set(
        re.findall(
            r"New-MrieStageARefusal '([A-Z0-9_]+)'",
            entry_pre_environment + environment_pre_observation,
        )
    )
    source_derived_not_reached.add(
        re.search(r"return '([A-Z0-9_]+)'", normalize).group(1)  # type: ignore[union-attr]
    )
    assert source_derived_not_reached == set(expected_not_reached_codes)
    assert entry.count("$ExpectedEnvironmentNameCount = 17L") == 1
    assert entry.index("$ExpectedEnvironmentNameCount = 17L") < entry.index(
        "function Assert-MrieExactEnvironment"
    )
    assert "$Expected.Count -ne $ExpectedEnvironmentNameCount" in environment_pre_observation
    assert len(names) == 17
    assert "EXPECTED_ENVIRONMENT_NAME_COUNT_MISMATCH" in environment_pre_observation
    assert "EXPECTED_ENVIRONMENT_NAME_COUNT_MISMATCH" in expected_not_reached_codes

    normalization_to_outcome = _unique_span(
        entry,
        "catch {\n    $Failure = $_\n    if ($EnvironmentValidationDisposition -eq 'NOT_REACHED'",
        "$OutcomeBytes = $Utf8NoBomStrict.GetBytes",
    )
    _ordered(
        normalization_to_outcome,
        "$Failure = $_",
        "$EnvironmentValidationDisposition -eq 'NOT_REACHED'",
        "$ActualEnvironmentNameCount = -1L",
        "$MissingEnvironmentNames = [string[]] @()",
        "$SurplusEnvironmentNames = [string[]] @()",
        "$ValueDriftEnvironmentNames = [string[]] @()",
        "$Refusal=Get-MrieStageACode $Failure",
        "$Outcome = New-MrieEntryOutcomeRecord $Status $Refusal $Plan",
    )

    assert "/^[A-Z_][A-Z0-9_]{0,127}$/" in validate_names
    assert "previous !== null && previous >= name" in validate_names
    assert "record.expected_name_count !== EXPECTED_ENVIRONMENT_NAMES.length" in validate_diagnostic
    assert "record.environment_values_persisted !== false" in validate_diagnostic
    assert "missing.length + surplus.length + valueDrift.length > 64" in validate_diagnostic
    assert "missing.some((name) => !expected.has(name))" in validate_diagnostic
    assert "surplus.some((name) => expected.has(name))" in validate_diagnostic
    assert "valueDrift.some((name) => !expected.has(name))" in validate_diagnostic
    assert (
        'disposition !== "EXACT_17_MEMBER_MATCH" && record.entry_status !== "ENTRY_REFUSED"'
        in validate_diagnostic
    )
    refusal_disposition_guard = _unique_span(
        validate_diagnostic,
        "const reservedDisposition = RESERVED_ENVIRONMENT_REFUSAL_DISPOSITIONS.get(",
        'if (disposition === "NOT_REACHED") {',
    )
    _ordered(
        refusal_disposition_guard,
        "RESERVED_ENVIRONMENT_REFUSAL_DISPOSITIONS.get(",
        "record.refusal_code",
        "RESERVED_ENVIRONMENT_REFUSAL_DISPOSITIONS.has(record.refusal_code)",
        "reservedDisposition === null",
        "reservedDisposition !== disposition",
        'throw refuse("ENTRY_OUTCOME_ENVIRONMENT_REFUSAL_DISPOSITION_MISMATCH")',
    )

    not_reached_branch = _unique_span(
        validate_diagnostic,
        'if (disposition === "NOT_REACHED") {',
        'if (disposition === "EXACT_17_MEMBER_MATCH") {',
    )
    exact_branch = _unique_span(
        validate_diagnostic,
        'if (disposition === "EXACT_17_MEMBER_MATCH") {',
        'if (disposition === "KEYSET_DRIFT") {',
    )
    keyset_branch = _unique_span(
        validate_diagnostic,
        'if (disposition === "KEYSET_DRIFT") {',
        'if (disposition === "VALUE_DRIFT") {',
    )
    value_branch = _unique_span(
        validate_diagnostic,
        'if (disposition === "VALUE_DRIFT") {',
        'if (disposition === "LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME") {',
    )
    logical_branch = _unique_span(
        validate_diagnostic,
        'if (disposition === "LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME") {',
        "if (\n    record.actual_name_count !== -1",
    )
    over_limit_branch = validate_diagnostic[
        validate_diagnostic.index("if (\n    record.actual_name_count !== -1") :
    ]
    for token in (
        "record.actual_name_count !== -1",
        "!emptyArrays",
        "!NOT_REACHED_ENVIRONMENT_REFUSAL_CODES.has(record.refusal_code)",
    ):
        assert token in not_reached_branch
    assert "record.actual_name_count !== EXPECTED_ENVIRONMENT_NAMES.length" in exact_branch
    assert "!emptyArrays" in exact_branch
    _ordered(
        keyset_branch,
        "const expectedRefusal = surplus.length > 0",
        '? "UNKNOWN_ENVIRONMENT_NAME"',
        ': "MISSING_ENVIRONMENT_NAME"',
        "record.actual_name_count < 0",
        "record.actual_name_count > 64",
        "missing.length + surplus.length < 1",
        "valueDrift.length !== 0",
        "record.actual_name_count !== EXPECTED_ENVIRONMENT_NAMES.length - missing.length + surplus.length",
        "record.refusal_code !== expectedRefusal",
    )
    assert _js_array_literals(
        source,
        "const BINDING_EMPTY_ENVIRONMENT_NAMES = Object.freeze([",
    ) == BINDING_EMPTY_STAGE_A_ENVIRONMENT_NAMES
    for token in (
        "record.actual_name_count !== EXPECTED_ENVIRONMENT_NAMES.length",
        "missing.length !== 0",
        "surplus.length !== 0",
        "valueDrift.length < 1",
        'record.refusal_code === "ENVIRONMENT_VALUE_DRIFT"',
        'record.refusal_code === "ENVIRONMENT_BINDING_EMPTY"',
        "valueDrift.every((name) => BINDING_EMPTY_ENVIRONMENT_NAMES.includes(name))",
        'record.refusal_code === "TEMP_TMP_MISMATCH"',
        "valueDrift.length === 2",
        'valueDrift[0] === "TEMP"',
        'valueDrift[1] === "TMP"',
        "(!environmentValueDriftTuple && !bindingEmptyTuple && !tempTmpMismatchTuple)",
    ):
        assert token in value_branch
    assert re.sub(r"\s+", " ", value_branch).strip() == (
        'if (disposition === "VALUE_DRIFT") { '
        'const environmentValueDriftTuple = '
        'record.refusal_code === "ENVIRONMENT_VALUE_DRIFT"; '
        'const bindingEmptyTuple = '
        'record.refusal_code === "ENVIRONMENT_BINDING_EMPTY" && '
        'valueDrift.every((name) => BINDING_EMPTY_ENVIRONMENT_NAMES.includes(name)); '
        'const tempTmpMismatchTuple = '
        'record.refusal_code === "TEMP_TMP_MISMATCH" && '
        'valueDrift.length === 2 && valueDrift[0] === "TEMP" && '
        'valueDrift[1] === "TMP"; '
        'if ( record.actual_name_count !== EXPECTED_ENVIRONMENT_NAMES.length || '
        'missing.length !== 0 || surplus.length !== 0 || valueDrift.length < 1 || '
        '(!environmentValueDriftTuple && !bindingEmptyTuple && '
        '!tempTmpMismatchTuple) ) { '
        'throw refuse("ENTRY_OUTCOME_VALUE_DRIFT_POLARITY_MISMATCH"); '
        '} return; }'
    )
    _ordered(
        logical_branch,
        'record.refusal_code === "UNREPORTABLE_ENVIRONMENT_NAME"',
        "record.actual_name_count >= 1",
        "record.actual_name_count <= 64",
        'record.refusal_code === "DUPLICATE_ENVIRONMENT_NAME"',
        "record.actual_name_count >= 2",
        "record.actual_name_count <= 64",
        "!emptyArrays",
        "(!unreportableNameTuple && !duplicateNameTuple)",
    )
    assert _js_array_literals(over_limit_branch, "!new Set([") == (
        "ENVIRONMENT_NAME_COUNT_BOUND_EXCEEDED",
        "ENVIRONMENT_DIAGNOSTIC_NAME_BOUND_EXCEEDED",
    )
    assert "record.actual_name_count !== -1" in over_limit_branch
    assert "!emptyArrays" in over_limit_branch

    expected_names = EXPECTED_STAGE_A_ENVIRONMENT_NAMES
    value_codes = {
        "ENVIRONMENT_VALUE_DRIFT",
        "ENVIRONMENT_BINDING_EMPTY",
        "TEMP_TMP_MISMATCH",
    }
    binding_empty_names = set(BINDING_EMPTY_STAGE_A_ENVIRONMENT_NAMES)

    def value_tuple_is_compatible(
        refusal_code: str, value_drift_names: tuple[str, ...]
    ) -> bool:
        if refusal_code == "ENVIRONMENT_VALUE_DRIFT":
            return bool(value_drift_names)
        if refusal_code == "ENVIRONMENT_BINDING_EMPTY":
            return bool(value_drift_names) and all(
                name in binding_empty_names for name in value_drift_names
            )
        if refusal_code == "TEMP_TMP_MISMATCH":
            return value_drift_names == ("TEMP", "TMP")
        return False
    over_limit_codes = {
        "ENVIRONMENT_NAME_COUNT_BOUND_EXCEEDED",
        "ENVIRONMENT_DIAGNOSTIC_NAME_BOUND_EXCEEDED",
    }

    def tuple_record(
        disposition: str,
        refusal_code: str,
        actual_name_count: int,
        *,
        missing: tuple[str, ...] = (),
        surplus: tuple[str, ...] = (),
        value_drift: tuple[str, ...] = (),
        entry_status: str = "ENTRY_REFUSED",
        expected_name_count: int = 17,
        values_persisted: bool = False,
    ) -> dict[str, object]:
        return {
            "actual_name_count": actual_name_count,
            "entry_status": entry_status,
            "environment_validation_disposition": disposition,
            "environment_values_persisted": values_persisted,
            "expected_name_count": expected_name_count,
            "missing_names": missing,
            "refusal_code": refusal_code,
            "surplus_names": surplus,
            "value_drift_names": value_drift,
        }

    def expected_tuple_is_valid(record: dict[str, object]) -> bool:
        missing = record["missing_names"]
        surplus = record["surplus_names"]
        value_drift = record["value_drift_names"]
        assert isinstance(missing, tuple) and isinstance(surplus, tuple) and isinstance(value_drift, tuple)
        arrays = (missing, surplus, value_drift)
        for values in arrays:
            if any(re.fullmatch(r"[A-Z_][A-Z0-9_]{0,127}", name) is None for name in values):
                return False
            if tuple(sorted(set(values))) != values:
                return False
        if sum(len(values) for values in arrays) > 64:
            return False
        if record["expected_name_count"] != 17 or record["environment_values_persisted"] is not False:
            return False
        if (
            any(name not in expected_names for name in missing)
            or any(name in expected_names for name in surplus)
            or any(name not in expected_names for name in value_drift)
        ):
            return False
        disposition = record["environment_validation_disposition"]
        count = record["actual_name_count"]
        code = record["refusal_code"]
        empty = not missing and not surplus and not value_drift
        if disposition != "EXACT_17_MEMBER_MATCH" and record["entry_status"] != "ENTRY_REFUSED":
            return False
        if code in reserved_refusal_dispositions and (
            reserved_refusal_dispositions[code] is None
            or reserved_refusal_dispositions[code] != disposition
        ):
            return False
        if disposition == "NOT_REACHED":
            return count == -1 and empty and code in expected_not_reached_codes
        if disposition == "EXACT_17_MEMBER_MATCH":
            return count == 17 and empty
        if disposition == "KEYSET_DRIFT":
            expected_code = "UNKNOWN_ENVIRONMENT_NAME" if surplus else "MISSING_ENVIRONMENT_NAME"
            return (
                isinstance(count, int)
                and 0 <= count <= 64
                and bool(missing or surplus)
                and not value_drift
                and count == 17 - len(missing) + len(surplus)
                and code == expected_code
            )
        if disposition == "VALUE_DRIFT":
            return (
                count == 17
                and not missing
                and not surplus
                and value_tuple_is_compatible(code, value_drift)
            )
        if disposition == "LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME":
            return empty and (
                (code == "UNREPORTABLE_ENVIRONMENT_NAME" and isinstance(count, int) and 1 <= count <= 64)
                or (code == "DUPLICATE_ENVIRONMENT_NAME" and isinstance(count, int) and 2 <= count <= 64)
            )
        if disposition == "OBSERVED_ENVIRONMENT_OVER_LIMIT":
            return count == -1 and empty and code in over_limit_codes
        return False

    positive_cases = [
        *(tuple_record("NOT_REACHED", code, -1) for code in expected_not_reached_codes),
        tuple_record("EXACT_17_MEMBER_MATCH", "NONE", 17, entry_status="ENTRY_SUCCESS"),
        tuple_record(
            "EXACT_17_MEMBER_MATCH",
            "STAGE_A_UNCLASSIFIED_REFUSAL",
            17,
        ),
        tuple_record("KEYSET_DRIFT", "MISSING_ENVIRONMENT_NAME", 16, missing=("TEMP",)),
        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 18, surplus=("UNEXPECTED_NAME",)),
        *(
            tuple_record(
                "KEYSET_DRIFT",
                "UNKNOWN_ENVIRONMENT_NAME",
                18,
                surplus=(name,),
            )
            for name in REMOVED_STAGE_A_ENVIRONMENT_NAMES
        ),
        *(tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 18, surplus=(name,)) for name in ("HOME", "WINDIR")),
        *(
            tuple_record(
                "VALUE_DRIFT",
                "ENVIRONMENT_VALUE_DRIFT",
                17,
                value_drift=(name,),
            )
            for name in EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER
        ),
        tuple_record(
            "VALUE_DRIFT",
            "ENVIRONMENT_VALUE_DRIFT",
            17,
            value_drift=EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER,
        ),
        *(
            tuple_record(
                "VALUE_DRIFT",
                "ENVIRONMENT_BINDING_EMPTY",
                17,
                value_drift=(name,),
            )
            for name in BINDING_EMPTY_STAGE_A_ENVIRONMENT_NAMES
        ),
        tuple_record(
            "VALUE_DRIFT",
            "ENVIRONMENT_BINDING_EMPTY",
            17,
            value_drift=BINDING_EMPTY_STAGE_A_ENVIRONMENT_NAMES,
        ),
        tuple_record(
            "VALUE_DRIFT",
            "TEMP_TMP_MISMATCH",
            17,
            value_drift=("TEMP", "TMP"),
        ),
        tuple_record("LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME", "UNREPORTABLE_ENVIRONMENT_NAME", 1),
        tuple_record("LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME", "UNREPORTABLE_ENVIRONMENT_NAME", 64),
        tuple_record("LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME", "DUPLICATE_ENVIRONMENT_NAME", 2),
        tuple_record("LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME", "DUPLICATE_ENVIRONMENT_NAME", 64),
        *(tuple_record("OBSERVED_ENVIRONMENT_OVER_LIMIT", code, -1) for code in sorted(over_limit_codes)),
    ]
    aggregate_over_limit = tuple(f"UNEXPECTED_{index:02d}" for index in range(65))
    negative_cases = [
        tuple_record("NOT_REACHED", "UNKNOWN_ENVIRONMENT_NAME", -1),
        tuple_record("NOT_REACHED", "COOPERATIVE_DEADLINE_EXPIRED", 0),
        tuple_record("NOT_REACHED", "COOPERATIVE_DEADLINE_EXPIRED", -1, surplus=("UNEXPECTED_NAME",)),
        tuple_record("EXACT_17_MEMBER_MATCH", "NONE", 16, entry_status="ENTRY_SUCCESS"),
        tuple_record("EXACT_17_MEMBER_MATCH", "NONE", 17, value_drift=("TEMP",), entry_status="ENTRY_SUCCESS"),
        tuple_record("KEYSET_DRIFT", "MISSING_ENVIRONMENT_NAME", 15, missing=("TEMP",)),
        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 16, missing=("TEMP",)),
        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 17),
        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 18, surplus=("UNEXPECTED_NAME",), value_drift=("TEMP",)),
        tuple_record("VALUE_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 17, value_drift=("TEMP",)),
        tuple_record("VALUE_DRIFT", "ENVIRONMENT_VALUE_DRIFT", 16, value_drift=("TEMP",)),
        tuple_record("VALUE_DRIFT", "ENVIRONMENT_VALUE_DRIFT", 17, missing=("TMP",), value_drift=("TEMP",)),
        tuple_record("VALUE_DRIFT", "ENVIRONMENT_VALUE_DRIFT", 17),
        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 17, surplus=("HOMEDRIVE",)),
        tuple_record(
            "KEYSET_DRIFT",
            "UNKNOWN_ENVIRONMENT_NAME",
            18,
            surplus=("USERPROFILE",),
            value_drift=("MRIE_RULE99_STAGEA_ENTRY_SHA256",),
        ),
        tuple_record("VALUE_DRIFT", "TEMP_TMP_MISMATCH", 17, value_drift=("TEMP",)),
        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 18, surplus=("HOMEDRIVE",), value_drift=("TEMP",)),
        tuple_record(
            "VALUE_DRIFT",
            "TEMP_TMP_MISMATCH",
            17,
            value_drift=BINDING_EMPTY_STAGE_A_ENVIRONMENT_NAMES,
        ),
        tuple_record("LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME", "UNREPORTABLE_ENVIRONMENT_NAME", 0),
        tuple_record("LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME", "UNREPORTABLE_ENVIRONMENT_NAME", 65),
        tuple_record("LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME", "DUPLICATE_ENVIRONMENT_NAME", 1),
        tuple_record("LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME", "DUPLICATE_ENVIRONMENT_NAME", 65),
        tuple_record("LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME", "UNKNOWN_ENVIRONMENT_NAME", 2),
        tuple_record("LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME", "DUPLICATE_ENVIRONMENT_NAME", 2, missing=("TEMP",)),
        tuple_record("OBSERVED_ENVIRONMENT_OVER_LIMIT", "ENVIRONMENT_NAME_COUNT_BOUND_EXCEEDED", 64),
        tuple_record("OBSERVED_ENVIRONMENT_OVER_LIMIT", "ENVIRONMENT_DIAGNOSTIC_NAME_BOUND_EXCEEDED", 0),
        tuple_record("OBSERVED_ENVIRONMENT_OVER_LIMIT", "UNKNOWN_ENVIRONMENT_NAME", -1),
        tuple_record("OBSERVED_ENVIRONMENT_OVER_LIMIT", "ENVIRONMENT_NAME_COUNT_BOUND_EXCEEDED", -1, surplus=("UNEXPECTED_NAME",)),
        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 19, surplus=("ZZZ", "AAA")),
        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 19, surplus=("EXTRA", "EXTRA")),
        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 18, surplus=("lowercase",)),
        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 64, surplus=aggregate_over_limit),
        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 18, surplus=("UNEXPECTED_NAME",), values_persisted=True),
        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 18, surplus=("UNEXPECTED_NAME",), expected_name_count=18),
        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 18, surplus=("TEMP",)),
        tuple_record("VALUE_DRIFT", "ENVIRONMENT_VALUE_DRIFT", 17, value_drift=("UNEXPECTED_NAME",)),
        tuple_record("NOT_REACHED", "COOPERATIVE_DEADLINE_EXPIRED", -1, entry_status="ENTRY_SUCCESS"),
    ]
    assert all(expected_tuple_is_valid(record) for record in positive_cases)
    assert all(not expected_tuple_is_valid(record) for record in negative_cases)

    value_name_sets = tuple(
        (name,) for name in EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER
    ) + (
        ("TEMP", "TMP"),
        BINDING_EMPTY_STAGE_A_ENVIRONMENT_NAMES,
        ("PATH", "TEMP"),
        ("MRIE_RULE99_STAGEA_ENTRY_SHA256", "SYSTEMROOT"),
    )
    for refusal_code in sorted(value_codes):
        for value_drift_names in value_name_sets:
            record = tuple_record(
                "VALUE_DRIFT",
                refusal_code,
                17,
                value_drift=value_drift_names,
            )
            assert expected_tuple_is_valid(record) is value_tuple_is_compatible(
                refusal_code, value_drift_names
            )

    expected_values = {
        name: f"EXPECTED_{name}" for name in EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER
    }
    for name in LITERAL_EMPTY_STAGE_A_ENVIRONMENT_NAMES:
        expected_values[name] = ""
    expected_values["TEMP"] = "EXPECTED_TEMP_ROOT"
    expected_values["TMP"] = "EXPECTED_TEMP_ROOT"

    def classify_actual_values(
        overrides: dict[str, str],
    ) -> tuple[str, tuple[str, ...]]:
        actual = dict(expected_values)
        actual.update(overrides)
        drift_names = tuple(
            name
            for name in EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER
            if actual[name] != expected_values[name]
        )
        empty_governed_names = tuple(
            name
            for name in BINDING_EMPTY_STAGE_A_ENVIRONMENT_NAMES
            if actual[name] == ""
        )
        if empty_governed_names:
            return "ENVIRONMENT_BINDING_EMPTY", empty_governed_names
        if (
            drift_names == ("TEMP", "TMP")
            and actual["TEMP"] != ""
            and actual["TMP"] != ""
            and actual["TEMP"] != actual["TMP"]
        ):
            return "TEMP_TMP_MISMATCH", ("TEMP", "TMP")
        if drift_names:
            return "ENVIRONMENT_VALUE_DRIFT", drift_names
        return "NONE", ()

    constructive_emissions: list[
        tuple[dict[str, str], str, tuple[str, ...]]
    ] = []
    for mask in range(1, 1 << len(BINDING_EMPTY_STAGE_A_ENVIRONMENT_NAMES)):
        empty_subset = tuple(
            name
            for index, name in enumerate(BINDING_EMPTY_STAGE_A_ENVIRONMENT_NAMES)
            if mask & (1 << index)
        )
        constructive_emissions.append(
            (
                {name: "" for name in empty_subset},
                "ENVIRONMENT_BINDING_EMPTY",
                empty_subset,
            )
        )
    for name in EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER:
        constructive_emissions.append(
            (
                {
                    name: (
                        f"NONEMPTY_DRIFT_{name}"
                        if expected_values[name] == ""
                        else expected_values[name] + "_DRIFT"
                    )
                },
                "ENVIRONMENT_VALUE_DRIFT",
                (name,),
            )
        )
    constructive_emissions.extend(
        [
            (
                {"TEMP": "NONEMPTY_TEMP_A", "TMP": "NONEMPTY_TEMP_B"},
                "TEMP_TMP_MISMATCH",
                ("TEMP", "TMP"),
            ),
            (
                {"TEMP": "SAME_NONEMPTY_TEMP", "TMP": "SAME_NONEMPTY_TEMP"},
                "ENVIRONMENT_VALUE_DRIFT",
                ("TEMP", "TMP"),
            ),
            (
                {
                    "PATH": "NONEMPTY_DRIFT_PATH",
                    "TEMP": "NONEMPTY_TEMP_A",
                    "TMP": "NONEMPTY_TEMP_B",
                },
                "ENVIRONMENT_VALUE_DRIFT",
                ("PATH", "TEMP", "TMP"),
            ),
            (
                {
                    "PATH": "NONEMPTY_DRIFT_PATH",
                    "MRIE_RULE99_STAGEA_PLAN_PATH": "",
                    "TEMP": "NONEMPTY_TEMP_A",
                    "TMP": "NONEMPTY_TEMP_B",
                },
                "ENVIRONMENT_BINDING_EMPTY",
                ("MRIE_RULE99_STAGEA_PLAN_PATH",),
            ),
            (
                {
                    name: (
                        f"NONEMPTY_DRIFT_{name}"
                        if expected_values[name] == ""
                        else expected_values[name] + "_DRIFT"
                    )
                    for name in EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER
                },
                "ENVIRONMENT_VALUE_DRIFT",
                EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER,
            ),
        ]
    )
    for overrides, expected_code, expected_names_tuple in constructive_emissions:
        emitted_code, emitted_names = classify_actual_values(overrides)
        assert (emitted_code, emitted_names) == (
            expected_code,
            expected_names_tuple,
        )
        emitted_record = tuple_record(
            "VALUE_DRIFT",
            emitted_code,
            17,
            value_drift=emitted_names,
        )
        assert expected_tuple_is_valid(emitted_record)

    hash_binding_branch = _unique_span(
        validate_outcome,
        "validateEnvironmentDiagnostic(record);",
        "const intentClaim = requireIdentityClaim(",
    )
    _ordered(
        hash_binding_branch,
        "validateEnvironmentDiagnostic(record);",
        "const exactMalformedLaunchDiagnostic =",
        'record.entry_status === "ENTRY_REFUSED"',
        "exitCode === 2",
        'record.refusal_code === "LAUNCH_SHA256_BINDING_INVALID"',
        'record.environment_validation_disposition === "NOT_REACHED"',
        "record.expected_name_count === EXPECTED_ENVIRONMENT_NAMES.length",
        "record.actual_name_count === -1",
        "record.environment_values_persisted === false",
        "record.missing_names.length === 0",
        "record.surplus_names.length === 0",
        "record.value_drift_names.length === 0",
        "const unavailableMalformedLaunchHashes =",
        'record.entry_sha256 === "NOT_APPLICABLE"',
        'record.transport_sha256 === "NOT_APPLICABLE"',
        "const normalBoundHashes =",
        "record.entry_sha256 === binding.entrySha256",
        "record.transport_sha256 === binding.transportSha256",
        "(exactMalformedLaunchDiagnostic && !unavailableMalformedLaunchHashes)",
        "(!exactMalformedLaunchDiagnostic && !normalBoundHashes)",
        'throw refuse("ENTRY_OUTCOME_CROSSBINDING_MISMATCH")',
    )
    pre_diagnostic_crossbinding = validate_outcome[
        : validate_outcome.index("validateEnvironmentDiagnostic(record);")
    ]
    assert "record.entry_sha256 !== binding.entrySha256" not in pre_diagnostic_crossbinding
    assert "record.transport_sha256 !== binding.transportSha256" not in pre_diagnostic_crossbinding
    assert validate_outcome.count("validateEnvironmentDiagnostic(record);") == 1

    normal_entry_hash = FROZEN_IDENTITIES[
        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"
    ][1]
    normal_transport_hash = FROZEN_IDENTITIES[
        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"
    ][1]

    def composed_hash_path_is_valid(
        record: dict[str, object], exit_code: int
    ) -> bool:
        success = record["entry_status"] == "ENTRY_SUCCESS"
        if (
            (success and exit_code != 0)
            or (
                not success
                and (record["entry_status"] != "ENTRY_REFUSED" or exit_code != 2)
            )
            or (success and record["refusal_code"] != "NONE")
            or (
                not success
                and (
                    record["refusal_code"] == "NONE"
                    or re.fullmatch(
                        r"[A-Z0-9_]{1,96}", str(record["refusal_code"])
                    )
                    is None
                )
            )
        ):
            return False
        if not expected_tuple_is_valid(record):
            return False
        exact_malformed_launch = (
            record["entry_status"] == "ENTRY_REFUSED"
            and exit_code == 2
            and record["refusal_code"] == "LAUNCH_SHA256_BINDING_INVALID"
            and record["environment_validation_disposition"] == "NOT_REACHED"
            and record["expected_name_count"] == 17
            and record["actual_name_count"] == -1
            and record["environment_values_persisted"] is False
            and record["missing_names"] == ()
            and record["surplus_names"] == ()
            and record["value_drift_names"] == ()
        )
        unavailable_hashes = (
            record["entry_sha256"] == "NOT_APPLICABLE"
            and record["transport_sha256"] == "NOT_APPLICABLE"
        )
        normal_hashes = (
            record["entry_sha256"] == normal_entry_hash
            and record["transport_sha256"] == normal_transport_hash
        )
        return (
            exact_malformed_launch and unavailable_hashes
        ) or (not exact_malformed_launch and normal_hashes)

    launch_invalid = tuple_record(
        "NOT_REACHED", "LAUNCH_SHA256_BINDING_INVALID", -1
    )
    unclassified_early = tuple_record(
        "NOT_REACHED", "STAGE_A_UNCLASSIFIED_REFUSAL", -1
    )
    unclassified_after_exact = tuple_record(
        "EXACT_17_MEMBER_MATCH", "STAGE_A_UNCLASSIFIED_REFUSAL", 17
    )
    normal_value_refusal = tuple_record(
        "VALUE_DRIFT",
        "ENVIRONMENT_VALUE_DRIFT",
        17,
        value_drift=("PATH",),
    )
    exact_success = tuple_record(
        "EXACT_17_MEMBER_MATCH",
        "NONE",
        17,
        entry_status="ENTRY_SUCCESS",
    )
    malformed_launch_wrong_count = tuple_record(
        "NOT_REACHED", "LAUNCH_SHA256_BINDING_INVALID", 0
    )
    malformed_launch_with_names = tuple_record(
        "NOT_REACHED",
        "LAUNCH_SHA256_BINDING_INVALID",
        -1,
        value_drift=("TEMP",),
    )
    diagnostic_matrix = (
        (launch_invalid, True, True, 2),
        (unclassified_early, True, False, 2),
        (unclassified_after_exact, True, False, 2),
        (normal_value_refusal, True, False, 2),
        (exact_success, True, False, 0),
        (malformed_launch_wrong_count, False, False, 2),
        (malformed_launch_with_names, False, False, 2),
    )
    hash_pairs = (
        (normal_entry_hash, normal_transport_hash, "NORMAL"),
        ("NOT_APPLICABLE", "NOT_APPLICABLE", "UNAVAILABLE"),
        ("NOT_APPLICABLE", normal_transport_hash, "MIXED"),
        (normal_entry_hash, "NOT_APPLICABLE", "MIXED"),
        ("A" * 64, "B" * 64, "FORGED"),
    )
    for base_record, diagnostic_valid, exact_launch, required_exit in diagnostic_matrix:
        for entry_hash, transport_hash, pair_kind in hash_pairs:
            for exit_code in (0, 2):
                record = dict(base_record)
                record["entry_sha256"] = entry_hash
                record["transport_sha256"] = transport_hash
                expected_valid = (
                    diagnostic_valid
                    and exit_code == required_exit
                    and (
                        (exact_launch and pair_kind == "UNAVAILABLE")
                        or (not exact_launch and pair_kind == "NORMAL")
                    )
                )
                assert composed_hash_path_is_valid(record, exit_code) is expected_valid

    canonical_reserved_records = {
        "LAUNCH_SHA256_BINDING_INVALID": tuple_record(
            "NOT_REACHED", "LAUNCH_SHA256_BINDING_INVALID", -1
        ),
        "EXPECTED_ENVIRONMENT_NAME_COUNT_MISMATCH": tuple_record(
            "NOT_REACHED", "EXPECTED_ENVIRONMENT_NAME_COUNT_MISMATCH", -1
        ),
        "ENVIRONMENT_NAME_COUNT_BOUND_EXCEEDED": tuple_record(
            "OBSERVED_ENVIRONMENT_OVER_LIMIT",
            "ENVIRONMENT_NAME_COUNT_BOUND_EXCEEDED",
            -1,
        ),
        "UNREPORTABLE_ENVIRONMENT_NAME": tuple_record(
            "LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME",
            "UNREPORTABLE_ENVIRONMENT_NAME",
            1,
        ),
        "DUPLICATE_ENVIRONMENT_NAME": tuple_record(
            "LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME",
            "DUPLICATE_ENVIRONMENT_NAME",
            2,
        ),
        "ENVIRONMENT_DIAGNOSTIC_NAME_BOUND_EXCEEDED": tuple_record(
            "OBSERVED_ENVIRONMENT_OVER_LIMIT",
            "ENVIRONMENT_DIAGNOSTIC_NAME_BOUND_EXCEEDED",
            -1,
        ),
        "UNKNOWN_ENVIRONMENT_NAME": tuple_record(
            "KEYSET_DRIFT",
            "UNKNOWN_ENVIRONMENT_NAME",
            18,
            surplus=("UNEXPECTED_NAME",),
        ),
        "MISSING_ENVIRONMENT_NAME": tuple_record(
            "KEYSET_DRIFT",
            "MISSING_ENVIRONMENT_NAME",
            16,
            missing=("TEMP",),
        ),
        "ENVIRONMENT_BINDING_EMPTY": tuple_record(
            "VALUE_DRIFT",
            "ENVIRONMENT_BINDING_EMPTY",
            17,
            value_drift=("TEMP",),
        ),
        "TEMP_TMP_MISMATCH": tuple_record(
            "VALUE_DRIFT",
            "TEMP_TMP_MISMATCH",
            17,
            value_drift=("TEMP", "TMP"),
        ),
        "ENVIRONMENT_VALUE_DRIFT": tuple_record(
            "VALUE_DRIFT",
            "ENVIRONMENT_VALUE_DRIFT",
            17,
            value_drift=("PATH",),
        ),
        "CONFIGURATION_HOOK_PRESENT": tuple_record(
            "EXACT_17_MEMBER_MATCH", "CONFIGURATION_HOOK_PRESENT", 17
        ),
        "CONFIGURATION_HOOK_PREFIX_PRESENT": tuple_record(
            "EXACT_17_MEMBER_MATCH", "CONFIGURATION_HOOK_PREFIX_PRESENT", 17
        ),
    }
    assert tuple(canonical_reserved_records) == tuple(reserved_refusal_dispositions)
    environment_dispositions = (
        "NOT_REACHED",
        "EXACT_17_MEMBER_MATCH",
        "KEYSET_DRIFT",
        "VALUE_DRIFT",
        "LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME",
        "OBSERVED_ENVIRONMENT_OVER_LIMIT",
    )
    for refusal_reason, canonical_record in canonical_reserved_records.items():
        for disposition in environment_dispositions:
            for entry_status in ("ENTRY_REFUSED", "ENTRY_SUCCESS"):
                for exit_code in (0, 2):
                    for entry_hash, transport_hash, pair_kind in hash_pairs:
                        record = dict(canonical_record)
                        record["environment_validation_disposition"] = disposition
                        record["entry_status"] = entry_status
                        record["entry_sha256"] = entry_hash
                        record["transport_sha256"] = transport_hash
                        required_disposition = reserved_refusal_dispositions[
                            refusal_reason
                        ]
                        required_hash_kind = (
                            "UNAVAILABLE"
                            if refusal_reason == "LAUNCH_SHA256_BINDING_INVALID"
                            else "NORMAL"
                        )
                        expected_valid = (
                            required_disposition is not None
                            and disposition == required_disposition
                            and entry_status == "ENTRY_REFUSED"
                            and exit_code == 2
                            and pair_kind == required_hash_kind
                            and expected_tuple_is_valid(record)
                        )
                        assert (
                            composed_hash_path_is_valid(record, exit_code)
                            is expected_valid
                        )

        exact_match_normal_hash_adversary = tuple_record(
            "EXACT_17_MEMBER_MATCH", refusal_reason, 17
        )
        exact_match_normal_hash_adversary["entry_sha256"] = normal_entry_hash
        exact_match_normal_hash_adversary["transport_sha256"] = normal_transport_hash
        assert not composed_hash_path_is_valid(
            exact_match_normal_hash_adversary,
            2,
        )

    assert "validateEnvironmentDiagnostic(record);" in validate_outcome
    assert "environment_values_persisted" in validate_outcome
    assert "actual_name_count" in validate_outcome
    assert "expected_name_count" in validate_outcome
    assert "missing_names" in validate_outcome
    assert "surplus_names" in validate_outcome
    assert "value_drift_names" in validate_outcome

    runner = source[
        source.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    _ordered(
        runner,
        "validatedOutcome = validateEntryOutcome(outcomeRecord, binding, exitCode)",
        "rawRefusalCode === validatedOutcome.record.refusal_code",
        "refusalCode = validatedOutcome.record.refusal_code",
        "normalizedStderr = Buffer.from(refusalCode, \"ascii\")",
    )
    assert "ENTRY_OUTCOME_CROSSBINDING_MISMATCH" in validate_outcome


def test_entry_handler_client_request_and_header_readbacks_are_exact() -> None:
    source = _text(ENTRY)
    configure = _function_block(source, "New-MrieConfiguredHttpObjects")
    request_readback = _function_block(source, "Assert-MrieRequestReadback")
    plan = _function_block(source, "Assert-MriePlan")

    for token in (
        "$HandlerConstructor = $HandlerType.GetConstructor([Type]::EmptyTypes)",
        "$ClientConstructor = $ClientType.GetConstructor([Type[]] @($MessageHandlerType, [bool]))",
        "$RequestConstructor = $RequestType.GetConstructor([Type[]] @($MethodType, [Uri]))",
        "$GetMethodProperty = $MethodType.GetProperty('Get'",
        "$script:SendAsyncMethod = $ClientType.GetMethod(",
        "[Type[]] @($RequestType, $CompletionType, [System.Threading.CancellationToken])",
        "$script:HttpCompletionOptionResponseHeadersRead = [Enum]::Parse(",
        "$script:Handler = $HandlerConstructor.Invoke([object[]] @())",
        "$script:Client = $ClientConstructor.Invoke([object[]] @($Handler, $false))",
        "$script:Request = $RequestConstructor.Invoke([object[]] @($HttpGet, $Uri))",
    ):
        assert token in configure
    for prohibited in (
        "[System.Net.Http.HttpClientHandler]::new(",
        "[System.Net.Http.HttpClient]::new(",
        "[System.Net.Http.HttpRequestMessage]::new(",
    ):
        assert prohibited not in source
    assert source.count("[System.Threading.CancellationTokenSource]::new()") == 1

    setter_readback_pairs = {
        "$Handler.AllowAutoRedirect = $false": "$Handler.AllowAutoRedirect -ne $false",
        "$Handler.UseProxy = $false": "$Handler.UseProxy -ne $false",
        "$Handler.Proxy = $null": "$null -ne $Handler.Proxy",
        "$Handler.UseCookies = $false": "$Handler.UseCookies -ne $false",
        "$Handler.UseDefaultCredentials = $false": "$Handler.UseDefaultCredentials -ne $false",
        "$Handler.Credentials = $null": "$null -ne $Handler.Credentials",
        "$Handler.PreAuthenticate = $false": "$Handler.PreAuthenticate -ne $false",
        "$Handler.AutomaticDecompression = [System.Net.DecompressionMethods]::None": (
            "$Handler.AutomaticDecompression -ne [System.Net.DecompressionMethods]::None"
        ),
        "$Handler.MaxResponseHeadersLength = 64": "$Handler.MaxResponseHeadersLength -ne 64",
        "$Handler.CheckCertificateRevocationList = $false": (
            "$Handler.CheckCertificateRevocationList -ne $false"
        ),
    }
    for setter, readback in setter_readback_pairs.items():
        assert configure.count(setter) == 1
        assert configure.count(readback) == 1
        assert configure.index(setter) < configure.index(readback)
    assert "$Handler.ClientCertificates.Count -ne 0" in configure
    assert "$null -eq $CustomCallback" in configure
    assert "$null -ne $CustomCallback.Value" in configure
    assert "$Client.Timeout = [System.Threading.Timeout]::InfiniteTimeSpan" in configure
    assert "$Client.Timeout -ne [System.Threading.Timeout]::InfiniteTimeSpan" in configure
    assert "$DefaultHeaderCount -ne 0" in configure
    assert "$null -ne $Request.Content" in configure
    assert "$Request.Method.Method -cne 'GET'" in configure
    assert "$Request.Version -ne [Version]::new(1,1)" in configure
    assert "RequestUri" in configure
    assert "HTTP_REQUEST_SHAPE_MISMATCH" in configure
    assert "Assert-MrieRequestReadback $Plan $Uri $false" in configure

    expected_header_names = tuple(REQUEST_HEADERS)
    configured_header_names = _ps_array_literals(configure, "$ExpectedNames = @(")
    assert len(configured_header_names) == len(expected_header_names)
    assert set(configured_header_names) == set(expected_header_names)
    assert "$Plan.request_headers[$Name]" in configure
    for name, value in REQUEST_HEADERS.items():
        assert configure.count(f"'{name}'") >= 1
        assert value in plan
    assert "REQUEST_HEADER_ALLOWLIST_MISMATCH" in configure
    for token in (
        "HTTP_REQUEST_FINAL_SHAPE_MISMATCH",
        "REQUEST_HEADER_ALLOWLIST_MISMATCH",
        "REQUEST_HEADER_READBACK_MISSING",
        "REQUEST_HEADER_VALUE_MISMATCH",
        "HOST_HEADER_READBACK_MISMATCH",
        "$Request.Headers.TryGetValues([string] $Name, [ref] $Values)",
        "$Request.Headers.Host.IndexOf(':') -ge 0",
    ):
        assert token in request_readback


def test_entry_uri_host_authority_and_single_send_are_exact() -> None:
    source = _text(ENTRY)
    uri = _function_block(source, "Assert-MrieCanonicalUri")
    for token in (
        "https://",
        "IsDefaultPort",
        "$Uri.Port -ne 443",
        "$Uri.UserInfo -ne ''",
        "$Uri.Query -ne ''",
        "$Uri.Fragment -ne ''",
        "UriHostNameType]::Dns",
        "URI_DNS_HOST_REFUSED",
        "URI_NOT_CANONICAL",
    ):
        assert token in uri
    assert "^https://[^/]+:443" in uri
    assert "$Value -cne $Uri.AbsoluteUri" in uri

    live = _function_block(source, "Get-MrieLiveSource")
    request_readback = _function_block(source, "Assert-MrieRequestReadback")
    assert source.count("$SendAsyncMethod.Invoke(") == 1
    assert source.count("$script:SendAsyncMethod = $ClientType.GetMethod(") == 1
    assert source.count("$script:HttpCompletionOptionResponseHeadersRead = [Enum]::Parse(") == 1
    assert "$Cancellation.Token" in live
    assert "HttpMethod]::Head" not in source
    assert "HttpMethod]::Options" not in source
    assert "Range" not in _function_block(source, "New-MrieConfiguredHttpObjects")
    _ordered(
        live,
        "$Request.Headers.Host = $Uri.Host",
        "Assert-MrieRequestReadback $Plan $Uri $true",
        "$SendArguments = [object[]] @($Request, $HttpCompletionOptionResponseHeadersRead, $Cancellation.Token)",
        "Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'SEND_IMMEDIATELY_BEFORE'",
        "Assert-MrieHttpDeadline 'SEND_IMMEDIATELY_BEFORE'",
        "$script:AuthorityDisposition = 'CONSUMED_OR_UNRESOLVED'",
        "$script:ContactPhase = 'REQUEST_SEND_STARTED'",
        "$script:AuthorityConsumed = $true",
        "try { $SendTask = $SendAsyncMethod.Invoke($Client, $SendArguments) }",
        "catch { throw (New-MrieStageARefusal 'HTTP_SEND_INVOKE_REFUSED') }",
        "$script:Response = Wait-MrieHttpTask $SendTask 'SEND'",
        "$script:AuthorityDisposition = 'CONSUMED'",
        "$script:ContactPhase = 'RESPONSE_HEADERS_RECEIVED'",
    )
    assert live.count("$Request.Headers.Host = $Uri.Host") == 1
    assert (
        "-not [string]::Equals($Request.Headers.Host, $Uri.Host, "
        "[System.StringComparison]::Ordinal)"
    ) in request_readback
    _ordered(
        request_readback,
        "-not [string]::Equals($Request.Headers.Host, $Uri.Host, [System.StringComparison]::Ordinal)",
        "$Request.Headers.Host.IndexOf(':') -ge 0",
        "HOST_HEADER_READBACK_MISMATCH",
    )
    assert "$Request.Headers.Host.IndexOf(':') -ge 0" in request_readback
    assert "HOST_HEADER_READBACK_MISMATCH" in request_readback
    assert "REQUEST_HEADER_ALLOWLIST_MISMATCH" in request_readback
    assert "GetAwaiter().GetResult()" in _function_block(source, "Wait-MrieHttpTask")


def test_entry_response_framing_async_stream_exact_read_eof_and_utf8() -> None:
    source = _text(ENTRY)
    live = _function_block(source, "Get-MrieLiveSource")
    for token in (
        "$null -eq $Response",
        "$script:ObservedStatusCode = [int64] $Response.StatusCode",
        "$ObservedStatusCode -ne 200L",
        "$Response.Version -ne [Version]::new(1,1)",
        "$Response.Headers.TryGetValues('Location', [ref] $HeaderValues)",
        "$Response.Headers.TryGetValues('Transfer-Encoding', [ref] $HeaderValues)",
        "$Response.Headers.TryGetValues('Trailer', [ref] $HeaderValues)",
        "$Response.Content.Headers.TryGetValues('Content-Range', [ref] $HeaderValues)",
        "$HasLocation -or $HasTransferEncoding -or $HasTrailer -or $HasContentRange",
        "$Response.Content.Headers.ContentEncoding",
        "$Response.Content.Headers.ContentLength",
        "$null -eq $Length",
        "$LengthValue = [int64] $Length",
        "$LengthValue -lt 1L",
        "$LengthValue -gt [int64] $Plan.body_byte_limit",
        "$Media.MediaType -cne $Plan.expected_media_type",
        "Get-MrieSemanticHeaderBytes",
        "$Plan.response_header_byte_limit",
        "ReadAsStreamAsync()",
        "if (-not $StreamTask.IsCompleted)",
        "$script:ResponseStream = Wait-MrieHttpTask $StreamTask 'RESPONSE_STREAM_ACQUIRE'",
    ):
        assert token in live
    assert source.count("ReadAsStreamAsync()") == 1
    assert "RESPONSE_STREAM_ACQUIRE_IMMEDIATELY_BEFORE" in live
    assert "RESPONSE_STREAM_ACQUIRE_IMMEDIATELY_AFTER" in live

    read = _function_block(source, "Read-MrieExactEntityBytes")
    assert read.count("$Source.stream.ReadAsync($Buffer, 0, $Count, $Cancellation.Token)") == 1
    assert read.count("$Source.stream.ReadAsync($Buffer, 0, 1, $Cancellation.Token)") == 1
    _ordered(
        read,
        "$Offset -lt $Bytes.Length",
        "ENTITY_READ_BEFORE",
        "ENTITY_READ_IMMEDIATELY_BEFORE",
        "$Source.stream.ReadAsync($Buffer, 0, $Count, $Cancellation.Token)",
        "$Read = Wait-MrieHttpTask $ReadTask 'ENTITY_READ'",
        "ENTITY_READ_AFTER",
        "$Offset += $Read",
        "ENTITY_EOF_READ_BEFORE",
        "ENTITY_EOF_READ_IMMEDIATELY_BEFORE",
        "$Source.stream.ReadAsync($Buffer, 0, 1, $Cancellation.Token)",
        "$Extra = Wait-MrieHttpTask $EofTask 'ENTITY_EOF_READ'",
        "ENTITY_EOF_READ_AFTER",
        "$Extra -ne 0",
        "$script:RetrievalTime = [DateTimeOffset]::UtcNow",
        "UTF8_BOM_REFUSED",
        "$Utf8NoBomStrict.GetString($Bytes)",
    )
    assert source.count("[DateTimeOffset]::UtcNow") == 1


def test_entry_inert_mode_diverges_only_at_source_adapter() -> None:
    source = _text(ENTRY)
    inert = _function_block(source, "Get-MrieInertSource")
    assert ".SendAsync(" not in inert
    assert "$script:AuthorityConsumed" not in inert
    assert "$script:AuthorityDisposition" not in inert
    assert "Read-MrieBoundedDirectFile $FixturePath" in inert
    assert "ConvertFrom-MrieStageACanonicalJsonBytes" in inert
    assert "INERT_CHUNK_BOUND_REFUSED" in inert
    assert "INERT_CONTENT_LENGTH_MISMATCH" in inert
    assert "[System.IO.MemoryStream]::new" in inert
    assert "$Fixture.body_chunks -isnot [System.Array]" in inert
    assert "$Chunk -isnot [System.Array]" in inert
    assert "$Value -isnot [int64]" in inert

    main = _unique_span(source, "$Plan = [ordered]@{", "catch {\n    $Failure = $_")
    assert main.count("New-MrieConfiguredHttpObjects $Plan $Validated.uri") == 1
    assert main.count("$Source = Get-MrieInertSource") == 1
    assert main.count("$Source = Get-MrieLiveSource") == 1
    assert main.count("$Body = Read-MrieExactEntityBytes") == 1
    assert main.count("Write-MrieCreateOnceRecord $Plan.evidence_pending_path") == 1
    _ordered(
        main,
        "New-MrieConfiguredHttpObjects $Plan $Validated.uri",
        "Write-MrieCreateOnceRecord $Plan.intent_pending_path",
        "if ($Mode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL')",
        "$Source = Get-MrieInertSource",
        "$Source = Get-MrieLiveSource",
        "$Body = Read-MrieExactEntityBytes",
        "$RetrievalTime -lt $Validated.not_before",
        "Write-MrieCreateOnceRecord $Plan.evidence_pending_path",
    )
    common_suffix = main[main.index("$ObservedStatusCode =") :]
    assert "Fixture" not in common_suffix
    assert "SendAsync" not in common_suffix
    assert common_suffix.count("$Mode -eq 'RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE'") == 1
    live_freshness = _unique_span(
        common_suffix,
        "if ($Mode -eq 'RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE' -and\n"
        "                ($RetrievalTime -lt $Validated.not_before -or "
        "$RetrievalTime -gt $Validated.not_after))",
        "$EvidenceIdentity = Write-MrieCreateOnceRecord",
    )
    assert "$RetrievalTime -lt $Validated.not_before" in live_freshness
    assert "$RetrievalTime -gt $Validated.not_after" in live_freshness
    assert "FRESHNESS_POLICY_REFUSED" in live_freshness


def test_entry_freshness_validation_preserves_primary_before_publication() -> None:
    source = _text(ENTRY)
    main = _unique_span(source, "$Plan = [ordered]@{", "catch {\n    $Failure = $_")
    _ordered(
        main,
        "$Body = Read-MrieExactEntityBytes",
        "$FreshnessFailure = $null",
        "FRESHNESS_VALIDATION_IMMEDIATELY_BEFORE",
        "catch { $FreshnessFailure = $_ }",
        "if ($null -eq $FreshnessFailure)",
        "$Mode -eq 'RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE'",
        "$RetrievalTime -lt $Validated.not_before",
        "$RetrievalTime -gt $Validated.not_after",
        "New-MrieStageARefusal 'FRESHNESS_POLICY_REFUSED'",
        "catch { $FreshnessFailure = $_ }",
        "FRESHNESS_VALIDATION_IMMEDIATELY_AFTER",
        "catch { if ($null -eq $FreshnessFailure) { $FreshnessFailure = $_ } }",
        "if ($null -ne $FreshnessFailure) { throw $FreshnessFailure }",
        "$EvidenceIdentity = Write-MrieCreateOnceRecord",
    )
    assert main.count("catch { $FreshnessFailure = $_ }") == 2


def test_entry_direct_file_reads_and_hashes_have_adjacent_deadlines() -> None:
    source = _text(ENTRY)
    read = _function_block(source, "Read-MrieBoundedDirectFile")
    _ordered(
        read,
        "READ_FILE_OPEN_IMMEDIATELY_BEFORE",
        "$Stream = [System.IO.FileStream]::new(",
        "READ_FILE_OPEN_IMMEDIATELY_AFTER",
        "READ_FILE_CHUNK_BEFORE",
        "$Stream.Read($Bytes, $Offset, $Bytes.Length - $Offset)",
        "READ_FILE_CHUNK_AFTER",
        "$Offset += $Read",
        "READ_FILE_EOF_IMMEDIATELY_BEFORE",
        "$Stream.ReadByte()",
        "READ_FILE_EOF_IMMEDIATELY_AFTER",
        "Assert-MrieExistingDirectPath $Path 'File'",
        "$Hash = Get-MrieUpperSha256 $Bytes $DeadlineMilliseconds",
    )
    assert read.count("$Stream.ReadByte()") == 1
    assert "FILE_IDENTITY_MISMATCH" in read
    assert "Close-MrieStageADisposable $Stream" in read

    hashing = _function_block(source, "Get-MrieUpperSha256")
    _ordered(
        hashing,
        "SHA256_BEFORE",
        "[System.Security.Cryptography.SHA256]::Create()",
        "$Hasher.ComputeHash($Bytes)",
        "Close-MrieStageADisposable $Hasher",
        "SHA256_AFTER",
    )


def test_entry_canonical_parse_deadline_bracket_preserves_primary() -> None:
    source = _text(ENTRY)
    parse = _function_block(source, "ConvertFrom-MrieStageACanonicalJsonBytes")
    before = "($Label + '_CANONICAL_PARSE_BEFORE')"
    after = "($Label + '_CANONICAL_PARSE_AFTER')"
    assert parse.count(before) == 1
    assert parse.count(after) == 1
    assert parse.count("catch { $Primary = $_ }") == 2
    _ordered(
        parse,
        "$Primary = $null",
        before,
        "catch { $Primary = $_ }",
        "if ($null -eq $Primary)",
        "$Utf8NoBomStrict.GetString($Bytes)",
        "ConvertFrom-Json -InputObject $Text -ErrorAction Stop",
        "ConvertTo-MrieStageAPlainValue $Parsed",
        "ConvertTo-MrieStageACanonicalJsonText $Plain",
        "$CanonicalBytes[$Index]",
        "catch { $Primary = $_ }",
        after,
        "catch { if ($null -eq $Primary) { $Primary = $_ } }",
        "if ($null -ne $Primary) { throw $Primary }",
        "return $Plain",
    )
    _assert_tight_order(
        parse,
        (
            before,
            "catch { $Primary = $_ }",
            "if ($null -eq $Primary)",
        ),
        250,
    )
    _assert_tight_order(
        parse,
        (
            "ConvertFrom-Json -InputObject $Text -ErrorAction Stop",
            "ConvertTo-MrieStageAPlainValue $Parsed",
            "ConvertTo-MrieStageACanonicalJsonText $Plain",
        ),
        250,
    )
    canonical_after = parse.index(after)
    assert canonical_after > parse.index("catch { $Primary = $_ }", parse.index("ConvertFrom-Json"))
    assert canonical_after - parse.index("catch { $Primary = $_ }", parse.index("ConvertFrom-Json")) < 350


def test_entry_publication_write_dataflow_and_cleanup_are_exact() -> None:
    source = _text(ENTRY)
    publish = _function_block(source, "Write-MrieCreateOnceRecord")
    for token in (
        "[System.IO.FileMode]::CreateNew",
        "[System.IO.FileAccess]::ReadWrite",
        "[System.IO.FileShare]::None",
        "[System.IO.FileOptions]::WriteThrough",
        "$Count = [Math]::Min(65536, $Bytes.Length - $Offset)",
        "$Stream.Write($Bytes, $Offset, $Count)",
        "$Offset += $Count",
        "$Stream.Flush($true)",
        "Read-MrieBoundedDirectFile $Pending",
        "[System.IO.File]::Move($Pending, $Final)",
        "Read-MrieBoundedDirectFile $Final",
        "PENDING_READBACK_MISMATCH",
        "FINAL_READBACK_MISMATCH",
    ):
        assert publish.count(token) == 1
    _ordered(
        publish,
        "_CREATE_BEFORE",
        "[System.IO.FileStream]::new(",
        "_CREATE_AFTER",
        "_WRITE_BEFORE",
        "$Stream.Write($Bytes, $Offset, $Count)",
        "_WRITE_AFTER",
        "$Offset += $Count",
        "_FLUSH_IMMEDIATELY_BEFORE",
        "$Stream.Flush($true)",
        "_FLUSH_IMMEDIATELY_AFTER",
        "Read-MrieBoundedDirectFile $Pending",
        "_MOVE_BEFORE",
        "[System.IO.File]::Move($Pending, $Final)",
        "_MOVE_AFTER",
        "Read-MrieBoundedDirectFile $Final",
    )
    _assert_tight_order(
        publish,
        (
            "_CREATE_BEFORE",
            "[System.IO.FileStream]::new(",
            "_CREATE_AFTER",
        ),
        500,
    )
    _assert_tight_order(
        publish,
        (
            "_WRITE_BEFORE",
            "$Stream.Write($Bytes, $Offset, $Count)",
            "_WRITE_AFTER",
            "$Offset += $Count",
        ),
        220,
    )
    _assert_tight_order(
        publish,
        (
            "_FLUSH_IMMEDIATELY_BEFORE",
            "$Stream.Flush($true)",
            "_FLUSH_IMMEDIATELY_AFTER",
        ),
        180,
    )
    _assert_tight_order(
        publish,
        (
            "Read-MrieBoundedDirectFile $Pending $MaximumBytes '' $PublicationDeadlineMilliseconds",
            "Get-MrieUpperSha256 $Bytes $PublicationDeadlineMilliseconds",
            "_MOVE_BEFORE",
            "[System.IO.File]::Move($Pending, $Final)",
            "_MOVE_AFTER",
            "Read-MrieBoundedDirectFile $Final $MaximumBytes '' $PublicationDeadlineMilliseconds",
        ),
        500,
    )
    assert (
        "Close-MrieStageADisposable $Stream ($Label + '_PENDING_STREAM') "
        "([ref] $LocalFailure) $PublicationDeadlineMilliseconds"
    ) in publish

    cleanup = _function_block(source, "Close-MrieStageADisposable")
    _ordered(
        cleanup,
        "DISPOSE_BEFORE",
        "catch { $CleanupFailure = $_; $script:CleanupFailureObserved = $true }",
        "$Disposable.Dispose()",
        "if ($null -eq $CleanupFailure)",
        "DISPOSE_AFTER",
        "$null -eq $Primary.Value",
        "$Primary.Value = $CleanupFailure",
    )
    assert cleanup.index("$Disposable.Dispose()") > cleanup.index("DISPOSE_BEFORE")
    assert cleanup.index("DISPOSE_AFTER") > cleanup.index("$Disposable.Dispose()")
    assert cleanup.count("$script:CleanupFailureObserved = $true") == 3
    assert cleanup.count(
        "catch { $script:CleanupFailureObserved = $true; "
        "if ($null -eq $CleanupFailure) { $CleanupFailure = $_ } }"
    ) == 2

    finalizer = _unique_span(
        source,
        "finally {\n    Close-MrieStageADisposable $ResponseStream",
        "\n}\n}\ncatch {\n    $OuterFailure = $_",
    )
    expected_resources = (
        "$ResponseStream",
        "$FixtureStream",
        "$Response",
        "$Request",
        "$Client",
        "$Handler",
        "$Cancellation",
    )
    assert re.findall(r"(?m)^\s*Close-MrieStageADisposable\s+(\$[A-Za-z]+)", finalizer) == list(
        expected_resources
    )


def test_entry_parser_boundary_emergency_guard_and_normal_readiness_are_exact() -> None:
    source = _text(ENTRY)
    outer_start_token = "try {\n$RawEntryArguments = @($args)"
    outer_catch_token = "catch {\n    $OuterFailure = $_"
    outcome_start_token = "try {\n    $OutcomeAttempted = $true"
    emergency_function = _function_block(
        source, "Publish-MrieStageAPrecommonFatalOutcome"
    )

    assert source.count(outer_start_token) == 1
    assert source.count(outer_catch_token) == 1
    assert source.count(outcome_start_token) == 1
    assert source.count("$script:EmergencyOutcomePublicationArmed = $false") == 1
    assert source.count("$script:EmergencyOutcomePublicationArmed = $true") == 1
    assert source.count("$script:NormalOutcomePublicationReady = $false") == 1
    assert source.count("$script:NormalOutcomePublicationReady = $true") == 1

    outer_start = source.index(outer_start_token)
    outer_catch_start = source.index(outer_catch_token)
    outcome_start = source.index(outcome_start_token)
    _ordered(
        source[:outer_start],
        "$script:EmergencyOutcomePublicationArmed = $false",
        "$script:NormalOutcomePublicationReady = $false",
        "function Publish-MrieStageAPrecommonFatalOutcome",
    )
    assert source.index(emergency_function) < outer_start
    assert "[CmdletBinding()]" not in source

    argument_parser = _unique_span(
        source,
        "$RawEntryArguments = @($args)",
        "$script:PSModuleAutoLoadingPreference",
    )
    _ordered(
        argument_parser,
        "$RawEntryArguments = @($args)",
        "$RawEntryArguments.Count -ne 8",
        "for ($ArgumentIndex = 0; $ArgumentIndex -lt 8; $ArgumentIndex++)",
        "$RawEntryArguments[$ArgumentIndex] -isnot [string]",
        "$RawEntryArguments[0] -cne '-Mode'",
        "$RawEntryArguments[2] -cne '-ActionId'",
        "$RawEntryArguments[4] -cne '-Attempt'",
        "$RawEntryArguments[6] -cne '-PlanSha256'",
        "$RawEntryArguments[1] -cne 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL'",
        "$RawEntryArguments[1] -cne 'RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE'",
        "$RawEntryArguments[3] -cnotmatch '^[0-9a-f]{32}$'",
        "$RawEntryArguments[5] -cne 'attempt-000001'",
        "$RawEntryArguments[7] -cnotmatch '^[0-9A-F]{64}$'",
        "$Mode = $RawEntryArguments[1]",
        "$ActionId = $RawEntryArguments[3]",
        "$Attempt = $RawEntryArguments[5]",
        "$PlanSha256 = $RawEntryArguments[7]",
        "$RawEntryArguments = $null",
        "$script:EmergencyOutcomePublicationArmed = $true",
    )
    parser_with_outer_try = _unique_span(
        source,
        outer_start_token,
        "$script:EmergencyOutcomePublicationArmed = $true",
    )
    assert (
        len(parser_with_outer_try.encode("utf-8")),
        hashlib.sha256(parser_with_outer_try.encode("utf-8")).hexdigest().upper(),
    ) == (
        1_238,
        "BAA8829629B1FA45096B80293ED8E54D4F0B020F4C462D67076710E3A94E58EE",
    )
    assert source.count("$RawEntryArguments = @($args)") == 1
    assert source.count("$args") == 1
    assert argument_parser.count(
        "throw [System.InvalidOperationException]::new('STAGE_A_UNCLASSIFIED_REFUSAL')"
    ) == 4
    for variable, assignment in (
        ("$Mode", "$Mode = $RawEntryArguments[1]"),
        ("$ActionId", "$ActionId = $RawEntryArguments[3]"),
        ("$Attempt", "$Attempt = $RawEntryArguments[5]"),
        ("$PlanSha256", "$PlanSha256 = $RawEntryArguments[7]"),
    ):
        assert variable not in argument_parser[: argument_parser.index(assignment)]
        assert source.index(variable) == source.index(assignment)
    for forbidden in (
        "[Console]",
        "Write-",
        "[Environment]",
        "GetEnvironmentVariable",
        "[System.IO.",
        "Stopwatch",
        "$ProjectRoot",
        "$NamespaceRoot",
        "$Derived",
        "$Plan =",
    ):
        assert forbidden not in argument_parser

    assert outer_start < source.index("$ProjectRoot =")
    assert outer_start < source.index("function ConvertTo-MrieStageACanonicalJsonText")
    assert outer_start < source.index("$Plan = [ordered]@{")
    assert outer_start < source.index(
        "try {\n    if ($RawLaunchEntrySha256Binding -cnotmatch '^[0-9A-F]{64}$'"
    )
    assert (
        "$DerivedOutcomePendingPath = $DerivedOutcomePath + '.pending'\n"
        "$script:NormalOutcomePublicationReady = $true\n\n"
        "try {\n"
        "    if ($RawLaunchEntrySha256Binding -cnotmatch '^[0-9A-F]{64}$'"
    ) in source
    assert source.index("finally {\n    Close-MrieStageADisposable $ResponseStream") < outer_catch_start
    assert outer_catch_start < outcome_start
    guarded_body = source[outer_start:outer_catch_start]
    assert guarded_body.count("\nfunction ") == source.count("\nfunction ") - 1

    outer_catch = source[outer_catch_start:outcome_start]
    _ordered(
        outer_catch,
        "$OuterFailure = $_",
        "if (-not $script:EmergencyOutcomePublicationArmed)",
        "[Console]::Error.Write('ENTRY_OUTCOME_PUBLICATION_OR_READBACK_FAILED')",
        "exit 70",
        "if (-not $script:NormalOutcomePublicationReady)",
        "$EmergencyRefusal = Publish-MrieStageAPrecommonFatalOutcome",
        "$Mode $ActionId $Attempt $PlanSha256",
        "[Console]::Error.Write($EmergencyRefusal)",
        "exit 2",
        "catch {",
        "[Console]::Error.Write('ENTRY_OUTCOME_PUBLICATION_OR_READBACK_FAILED')",
        "exit 70",
        "$FailureVariable = Get-Variable -Name Failure -Scope Script -ErrorAction SilentlyContinue",
        "if ($null -eq $FailureVariable -or $null -eq $FailureVariable.Value)",
        "$script:Failure = $OuterFailure",
        "catch {",
        "$script:Failure = $OuterFailure",
    )
    assert outer_catch.count("$script:Failure = $OuterFailure") == 2
    assert "$script:Failure = $_" not in outer_catch
    assert outer_catch.count("Publish-MrieStageAPrecommonFatalOutcome") == 1
    assert source.count("Publish-MrieStageAPrecommonFatalOutcome") == 2

    outcome_catch_token = (
        "catch {\n"
        "    [Console]::Error.Write('ENTRY_OUTCOME_PUBLICATION_OR_READBACK_FAILED')"
    )
    outcome_catch_start = source.index(outcome_catch_token, outcome_start)
    outcome_publication = source[outcome_start:outcome_catch_start]
    assert outcome_publication.startswith(outcome_start_token)
    _ordered(
        outcome_publication,
        "$OutcomeAttempted = $true",
        "if ($null -eq $Stopwatch)",
        "$script:Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()",
        "$Status = 'ENTRY_SUCCESS'",
        "$Outcome = New-MrieEntryOutcomeRecord",
        "Write-MrieCreateOnceRecord $OutcomePendingPath $OutcomePath $OutcomeBytes",
    )

    outcome_catch = source[outcome_catch_start:source.index("\n\n$Stopwatch.Stop()", outcome_catch_start)]
    _ordered(
        outcome_catch,
        "[Console]::Error.Write('ENTRY_OUTCOME_PUBLICATION_OR_READBACK_FAILED')",
        "try {",
        "if ($null -ne $Stopwatch)",
        "$Stopwatch.Stop()",
        "catch {}",
        "exit 70",
    )
    assert outcome_catch.index(
        "[Console]::Error.Write('ENTRY_OUTCOME_PUBLICATION_OR_READBACK_FAILED')"
    ) < outcome_catch.index("$Stopwatch.Stop()")
    assert re.findall(r"(?m)^\s*exit\s+([0-9]+)\s*$", source) == [
        "70",
        "2",
        "70",
        "70",
        "2",
        "0",
    ]


def test_entry_emergency_publisher_is_self_contained_and_emits_exact_v4_tuples() -> None:
    source = _text(ENTRY)
    emergency = _function_block(source, "Publish-MrieStageAPrecommonFatalOutcome")
    assert source.index(emergency) < source.index("try {\n$RawEntryArguments = @($args)")
    for parameter in (
        "[string] $EmergencyMode",
        "[string] $EmergencyActionId",
        "[string] $EmergencyAttempt",
        "[string] $EmergencyPlanSha256",
    ):
        assert emergency.count(parameter) == 1

    for forbidden_dependency in (
        "New-MrieStageARefusal",
        "Get-MrieStageACode",
        "Assert-MrieStageADeadline",
        "Close-MrieStageADisposable",
        "Get-MrieUpperSha256",
        "ConvertTo-MrieStageACanonicalJsonText",
        "Get-MrieNormalizedInRootPath",
        "Assert-MrieExistingDirectPath",
        "Read-MrieBoundedDirectFile",
        "Write-MrieCreateOnceRecord",
        "New-MrieEntryOutcomeRecord",
        "$ModeContract",
        "$DerivedOutcomePath",
        "$DerivedOutcomePendingPath",
        "$Plan.",
    ):
        assert forbidden_dependency not in emergency

    _ordered(
        emergency,
        "$EmergencyProjectRoot = 'C:\\Projects\\Market Rotation Intelligence Engine'",
        "$EmergencyNamespaceRoot = [System.IO.Path]::Combine(",
        "'reports'",
        "'phase3d-rule99-public-official-document-text'",
        "$EmergencyDeadlineMilliseconds = 210000L",
        "$EmergencyMaximumOutcomeBytes = 262144L",
        "$EmergencyStopwatch = [System.Diagnostics.Stopwatch]::StartNew()",
        "$Slug = if($EmergencyMode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL')",
        "'inert-official-document-text-rehearsal'",
        "'public-official-document-text-evidence'",
        "$ActionRoot = [System.IO.Path]::Combine(",
        "$EmergencyNamespaceRoot",
        "'actions'",
        "$Slug",
        "$EmergencyActionId",
        "$EmergencyAttempt",
        "$EvidenceRoot = [System.IO.Path]::Combine($ActionRoot, 'evidence')",
        "$OutcomePath = [System.IO.Path]::Combine($EvidenceRoot, 'entry-outcome.json')",
        "$PendingPath = $OutcomePath + '.pending'",
    )
    assert re.findall(
        r"\[Environment\]::GetEnvironmentVariable\(\s*'([^']+)'",
        emergency,
    ) == [
        "MRIE_RULE99_STAGEA_ENTRY_SHA256",
        "MRIE_RULE99_STAGEA_TRANSPORT_SHA256",
    ]
    _ordered(
        emergency,
        "$RefusalCode = 'STAGE_A_UNCLASSIFIED_REFUSAL'",
        "$EntryBinding -cnotmatch '^[0-9A-F]{64}$'",
        "$TransportBinding -cnotmatch '^[0-9A-F]{64}$'",
        "$EntryBinding = 'NOT_APPLICABLE'",
        "$TransportBinding = 'NOT_APPLICABLE'",
        "$RefusalCode = 'LAUNCH_SHA256_BINDING_INVALID'",
    )
    binding_branch = _unique_span(
        emergency,
        "$RefusalCode = 'STAGE_A_UNCLASSIFIED_REFUSAL'",
        "if ($EmergencyMode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL')",
    )
    assert binding_branch.count("'NOT_APPLICABLE'") == 2
    assert binding_branch.count("'LAUNCH_SHA256_BINDING_INVALID'") == 1
    assert "else" not in binding_branch

    mode_branch = _unique_span(
        emergency,
        "if ($EmergencyMode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL')",
        "$OutcomeJson = (",
    )
    _ordered(
        mode_branch,
        "$AuthorityDisposition = 'NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT'",
        "$ContactPhase = 'INERT_FIXTURE_ONLY'",
        "$RetrievalClockAssurance = 'NOT_APPLICABLE'",
        "$RetrievalTimeDisposition = 'NOT_APPLICABLE'",
        "else {",
        "$AuthorityDisposition = 'NOT_CONSUMED_PROVED_PRECONTACT'",
        "$ContactPhase = 'PRECONTACT'",
        "$RetrievalClockAssurance = 'NOT_OBSERVED'",
        "$RetrievalTimeDisposition = 'NOT_CAPTURED_BEFORE_PROVED_ENTITY_EOF'",
    )

    outcome_template = _unique_span(
        emergency,
        "$OutcomeJson = (",
        "$Utf8NoBomStrict = [System.Text.UTF8Encoding]::new($false, $true)",
    )
    template_keys = tuple(re.findall(r'"([a-z0-9_]+)":', outcome_template))
    assert template_keys == tuple(sorted(ENTRY_OUTCOME_KEYS))
    assert len(template_keys) == 34
    assert (
        len(outcome_template.encode("utf-8")),
        hashlib.sha256(outcome_template.encode("utf-8")).hexdigest().upper(),
    ) == (
        1_759,
        "E2BBADB4DB5962C5061C194D72C98EC34EBC39E078E056E9E6E12F93D048DD3A",
    )
    for token in (
        ',"actual_name_count":-1',
        ',"authority_consumed":false',
        ',"cleanup_disposition":"CLEANUP_COMPLETE"',
        ',"content_encoding":"NOT_OBSERVED"',
        ',"content_length":0',
        ',"content_type":"NOT_OBSERVED"',
        ',"entry_status":"ENTRY_REFUSED"',
        ',"environment_validation_disposition":"NOT_REACHED"',
        ',"environment_values_persisted":false',
        ',"evidence_byte_count":0',
        ',"evidence_path":""',
        ',"evidence_sha256":"NOT_APPLICABLE"',
        ',"expected_name_count":17',
        ',"intent_byte_count":0',
        ',"intent_path":""',
        ',"intent_sha256":"NOT_APPLICABLE"',
        ',"missing_names":[]',
        ',"observed_status_code":0',
        ',"retrieval_time_utc":""',
        ',"schema":"mrie.rule99.public_official_document_text.entry_outcome.v4"',
        ',"surplus_names":[]',
        ',"terminal_ownership":"OUTER_TRANSPORT_SOLE_OWNER"',
        ',"value_drift_names":[]}',
    ):
        assert token in outcome_template
    for fragment in (
        "'{\"action_id\":\"' + $EmergencyActionId",
        "',\"attempt\":\"' + $EmergencyAttempt",
        "',\"authority_disposition\":\"' + $AuthorityDisposition",
        "',\"contact_phase\":\"' + $ContactPhase",
        "',\"entry_sha256\":\"' + $EntryBinding",
        "',\"mode\":\"' + $EmergencyMode",
        "',\"plan_sha256\":\"' + $EmergencyPlanSha256",
        "'\",\"refusal_code\":\"' + $RefusalCode",
        "'\",\"retrieval_clock_assurance\":\"' + $RetrievalClockAssurance",
        "'\",\"retrieval_time_disposition\":\"' + $RetrievalTimeDisposition",
        "',\"transport_sha256\":\"' + $TransportBinding",
    ):
        assert outcome_template.count(fragment) == 1
    assert (
        "$OutcomeBytes = $Utf8NoBomStrict.GetBytes($OutcomeJson + \"`n\")"
        in emergency
    )

    def expected_record(
        mode: str,
        entry_sha256: str,
        transport_sha256: str,
        refusal_code: str,
    ) -> dict[str, object]:
        inert = mode == "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL"
        return {
            "action_id": "0123456789abcdef0123456789abcdef",
            "actual_name_count": -1,
            "attempt": "attempt-000001",
            "authority_consumed": False,
            "authority_disposition": (
                "NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT"
                if inert
                else "NOT_CONSUMED_PROVED_PRECONTACT"
            ),
            "cleanup_disposition": "CLEANUP_COMPLETE",
            "contact_phase": "INERT_FIXTURE_ONLY" if inert else "PRECONTACT",
            "content_encoding": "NOT_OBSERVED",
            "content_length": 0,
            "content_type": "NOT_OBSERVED",
            "entry_sha256": entry_sha256,
            "entry_status": "ENTRY_REFUSED",
            "environment_validation_disposition": "NOT_REACHED",
            "environment_values_persisted": False,
            "evidence_byte_count": 0,
            "evidence_path": "",
            "evidence_sha256": "NOT_APPLICABLE",
            "expected_name_count": 17,
            "intent_byte_count": 0,
            "intent_path": "",
            "intent_sha256": "NOT_APPLICABLE",
            "missing_names": [],
            "mode": mode,
            "observed_status_code": 0,
            "plan_sha256": "A" * 64,
            "refusal_code": refusal_code,
            "retrieval_clock_assurance": "NOT_APPLICABLE" if inert else "NOT_OBSERVED",
            "retrieval_time_disposition": (
                "NOT_APPLICABLE"
                if inert
                else "NOT_CAPTURED_BEFORE_PROVED_ENTITY_EOF"
            ),
            "retrieval_time_utc": "",
            "schema": ENTRY_OUTCOME_SCHEMA,
            "surplus_names": [],
            "terminal_ownership": "OUTER_TRANSPORT_SOLE_OWNER",
            "transport_sha256": transport_sha256,
            "value_drift_names": [],
        }

    exact_entry = FROZEN_IDENTITIES[
        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"
    ][1]
    exact_transport = FROZEN_IDENTITIES[
        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"
    ][1]
    for mode in EXPECTED_MODES:
        for entry_sha, transport_sha, refusal in (
            (exact_entry, exact_transport, "STAGE_A_UNCLASSIFIED_REFUSAL"),
            ("NOT_APPLICABLE", "NOT_APPLICABLE", "LAUNCH_SHA256_BINDING_INVALID"),
        ):
            record = expected_record(mode, entry_sha, transport_sha, refusal)
            assert set(record) == ENTRY_OUTCOME_KEYS
            canonical = json.dumps(
                record, ensure_ascii=True, sort_keys=True, separators=(",", ":")
            ) + "\n"
            assert tuple(json.loads(canonical)) == template_keys
            assert canonical.encode("utf-8").endswith(b"\n")
            assert len(canonical.encode("utf-8")) < 262_144


def test_entry_emergency_create_once_move_readback_cleanup_and_deadlines_are_exact() -> None:
    source = _text(ENTRY)
    emergency = _function_block(source, "Publish-MrieStageAPrecommonFatalOutcome")
    direct_directory = _unique_span(
        emergency,
        "$AssertEmergencyDirectDirectory = {",
        "$AssertEmergencyLeafAbsent = {",
    )
    _ordered(
        direct_directory,
        "EMERGENCY_DIRECTORY_NORMALIZE_BEFORE",
        "[System.IO.Path]::GetFullPath($Candidate)",
        "NONCANONICAL_PATH",
        "$Full.StartsWith($RootWithSlash, [System.StringComparison]::OrdinalIgnoreCase)",
        "PATH_ESCAPE",
        "EMERGENCY_DIRECTORY_NORMALIZE_AFTER",
        "EMERGENCY_ROOT_PROBE_BEFORE",
        "[System.IO.DirectoryInfo]::new($EmergencyProjectRoot)",
        "PROJECT_ROOT_NOT_DIRECT",
        "EMERGENCY_ROOT_PROBE_AFTER",
        "foreach ($Part in $Relative.Split([System.IO.Path]::DirectorySeparatorChar))",
        "EMERGENCY_DIRECTORY_COMPONENT_PROBE_BEFORE",
        "[System.IO.DirectoryInfo]::new($Current)",
        "DIRECT_DIRECTORY_REQUIRED",
        "EMERGENCY_DIRECTORY_COMPONENT_PROBE_AFTER",
    )
    assert direct_directory.count("[System.IO.FileAttributes]::ReparsePoint") == 2

    leaf_and_file = _unique_span(
        emergency,
        "$AssertEmergencyLeafAbsent = {",
        "$ReadEmergencyDirectFile = {",
    )
    _ordered(
        leaf_and_file,
        "$Label + '_ABSENCE_PROBE_BEFORE'",
        "[System.IO.File]::Exists($Candidate)",
        "[System.IO.Directory]::Exists($Candidate)",
        "PUBLICATION_COLLISION",
        "$Label + '_ABSENCE_PROBE_AFTER'",
        "$AssertEmergencyDirectFile = {",
        "$AssertEmergencyDirectDirectory ([System.IO.Path]::GetDirectoryName($Candidate))",
        "$Label + '_DIRECT_FILE_PROBE_BEFORE'",
        "[System.IO.FileInfo]::new($Candidate)",
        "[System.IO.FileAttributes]::ReparsePoint",
        "DIRECT_FILE_REQUIRED",
        "$Label + '_DIRECT_FILE_PROBE_AFTER'",
    )
    assert re.findall(
        r"AssertEmergencyDeadline\s+'([^']+)'", emergency
    ) == [
        "EMERGENCY_SHA256_BEFORE",
        "EMERGENCY_SHA256_AFTER",
        "EMERGENCY_DIRECTORY_NORMALIZE_BEFORE",
        "EMERGENCY_DIRECTORY_NORMALIZE_AFTER",
        "EMERGENCY_ROOT_PROBE_BEFORE",
        "EMERGENCY_ROOT_PROBE_AFTER",
        "EMERGENCY_DIRECTORY_COMPONENT_PROBE_BEFORE",
        "EMERGENCY_DIRECTORY_COMPONENT_PROBE_AFTER",
        "EMERGENCY_ENTRY_BINDING_READ_BEFORE",
        "EMERGENCY_ENTRY_BINDING_READ_AFTER",
        "EMERGENCY_TRANSPORT_BINDING_READ_BEFORE",
        "EMERGENCY_TRANSPORT_BINDING_READ_AFTER",
        "EMERGENCY_CREATE_BEFORE",
        "EMERGENCY_CREATE_AFTER",
        "EMERGENCY_WRITE_BEFORE",
        "EMERGENCY_WRITE_AFTER",
        "EMERGENCY_FLUSH_BEFORE",
        "EMERGENCY_FLUSH_AFTER",
        "EMERGENCY_MOVE_BEFORE",
        "EMERGENCY_MOVE_AFTER",
    ]
    hash_operation = _unique_span(
        emergency,
        "$GetEmergencySha256 = {",
        "$AssertEmergencyDirectDirectory = {",
    )
    assert (
        len(hash_operation.encode("utf-8")),
        hashlib.sha256(hash_operation.encode("utf-8")).hexdigest().upper(),
    ) == (
        1_006,
        "845CEEDAD3C97FA157C53D65ECC1BF65F9B05C68469CA0E690052E5138F7D6AD",
    )
    assert hash_operation.count("$Hasher.ComputeHash($Bytes)") == 1
    assert (
        "try { & $AssertEmergencyDeadline 'EMERGENCY_SHA256_BEFORE' }\n"
        "        catch { $HashFailure = $_ }\n"
        "        if ($null -eq $HashFailure) {\n"
        "            try {\n"
        "                $Hasher = [System.Security.Cryptography.SHA256]::Create()\n"
        "                $Digest = $Hasher.ComputeHash($Bytes)"
    ) in hash_operation
    assert (
        "& $CloseEmergencyDisposable $Hasher 'EMERGENCY_SHA256' ([ref] $HashFailure)\n"
        "        try { & $AssertEmergencyDeadline 'EMERGENCY_SHA256_AFTER' }\n"
        "        catch { if ($null -eq $HashFailure) { $HashFailure = $_ } }"
    ) in hash_operation

    environment_reads = _unique_span(
        emergency,
        "& $AssertEmergencyDeadline 'EMERGENCY_ENTRY_BINDING_READ_BEFORE'",
        "$RefusalCode = 'STAGE_A_UNCLASSIFIED_REFUSAL'",
    )
    assert (
        len(environment_reads.encode("utf-8")),
        hashlib.sha256(environment_reads.encode("utf-8")).hexdigest().upper(),
    ) == (
        608,
        "3378C423EECE80F6D1B158FF49AF216F22140682C7A2EFC68E6BB1395D1B276C",
    )
    for snippet in (
        "& $AssertEmergencyDeadline 'EMERGENCY_ENTRY_BINDING_READ_BEFORE'\n"
        "        $EntryBinding = [string] [Environment]::GetEnvironmentVariable(\n"
        "            'MRIE_RULE99_STAGEA_ENTRY_SHA256',\n"
        "            'Process'\n"
        "        )\n"
        "        & $AssertEmergencyDeadline 'EMERGENCY_ENTRY_BINDING_READ_AFTER'",
        "& $AssertEmergencyDeadline 'EMERGENCY_TRANSPORT_BINDING_READ_BEFORE'\n"
        "        $TransportBinding = [string] [Environment]::GetEnvironmentVariable(\n"
        "            'MRIE_RULE99_STAGEA_TRANSPORT_SHA256',\n"
        "            'Process'\n"
        "        )\n"
        "        & $AssertEmergencyDeadline 'EMERGENCY_TRANSPORT_BINDING_READ_AFTER'",
    ):
        assert environment_reads.count(snippet) == 1

    close = _unique_span(
        emergency,
        "$CloseEmergencyDisposable = {",
        "$GetEmergencySha256 = {",
    )
    assert (
        len(close.encode("utf-8")),
        hashlib.sha256(close.encode("utf-8")).hexdigest().upper(),
    ) == (
        741,
        "DE97BF0CE14CBB5F88A910E5DABCB285C3F9086DB840EFC0208185285B0BB720",
    )
    _ordered(
        close,
        "_DISPOSE_BEFORE",
        "catch { $CleanupFailure = $_ }",
        "$Disposable.Dispose()",
        "if ($null -eq $CleanupFailure)",
        "_DISPOSE_AFTER",
        "$null -eq $Primary.Value",
        "$Primary.Value = $CleanupFailure",
    )
    assert close.index("$Disposable.Dispose()") > close.index("_DISPOSE_BEFORE")
    assert close.index("_DISPOSE_AFTER") > close.index("$Disposable.Dispose()")
    assert (
        "try { & $AssertEmergencyDeadline ($Label + '_DISPOSE_BEFORE') }\n"
        "        catch { $CleanupFailure = $_ }\n"
        "        try { $Disposable.Dispose() }\n"
        "        catch { if ($null -eq $CleanupFailure) { $CleanupFailure = $_ } }\n"
        "        try { & $AssertEmergencyDeadline ($Label + '_DISPOSE_AFTER') }"
    ) in close

    readback = _unique_span(
        emergency,
        "$ReadEmergencyDirectFile = {",
        "    try {\n        if (($EmergencyMode",
    )
    assert (
        len(readback.encode("utf-8")),
        hashlib.sha256(readback.encode("utf-8")).hexdigest().upper(),
    ) == (
        2_167,
        "7105559DB5C09666D53C46C42B293064F5BB0FA1D52551C11D5D476D1C434AC8",
    )
    for token in (
        "[System.IO.FileMode]::Open",
        "[System.IO.FileAccess]::Read",
        "[System.IO.FileShare]::Read",
        "[System.IO.FileOptions]::SequentialScan",
        "$Stream.Read($Bytes, $Offset, $Count)",
        "$Offset += $Read",
        "$Stream.ReadByte()",
        "& $AssertEmergencyDirectFile $Candidate $Label",
        "& $CloseEmergencyDisposable $Stream",
        "& $GetEmergencySha256 $Bytes",
    ):
        assert token in readback
    _ordered(
        readback,
        "_OPEN_BEFORE",
        "[System.IO.FileStream]::new(",
        "_OPEN_AFTER",
        "_READ_BEFORE",
        "$Stream.Read($Bytes, $Offset, $Count)",
        "_READ_AFTER",
        "$Offset += $Read",
        "_EOF_BEFORE",
        "$Stream.ReadByte()",
        "_EOF_AFTER",
        "& $AssertEmergencyDirectFile $Candidate $Label",
        "finally { & $CloseEmergencyDisposable $Stream",
        "& $GetEmergencySha256 $Bytes",
    )
    for snippet in (
        "& $AssertEmergencyDeadline ($Label + '_OPEN_BEFORE')\n"
        "            $Stream = [System.IO.FileStream]::new(\n"
        "                $Candidate,\n"
        "                [System.IO.FileMode]::Open,\n"
        "                [System.IO.FileAccess]::Read,\n"
        "                [System.IO.FileShare]::Read,\n"
        "                4096,\n"
        "                [System.IO.FileOptions]::SequentialScan\n"
        "            )\n"
        "            & $AssertEmergencyDeadline ($Label + '_OPEN_AFTER')",
        "& $AssertEmergencyDeadline ($Label + '_READ_BEFORE')\n"
        "                $Read = $Stream.Read($Bytes, $Offset, $Count)\n"
        "                & $AssertEmergencyDeadline ($Label + '_READ_AFTER')",
        "& $AssertEmergencyDeadline ($Label + '_EOF_BEFORE')\n"
        "            if ($Stream.ReadByte() -ne -1) {\n"
        "                throw [System.InvalidOperationException]::new('EXCESS_FILE_BYTES')\n"
        "            }\n"
        "            & $AssertEmergencyDeadline ($Label + '_EOF_AFTER')",
    ):
        assert readback.count(snippet) == 1

    publication = emergency[emergency.index("$OutcomeBytes =") :]
    publication_operations = _unique_span(
        emergency,
        "$OutcomeBytes = $Utf8NoBomStrict.GetBytes",
        "        return $RefusalCode",
    )
    assert (
        len(publication_operations.encode("utf-8")),
        hashlib.sha256(publication_operations.encode("utf-8")).hexdigest().upper(),
    ) == (
        3_166,
        "0026072898C20275C89CC91C4E7CF3E216020552F05031F979FD1A7084B5BDB4",
    )
    for token in (
        "[System.IO.FileMode]::CreateNew",
        "[System.IO.FileAccess]::ReadWrite",
        "[System.IO.FileShare]::None",
        "[System.IO.FileOptions]::WriteThrough",
        "$Count = [Math]::Min(65536, $OutcomeBytes.Length - $Offset)",
        "$PendingStream.Write($OutcomeBytes, $Offset, $Count)",
        "$Offset += $Count",
        "$PendingStream.Flush($true)",
        "$PendingReadback.byte_count -ne $OutcomeBytes.Length",
        "$PendingReadback.sha256 -cne $ExpectedHash",
        "[System.IO.File]::Move($PendingPath, $OutcomePath)",
        "$FinalReadback.byte_count -ne $OutcomeBytes.Length",
        "$FinalReadback.sha256 -cne $ExpectedHash",
    ):
        assert publication.count(token) == 1
    _ordered(
        publication,
        "EMERGENCY_PENDING_INITIAL",
        "EMERGENCY_FINAL_INITIAL",
        "EMERGENCY_CREATE_BEFORE",
        "[System.IO.FileStream]::new(",
        "EMERGENCY_CREATE_AFTER",
        "EMERGENCY_WRITE_BEFORE",
        "$PendingStream.Write($OutcomeBytes, $Offset, $Count)",
        "EMERGENCY_WRITE_AFTER",
        "$Offset += $Count",
        "EMERGENCY_FLUSH_BEFORE",
        "$PendingStream.Flush($true)",
        "EMERGENCY_FLUSH_AFTER",
        "& $CloseEmergencyDisposable $PendingStream",
        "$PendingReadback = & $ReadEmergencyDirectFile",
        "$PendingReadback.byte_count -ne $OutcomeBytes.Length",
        "& $AssertEmergencyDirectDirectory $EvidenceRoot",
        "EMERGENCY_PENDING_PREMOVE",
        "EMERGENCY_FINAL_PREMOVE",
        "EMERGENCY_MOVE_BEFORE",
        "[System.IO.File]::Move($PendingPath, $OutcomePath)",
        "EMERGENCY_MOVE_AFTER",
        "EMERGENCY_PENDING_POSTMOVE",
        "EMERGENCY_FINAL_POSTMOVE",
        "$FinalReadback = & $ReadEmergencyDirectFile",
        "$FinalReadback.byte_count -ne $OutcomeBytes.Length",
        "EMERGENCY_PENDING_FINAL",
        "return $RefusalCode",
        "$EmergencyStopwatch.Stop()",
    )
    for snippet in (
        "& $AssertEmergencyDeadline 'EMERGENCY_CREATE_BEFORE'\n"
        "            $PendingStream = [System.IO.FileStream]::new(\n"
        "                $PendingPath,\n"
        "                [System.IO.FileMode]::CreateNew,\n"
        "                [System.IO.FileAccess]::ReadWrite,\n"
        "                [System.IO.FileShare]::None,\n"
        "                4096,\n"
        "                [System.IO.FileOptions]::WriteThrough\n"
        "            )\n"
        "            & $AssertEmergencyDeadline 'EMERGENCY_CREATE_AFTER'",
        "& $AssertEmergencyDeadline 'EMERGENCY_WRITE_BEFORE'\n"
        "                $PendingStream.Write($OutcomeBytes, $Offset, $Count)\n"
        "                & $AssertEmergencyDeadline 'EMERGENCY_WRITE_AFTER'",
        "& $AssertEmergencyDeadline 'EMERGENCY_FLUSH_BEFORE'\n"
        "            $PendingStream.Flush($true)\n"
        "            & $AssertEmergencyDeadline 'EMERGENCY_FLUSH_AFTER'",
        "& $AssertEmergencyDeadline 'EMERGENCY_MOVE_BEFORE'\n"
        "        [System.IO.File]::Move($PendingPath, $OutcomePath)\n"
        "        & $AssertEmergencyDeadline 'EMERGENCY_MOVE_AFTER'",
    ):
        assert publication_operations.count(snippet) == 1
    for pair in (
        ("EMERGENCY_ENTRY_BINDING_READ_BEFORE", "EMERGENCY_ENTRY_BINDING_READ_AFTER"),
        ("EMERGENCY_TRANSPORT_BINDING_READ_BEFORE", "EMERGENCY_TRANSPORT_BINDING_READ_AFTER"),
    ):
        assert emergency.index(pair[0]) < emergency.index(pair[1])
    for pair in (
        ("EMERGENCY_CREATE_BEFORE", "EMERGENCY_CREATE_AFTER"),
        ("EMERGENCY_WRITE_BEFORE", "EMERGENCY_WRITE_AFTER"),
        ("EMERGENCY_FLUSH_BEFORE", "EMERGENCY_FLUSH_AFTER"),
        ("EMERGENCY_MOVE_BEFORE", "EMERGENCY_MOVE_AFTER"),
    ):
        assert publication.index(pair[0]) < publication.index(pair[1])

    assert emergency.count("[System.IO.File]::Move(") == 1
    assert source.count("[System.IO.File]::Move(") == 2
    for forbidden in (
        "CreateHardLink",
        "HardLink",
        "CreateSymbolicLink",
        "DllImport",
        "GetProcAddress",
        "LoadLibrary",
        "Add-Type",
        "Import-Module",
        "Remove-Item",
        "Move-Item",
        "Rename-Item",
        "New-Item",
        "Set-Content",
        "Add-Content",
        "Out-File",
        "[System.IO.File]::Delete",
        "[System.IO.File]::Copy",
        "[System.IO.File]::Replace",
        "[System.IO.File]::WriteAllBytes",
        "[System.IO.File]::WriteAllText",
        "[System.IO.File]::OpenWrite",
        "[System.IO.FileInfo]::MoveTo",
        "[System.IO.FileInfo]::CopyTo",
        "[System.IO.StreamWriter]",
        "[System.IO.BinaryWriter]",
        "[System.IO.FileMode]::Create,",
        "[System.IO.FileMode]::OpenOrCreate",
        "[System.IO.FileMode]::Truncate",
        "[System.IO.FileMode]::Append",
        "Get-Content",
        "ReadAllBytes",
        "ReadAllText",
        "ConvertFrom-Json",
        "ConvertTo-Json",
        "JsonDocument",
        "JsonSerializer",
        "JavaScriptSerializer",
        "XmlDocument",
        "XDocument",
        "[System.Reflection.Assembly]::Load",
        "Assembly]::LoadFrom",
        "Assembly]::LoadFile",
        "$LiveProviderOrigins",
        "provider_label",
        "canonical_uri",
        "source_intent",
        "source_object",
        "FixturePath",
        "fixture_path",
        "inert_response",
        "System.Net.",
        "HttpClient",
        "WebClient",
        "Invoke-WebRequest",
        "Invoke-RestMethod",
        "System.Net.Sockets",
        "System.Net.Dns",
        "Start-Process",
        "[System.Diagnostics.Process]::Start",
        "CreateProcess",
        "cmd.exe",
        "powershell.exe",
        "pwsh.exe",
        "retry",
        "fallback",
    ):
        assert forbidden.lower() not in emergency.lower()


def test_transport_rule169_pin_only_preserves_outcome_validators_byte_exact() -> None:
    transport = _text(TRANSPORT)
    expected = {
        "validateEnvironmentDiagnostic": (
            4_929,
            "B6FDD4B622D8906128ACC3E8081EB3A7EAB3BA952B0B3517ADC9C7D4789C0314",
        ),
        "validateEntryOutcome": (
            10_402,
            "885FDE7B98AB94FB0305E200841DED74718BBCBAA0080455E58FE990288C08A7",
        ),
    }
    for name, identity in expected.items():
        block = _function_block(transport, name).encode("utf-8")
        assert (len(block), hashlib.sha256(block).hexdigest().upper()) == identity


def test_entry_outcome_schema_paths_polarity_and_sole_transport_ownership_are_exact() -> None:
    source = _text(ENTRY)
    transport = _text(TRANSPORT)
    emergency = _function_block(source, "Publish-MrieStageAPrecommonFatalOutcome")
    assert source.count(ENTRY_OUTCOME_SCHEMA) == 2
    assert emergency.count(ENTRY_OUTCOME_SCHEMA) == 1
    assert source[source.index("$OutcomeSchema =") :].count(ENTRY_OUTCOME_SCHEMA) == 1
    assert transport.count(ENTRY_OUTCOME_SCHEMA) == 1
    assert "mrie.rule99.public_official_document_text.entry_outcome.v1" not in source
    assert "mrie.rule99.public_official_document_text.entry_outcome.v2" not in source
    assert "mrie.rule99.public_official_document_text.entry_outcome.v3" not in source
    assert "mrie.rule99.public_official_document_text.entry_outcome.v2" not in transport
    assert "mrie.rule99.public_official_document_text.entry_outcome.v3" not in transport
    assert "New-MrieTerminalRecord" not in source
    assert "$TerminalAttempted" not in source
    outcome = _function_block(source, "New-MrieEntryOutcomeRecord")
    outcome_keys = _ps_hashtable_keys(outcome, "return [ordered]@{")
    assert set(outcome_keys) == ENTRY_OUTCOME_KEYS
    assert len(outcome_keys) == len(ENTRY_OUTCOME_KEYS) == 34
    for token in (
        "ENTRY_SUCCESS",
        "ENTRY_REFUSED",
        "CLEANUP_COMPLETE",
        "CLEANUP_FAILURE",
        "OUTER_TRANSPORT_SOLE_OWNER",
        "NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT",
        "INERT_FIXTURE_ONLY",
        "$RetrievalTime = $null",
        "$RetrievalTimeDisposition = if($Mode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL'){'NOT_APPLICABLE'}",
        "$RetrievalClockAssurance = if($Mode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL'){'NOT_APPLICABLE'}",
        "retrieval_clock_assurance=$RetrievalClockAssurance",
        "retrieval_time_disposition=$RetrievalTimeDisposition",
        "retrieval_time_utc=$Retrieval",
        "environment_validation_disposition=$EnvironmentValidationDisposition",
        "environment_values_persisted=[bool] $EnvironmentValuesPersisted",
        "expected_name_count=[int64] $ExpectedEnvironmentNameCount",
        "actual_name_count=[int64] $ActualEnvironmentNameCount",
        "missing_names=[string[]] $MissingEnvironmentNames",
        "surplus_names=[string[]] $SurplusEnvironmentNames",
        "value_drift_names=[string[]] $ValueDriftEnvironmentNames",
    ):
        assert token in outcome or token in source

    assert source.index("$DerivedActionRoot =") < source.index(
        "$Environment = Assert-MrieExactEnvironment"
    )
    assert source.index("$DerivedOutcomePath =") < source.index(
        "$Environment = Assert-MrieExactEnvironment"
    )
    assert source.index("$DerivedOutcomePendingPath =") < source.index(
        "$Environment = Assert-MrieExactEnvironment"
    )
    outcome_publication = _unique_span(
        source,
        "$OutcomeAttempted = $true",
        "catch {\n    [Console]::Error.Write('ENTRY_OUTCOME_PUBLICATION_OR_READBACK_FAILED')",
    )
    _ordered(
        outcome_publication,
        "$Outcome = New-MrieEntryOutcomeRecord",
        "$OutcomeBytes =",
        "$OutcomePath =",
        "$OutcomePendingPath =",
        "Write-MrieCreateOnceRecord $OutcomePendingPath $OutcomePath $OutcomeBytes",
        "'ENTRY_OUTCOME'",
    )
    assert source.count("Write-MrieCreateOnceRecord $OutcomePendingPath $OutcomePath $OutcomeBytes") == 1
    assert "TERMINAL_PUBLICATION_OR_READBACK_FAILED" not in source
    outcome_start = source.index("$OutcomeAttempted = $true")
    normal_body_start = source.index("$script:NormalOutcomePublicationReady = $true")
    normal_body_end = source.index("catch {\n    $OuterFailure = $_", normal_body_start)
    assert "exit " not in source[normal_body_start:normal_body_end]
    assert re.findall(
        r"(?m)^\s*exit\s+([0-9]+)\s*$", source[outcome_start:]
    ) == ["70", "2", "0"]
    _ordered(
        source[outcome_start:],
        "$OutcomeAttempted = $true",
        "$Status = 'ENTRY_SUCCESS'",
        "$Refusal = 'NONE'",
        "if ($null -ne $Failure) { $Status='ENTRY_REFUSED'; $Refusal=Get-MrieStageACode $Failure }",
        "Write-MrieCreateOnceRecord $OutcomePendingPath $OutcomePath $OutcomeBytes",
        "[Console]::Error.Write('ENTRY_OUTCOME_PUBLICATION_OR_READBACK_FAILED')",
        "exit 70",
        "if ($null -ne $Failure)",
        "[Console]::Error.Write((Get-MrieStageACode $Failure))",
        "exit 2",
        "[Console]::Out.Write('STAGE_A_ENTRY_COMPLETE')",
        "exit 0",
    )

    validate = _function_block(transport, "validateEntryOutcome")
    for token in (
        'const success = record.entry_status === "ENTRY_SUCCESS"',
        "(success && exitCode !== 0)",
        'record.entry_status !== "ENTRY_REFUSED" || exitCode !== 2',
        '(success && record.refusal_code !== "NONE")',
        'record.refusal_code === "NONE" || !/^[A-Z0-9_]{1,96}$/.test(record.refusal_code)',
        'new Set(["CLEANUP_COMPLETE", "CLEANUP_FAILURE"]).has(record.cleanup_disposition)',
        'record.authority_disposition !== "NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT"',
        'record.authority_disposition !== "CONSUMED"',
        'record.authority_disposition !== "NOT_CONSUMED_PROVED_PRECONTACT"',
        'record.authority_disposition !== "CONSUMED_OR_UNRESOLVED"',
        "const metadataAbsent =",
        "const metadataPresent =",
        "const responseStatusOnly =",
        "const responseLengthOnly =",
        'record.cleanup_disposition !== "CLEANUP_COMPLETE"',
        'throw refuse("ENTRY_OUTCOME_SUCCESS_SEMANTICS_MISMATCH")',
    ):
        assert token in validate
    assert (
        'requireIdentityClaim(\n    record,\n    "intent",\n    binding.intentPath,\n    '
        "success || record.authority_consumed,\n  )"
    ) in validate
    assert (
        'requireIdentityClaim(record, "evidence", binding.evidencePath, success)'
        in validate
    )


def test_entry_forbidden_surfaces_and_single_framework_network_surface() -> None:
    source = _text(ENTRY)
    forbidden = (
        "Import-Module",
        "Add-Type",
        "Invoke-Expression",
        "Invoke-WebRequest",
        "Invoke-RestMethod",
        "System.Net.WebClient",
        "System.Net.WebRequest",
        "System.Net.Dns",
        "System.Net.Sockets",
        "TcpClient",
        "UdpClient",
        "SslStream",
        "Start-Process",
        "Start-Job",
        "Start-ThreadJob",
        "New-PSSession",
        "Runspace",
        "[System.Threading.Tasks.Task]::",
        "System.Management.ManagementObject",
        "System.Management.ManagementClass",
        "Get-WmiObject",
        "Get-CimInstance",
        "Microsoft.Win32.Registry",
        "System.ServiceProcess",
        "Schedule.Service",
        "Assembly]::LoadFrom",
        "Assembly]::LoadFile",
        "Assembly]::UnsafeLoadFrom",
        "Assembly]::ReflectionOnlyLoad",
        "Set-ExecutionPolicy",
    )
    for token in forbidden:
        assert token not in source
    assert source.count("[System.Reflection.Assembly]::Load(") == 1
    assert source.count("$SendAsyncMethod.Invoke(") == 1
    assert source.count("ReadAsStreamAsync()") == 1
    assert source.count("$GetMethodProperty = $MethodType.GetProperty('Get'") == 1


def test_transport_process_and_forbidden_surface_is_narrow() -> None:
    source = _text(TRANSPORT)
    imports = tuple(re.findall(r'(?m)^import\s+.+?\s+from\s+"([^"]+)";$', source))
    assert imports == (
        "node:buffer",
        "node:child_process",
        "node:crypto",
        "node:fs/promises",
        "node:os",
        "node:path",
        "node:perf_hooks",
        "node:timers",
        "node:url",
    )
    assert source.count('import { Buffer } from "node:buffer";') == 1
    assert source.count('import { spawn } from "node:child_process";') == 1
    assert source.count(
        'import { arch as hostArch, platform as hostPlatform } from "node:os";'
    ) == 1
    assert source.count('import { clearTimeout, setTimeout } from "node:timers";') == 1
    assert source.count('import { URL, fileURLToPath } from "node:url";') == 1
    assert source.count("spawn(") == 1
    assert source.count("export async function runRule99PublicOfficialDocumentTextTransport") == 1
    assert "process.platform" not in source
    assert "process.arch" not in source
    assert 'from "node:process"' not in source
    assert 'shell: false' in source
    assert 'stdio: ["ignore", "pipe", "pipe"]' in source
    assert "windowsHide: true" in source
    outer = _extract_js_integer_constant(source, "OUTER_DEADLINE_MS")
    cancellation = _extract_js_integer_constant(source, "HOST_CANCELLATION_MS")
    termination = _extract_js_integer_constant(source, "TERMINATION_OBSERVATION_MS")
    assert (outer, cancellation, termination) == (300_000, 240_000, 270_000)
    assert termination - cancellation == 30_000
    assert outer - termination == 30_000
    for token in (
        'import { exec } from "node:child_process"',
        'import { execFile } from "node:child_process"',
        'import { spawnSync } from "node:child_process"',
        'import { fork } from "node:child_process"',
        "\nexec(",
        "\nexecFile(",
        "\nspawnSync(",
        "\nfork(",
        "child_process.exec(",
        "child_process.execFile(",
        "child_process.spawnSync(",
        "child_process.fork(",
        "process.env",
        "fetch(",
        "WebSocket",
        "Worker(",
        'from "node:dns"',
        'from "node:http"',
        'from "node:https"',
        'from "node:net"',
        'from "node:tls"',
        'from "node:dgram"',
        'from "undici"',
        "eval(",
        "new Function(",
        "windowsVerbatimArguments",
        "shell: true",
    ):
        assert token not in source
    for forbidden_call in ("exec", "execFile", "spawnSync", "fork"):
        assert re.search(
            rf"(?m)^\s*(?:await\s+)?{re.escape(forbidden_call)}\s*\(",
            source,
        ) is None


def test_transport_host_launch_environment_and_argument_vector_are_exact() -> None:
    source = _text(TRANSPORT)
    runner = source[
        source.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    assert _extract_js_string_constant(source, "PROJECT_ROOT") == (
        r"C:\\Projects\\Market Rotation Intelligence Engine"
    )
    assert _extract_js_string_constant(source, "POWERSHELL_HOST") == (
        r"C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe"
    )

    _ordered(
        runner,
        "invocationGuard.consume()",
        "observedPlatform = hostPlatform()",
        "observedArchitecture = hostArch()",
        'preserveMarkedRefusal(error, "TRANSPORT_PLATFORM_ARCH_QUERY_FAILED")',
        'if (observedPlatform !== "win32" || observedArchitecture !== "x64")',
        'throw refuse("WINDOWS_X64_TRANSPORT_REQUIRED")',
        'assertDirectExisting(PROJECT_ROOT, "directory"',
        "createActionDirectories(paths, mode, actionId, attempt, prespawnDeadline)",
        "spawn(POWERSHELL_HOST, argumentsVector, {",
    )
    assert runner.count("hostPlatform()") == 1
    assert runner.count("hostArch()") == 1

    environment_preflight = _unique_span(
        runner,
        'deadline(prespawnDeadline, "CHILD_ENVIRONMENT_PREFLIGHT_BEFORE")',
        'deadline(prespawnDeadline, "CHILD_ENVIRONMENT_PREFLIGHT_AFTER")',
    )
    pair_names = tuple(
        re.findall(r'Object\.freeze\(\["([A-Za-z][A-Za-z0-9_]*)",', environment_preflight)
    )
    assert len(pair_names) == 17
    assert len(set(name.upper() for name in pair_names)) == 17
    assert tuple(name.upper() for name in pair_names) == EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER
    assert {name.upper() for name in pair_names} == EXPECTED_STAGE_A_ENVIRONMENT_NAMES
    assert LITERAL_EMPTY_STAGE_A_ENVIRONMENT_NAMES == ()
    for removed_name in REMOVED_STAGE_A_ENVIRONMENT_NAMES:
        assert f'Object.freeze(["{removed_name}",' not in environment_preflight
    for token in (
        'Object.freeze(["MRIE_RULE99_STAGEA_ACTION_ID", actionId])',
        'Object.freeze(["MRIE_RULE99_STAGEA_ATTEMPT", attempt])',
        'Object.freeze(["MRIE_RULE99_STAGEA_ENTRY_PATH", ENTRYPOINT])',
        'Object.freeze(["MRIE_RULE99_STAGEA_ENTRY_SHA256", entry.sha256])',
        'Object.freeze(["MRIE_RULE99_STAGEA_MODE", mode])',
        'Object.freeze(["MRIE_RULE99_STAGEA_PLAN_PATH", expectedPlanPath])',
        'Object.freeze(["MRIE_RULE99_STAGEA_PLAN_SHA256", planSha256])',
        'Object.freeze(["MRIE_RULE99_STAGEA_TRANSPORT_PATH", EXPECTED_TRANSPORT_SOURCE])',
        'Object.freeze(["MRIE_RULE99_STAGEA_TRANSPORT_SHA256", transport.sha256])',
        'Object.freeze(["Path", ""])',
        'Object.freeze(["PATHEXT", ".MRIE_SENTINEL"])',
        'Object.freeze(["PSExecutionPolicyPreference", "Bypass"])',
        'Object.freeze(["PSModulePath", ""])',
        'Object.freeze(["SystemDrive", "C:"])',
        'Object.freeze(["SystemRoot", "C:\\\\Windows"])',
        'Object.freeze(["TEMP", paths.tempRoot])',
        'Object.freeze(["TMP", paths.tempRoot])',
        "const childEnvironmentPairs = Object.freeze([",
        "childEnvironmentPairs.length !== EXPECTED_ENVIRONMENT_NAMES.length",
        "for (let index = 0; index < childEnvironmentPairs.length; index += 1)",
        "normalizedName !== EXPECTED_ENVIRONMENT_NAMES[index]",
        "observedEnvironmentNames.has(normalizedName)",
        "const childEnvironment = Object.create(null)",
        "for (const [name, value] of childEnvironmentPairs)",
        "Object.defineProperty(childEnvironment, name, {",
        "const environment = Object.freeze(childEnvironment)",
        "Object.getPrototypeOf(environment) !== null",
        "Object.keys(environment).length !== 17",
        "Object.hasOwn(environment, name)",
        'environment[name] !== ""',
    ):
        assert token in environment_preflight
    _ordered(
        environment_preflight,
        "const childEnvironmentPairs = Object.freeze([",
        "for (let index = 0; index < childEnvironmentPairs.length; index += 1)",
        "const childEnvironment = Object.create(null)",
        "for (const [name, value] of childEnvironmentPairs)",
        "const environment = Object.freeze(childEnvironment)",
        "Object.hasOwn(environment, name)",
    )
    for forbidden in (
        "process.env",
        "...",
        "Object.assign",
        "Object.fromEntries",
        "delete ",
        "??",
        '|| ""',
    ):
        assert forbidden not in environment_preflight
    assert environment_preflight.index("const environment = Object.freeze(childEnvironment)") < runner.index(
        "const argumentsVector = Object.freeze(["
    )

    argument_marker = runner.index("const argumentsVector = Object.freeze([")
    argument_opening = runner.index("[", argument_marker)
    arguments = _balanced_region(
        runner, argument_opening, "[", "]", powershell=False
    )
    _ordered(
        arguments,
        '"-NoLogo"',
        '"-NoProfile"',
        '"-NonInteractive"',
        '"-ExecutionPolicy"',
        '"Bypass"',
        '"-File"',
        "ENTRYPOINT",
        '"-Mode"',
        "mode",
        '"-ActionId"',
        "actionId",
        '"-Attempt"',
        "attempt",
        '"-PlanSha256"',
        "planSha256",
    )
    assert arguments.count("ENTRYPOINT") == 1
    assert arguments.count("mode") == 1
    assert arguments.count("actionId") == 1
    assert arguments.count("attempt") == 1
    assert arguments.count("planSha256") == 1
    _ordered(
        runner,
        'deadline(prespawnDeadline, "SPAWN_IMMEDIATELY_BEFORE")',
        "spawn(POWERSHELL_HOST, argumentsVector, {",
        "cwd: PROJECT_ROOT",
        "env: environment",
        "shell: false",
        'stdio: ["ignore", "pipe", "pipe"]',
        "windowsHide: true",
        'deadline(prespawnDeadline, "SPAWN_IMMEDIATELY_AFTER")',
    )


def test_transport_path_admission_and_fresh_action_directories_are_exact() -> None:
    source = _text(TRANSPORT)
    normalize = _function_block(source, "normalizeInRoot")
    for token in (
        'candidate.includes("\\0")',
        'candidate.startsWith("\\\\\\\\")',
        'candidate.startsWith("\\\\\\\\?\\\\")',
        'candidate.startsWith("\\\\\\\\.\\\\")',
        'candidate.includes("*")',
        'candidate.includes("?")',
        'candidate.indexOf(":", 3) >= 0',
        "!path.win32.isAbsolute(candidate)",
        "path.win32.normalize(candidate)",
        "normalized.toUpperCase() !== candidate.toUpperCase()",
        "path.win32.relative(PROJECT_ROOT, normalized)",
        'relative.startsWith(`..${path.win32.sep}`)',
        'part.endsWith(" ")',
        'part.endsWith(".")',
        "/^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])$/",
    ):
        assert token in normalize

    direct = _function_block(source, "assertDirectExisting")
    _ordered(
        direct,
        "normalizeInRoot(candidate, allowRoot)",
        "await realpath(PROJECT_ROOT)",
        "!equalPath(rootReal, PROJECT_ROOT)",
        "path.win32.relative(PROJECT_ROOT, normalized)",
        "await lstat(current)",
        "metadata.isSymbolicLink()",
        "await realpath(current)",
        "!equalPath(direct, current)",
        "await lstat(normalized)",
        "!leaf.isFile() || leaf.nlink !== 1",
        "!leaf.isDirectory()",
    )

    ensure = _function_block(source, "ensureDirectDirectory")
    assert "await mkdir(normalized, { recursive: false })" in ensure
    assert "recursive: true" not in ensure
    create = _function_block(source, "createActionDirectories")
    _ordered(
        create,
        'ensureDirectDirectory(ACTIONS_ROOT, true, deadlineAt, "ACTIONS_ROOT")',
        "path.win32.join(ACTIONS_ROOT, MODES.get(mode).slug)",
        'ensureDirectDirectory(modeRoot, true, deadlineAt, "MODE_ROOT")',
        "path.win32.join(modeRoot, actionId)",
        'ensureDirectDirectory(actionIdRoot, false, deadlineAt, "ACTION_ID_ROOT")',
        "path.win32.join(actionIdRoot, attempt)",
        'ensureDirectDirectory(actionRoot, false, deadlineAt, "ACTION_ROOT")',
        "work: paths.workRoot",
        "temp: paths.tempRoot",
        "capture: paths.captureRoot",
        "evidence: paths.evidenceRoot",
        "ensureDirectDirectory(directory, false",
    )


def test_transport_precreation_failures_are_marked_and_stage_bounded() -> None:
    source = _text(TRANSPORT)
    normalizer = _function_block(source, "preserveMarkedRefusal")
    for token in (
        "Object.getOwnPropertyDescriptor(error, REFUSAL_MARK)",
        'Object.getOwnPropertyDescriptor(error, "code")',
        'Object.prototype.hasOwnProperty.call(mark, "value")',
        'Object.prototype.hasOwnProperty.call(code, "value")',
        'typeof code.value === "string"',
        "return error",
        "return refuse(fallback)",
    ):
        assert token in normalizer

    own_code = _function_block(source, "ownDataStringCode")
    assert own_code == '''function ownDataStringCode(error) {
  try {
    if (error === null || (typeof error !== "object" && typeof error !== "function")) return null;
    const descriptor = Object.getOwnPropertyDescriptor(error, "code");
    if (
      descriptor === undefined ||
      !Object.prototype.hasOwnProperty.call(descriptor, "value") ||
      typeof descriptor.value !== "string"
    ) {
      return null;
    }
    return descriptor.value;
  } catch {
    return null;
  }
}'''

    direct = _function_block(source, "assertDirectExisting")
    _ordered(
        direct,
        'deadline(deadlineAt, `${label}_ROOT_REALPATH_BEFORE`)',
        "rootReal = await realpath(PROJECT_ROOT)",
        'preserveMarkedRefusal(error, `${label}_ROOT_REALPATH_FAILED`)',
        'deadline(deadlineAt, `${label}_ROOT_REALPATH_AFTER`)',
        'deadline(deadlineAt, `${label}_LSTAT_BEFORE`)',
        "metadata = await lstat(current)",
        'preserveMarkedRefusal(error, `${label}_LSTAT_FAILED`)',
        'deadline(deadlineAt, `${label}_LSTAT_AFTER`)',
        'deadline(deadlineAt, `${label}_REALPATH_BEFORE`)',
        "direct = await realpath(current)",
        'preserveMarkedRefusal(error, `${label}_REALPATH_FAILED`)',
        'deadline(deadlineAt, `${label}_REALPATH_AFTER`)',
        'deadline(deadlineAt, `${label}_LEAF_LSTAT_BEFORE`)',
        "leaf = await lstat(normalized)",
        'preserveMarkedRefusal(error, `${label}_LEAF_LSTAT_FAILED`)',
        'deadline(deadlineAt, `${label}_LEAF_LSTAT_AFTER`)',
    )
    assert direct.count("preserveMarkedRefusal(") == 4

    lstat_or_null = _function_block(source, "lstatOrNull")
    assert lstat_or_null == '''async function lstatOrNull(candidate, deadlineAt, label) {
  deadline(deadlineAt, `${label}_LSTAT_BEFORE`);
  let result = null;
  let operationFailure = null;
  try {
    result = await lstat(candidate);
  } catch (error) {
    operationFailure = error;
  }
  let deadlineFailure = null;
  try {
    deadline(
      deadlineAt,
      operationFailure === null ? `${label}_LSTAT_AFTER` : `${label}_LSTAT_ERROR_AFTER`,
    );
  } catch (error) {
    deadlineFailure = error;
  }
  if (operationFailure === null) {
    if (deadlineFailure !== null) throw deadlineFailure;
    return result;
  }
  if (ownDataStringCode(operationFailure) === "ENOENT") {
    if (deadlineFailure !== null) throw deadlineFailure;
    return null;
  }
  throw preserveMarkedRefusal(operationFailure, `${label}_LSTAT_FAILED`);
}'''

    ensure = _function_block(source, "ensureDirectDirectory")
    _ordered(
        ensure,
        'deadline(deadlineAt, `${label}_MKDIR_BEFORE`)',
        "await mkdir(normalized, { recursive: false })",
        'preserveMarkedRefusal(error, `${label}_MKDIR_FAILED`)',
        'deadline(deadlineAt, `${label}_MKDIR_AFTER`)',
    )

    close = _function_block(source, "closeHandle")
    _ordered(
        close,
        'deadline(deadlineAt, `${label}_CLOSE_BEFORE`)',
        "await handle.close()",
        'preserveMarkedRefusal(error, `${label}_CLOSE_FAILED`)',
        'deadline(deadlineAt, `${label}_CLOSE_AFTER`)',
    )

    read = _function_block(source, "readBoundedFile")
    _ordered(
        read,
        'let rawOperation = `${label}_OPEN`',
        'open(normalized, "r")',
        'rawOperation = `${label}_STAT`',
        "handle.stat({ bigint: true })",
        'rawOperation = `${label}_READ`',
        "handle.read(bytes, offset, bytes.length - offset, offset)",
        'rawOperation = `${label}_EXTRA_READ`',
        "handle.read(extra, 0, 1, offset)",
        'preserveMarkedRefusal(error, `${rawOperation}_FAILED`)',
    )

    parse = _function_block(source, "parseCanonicalRecord")
    assert 'preserveMarkedRefusal(error, `${label}_PARSE_FAILED`)' in parse
    assert 'preserveMarkedRefusal(error, `${label}_CANONICALIZE_FAILED`)' in parse
    hashing = _function_block(source, "upperSha256")
    assert 'preserveMarkedRefusal(error, `${label}_HASH_FAILED`)' in hashing

    runner = source[
        source.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    _ordered(
        runner,
        "paths = validatePlan(plan, { actionId, attempt, mode }, { entry, fixture, transport })",
        'preserveMarkedRefusal(error, "PLAN_VALIDATION_FAILED")',
        "await createActionDirectories(paths, mode, actionId, attempt, prespawnDeadline)",
    )


def test_rule157_capture_is_bounded_verified_released_before_later_await() -> None:
    source = _text(TRANSPORT)
    capture = _function_block(source, "createCaptureConsumer")
    overwrite = _function_block(source, "overwriteMutableBufferAndVerify")
    release_one = _function_block(source, "zeroRawCapture")
    release_both = _function_block(source, "zeroRawCaptures")
    for token in (
        'stream.once("end"',
        'stream.once("close"',
        "for await (const chunkValue of stream)",
        "Buffer.isBuffer(chunkValue)",
        "let chunk",
        "chunk = Buffer.from(chunkValue)",
        "overwriteOwned(chunkValue)",
        "performance.now() >= deadlineAt",
        "Number.isSafeInteger(observedBytes + chunk.length)",
        "bufferedBytes + chunk.length <= maximum",
        "CAPTURE_BOUND_EXCEEDED",
        "Buffer.concat(chunks, bufferedBytes)",
        "overwriteChunks()",
        "overwriteOwned(chunk)",
        "get bytes() { return retain ? captured : null; }",
        "releaseAndVerify",
        "captured = null",
        "chunks.length = 0",
        "return releaseAndVerify()",
    ):
        assert token in capture
    _ordered(
        capture,
        "for await (const chunkValue of stream)",
        "Buffer.isBuffer(chunkValue)",
        "let chunk",
        "chunk = Buffer.from(chunkValue)",
        "finally",
        "overwriteOwned(chunkValue)",
    )
    assert "observedBytes," not in capture
    _ordered(
        overwrite,
        "Buffer.isBuffer(bytes)",
        "bytes.fill(0)",
        "for (let index = 0; index < bytes.length; index += 1)",
        "bytes[index] !== 0",
        "return true",
    )
    _ordered(
        release_one,
        'typeof result?.releaseAndVerify === "function"',
        "result.releaseAndVerify() === true",
        "return confirmed && result.bytes === null",
        "Buffer.isBuffer(result?.bytes)",
        "overwriteMutableBufferAndVerify(result.bytes)",
        "result.bytes = null",
        "return confirmed && result.bytes === null",
        "return false",
    )
    assert release_one.count("return confirmed && result.bytes === null;") == 2
    assert release_one.count("return false;") == 2
    _ordered(
        release_both,
        "stdoutConfirmed = zeroRawCapture(stdoutResult)",
        "stderrConfirmed = zeroRawCapture(stderrResult)",
        "confirmed: stdoutConfirmed && stderrConfirmed",
    )

    raw_admission = _function_block(source, "rawCaptureTupleIsSafe")
    for token in (
        "stdoutResult?.bounded",
        "stderrResult?.bounded",
        "stdoutResult.error === null",
        "stderrResult.error === null",
        "stdoutResult.ended",
        "stdoutResult.closed",
        "stderrResult.ended",
        "stderrResult.closed",
        "Buffer.isBuffer(stdoutResult.bytes)",
        "Buffer.isBuffer(stderrResult.bytes)",
        "MAX_AGGREGATE_CAPTURE_BYTES",
    ):
        assert token in raw_admission

    runner = source[
        source.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    _ordered(
        runner,
        'createCaptureConsumer(child.stdout, MAX_CAPTURE_BYTES, cancel, outerDeadline, "STDOUT")',
        'createCaptureConsumer(child.stderr, MAX_CAPTURE_BYTES, cancel, outerDeadline, "STDERR")',
        "await settleBy(closed, terminationDeadline)",
        "await settleBy(Promise.all(capturePromises), outerDeadline)",
        "provisionalPreOutcomeDiagnostic = deriveProvisionalPreOutcomeDiagnostic({",
        "const rule173DiagnosticCandidate = Boolean(",
        "const diagnosticAttempt = attemptRule173DiagnosticSync({",
        "} finally {",
        "rawCaptureOverwrite = zeroRawCaptures(stdoutResult, stderrResult)",
        "stdoutResult = null",
        "stderrResult = null",
        "captureSettlement = null",
        "capturePromises = null",
        "captureConsumers = null",
        "let postChildFailure = null",
        "await proveAbsent(pendingPath, outerDeadline, label)",
    )
    release_marker = "    captureConsumers = null;"
    release_position = runner.index(
        release_marker,
        runner.index("rawCaptureOverwrite = zeroRawCaptures(stdoutResult, stderrResult)"),
    )
    post_release_runner = runner[release_position + len(release_marker):]
    assert "stdoutResult" not in post_release_runner
    assert "stderrResult" not in post_release_runner
    pre_await_release = _unique_span(
        runner,
        "let provisionalPreOutcomeDiagnostic = unavailableProvisionalPreOutcomeDiagnostic()",
        "let postChildFailure = null",
    )
    assert "await " not in pre_await_release
    for forbidden in (
        "publishCreateOnceBytes",
        "console.",
        "process.stdout",
        "process.stderr",
    ):
        assert forbidden not in pre_await_release


def test_rule157_crossbinding_facts_are_sanitized_before_raw_release() -> None:
    source = _text(TRANSPORT)
    exact_refusal = _function_block(source, "exactRefusalCapture")
    _ordered(
        exact_refusal,
        "Buffer.isBuffer(bytes)",
        "bytes.length < 1",
        "bytes.length > 96",
        "value >= 48 && value <= 57",
        "value >= 65 && value <= 90",
        "value !== 95",
        'bytes.toString("ascii")',
    )
    provisional = _function_block(source, "deriveProvisionalPreOutcomeDiagnostic")
    _ordered(
        provisional,
        "const rawSafe = rawCaptureTupleIsSafe(stdoutResult, stderrResult)",
        "const stdoutShape = !rawSafe",
        "const stderrShape = !rawSafe",
        "const hostCaptureLifecycleProved = hostAndCaptureLifecycleIsProved({",
        "classifierDisposition = classifyFixedPreOutcomeStderr(stderrResult.bytes, outerDeadline)",
        "return Object.freeze({",
        "rawRefusalCode: rawSafe ? exactRefusalCapture(stderrResult.bytes) : null",
        "rawSafe,",
        "stderrShape,",
        "stdoutShape,",
        "successCaptureExact",
    )
    for exact_fact in (
        "const rawSafe = rawCaptureTupleIsSafe(stdoutResult, stderrResult)",
        "const stdoutShape = !rawSafe",
        "const stderrShape = !rawSafe",
        "rawRefusalCode: rawSafe ? exactRefusalCapture(stderrResult.bytes) : null",
        "successCaptureExact: Boolean(",
    ):
        assert provisional.count(exact_fact) == 1
    assert "sha256" not in provisional.lower()
    assert "createHash" not in provisional


def test_rule157_signature_catalog_is_exact_and_bytewise_only() -> None:
    source = _text(TRANSPORT)
    catalog = _unique_span(
        source,
        "const PREOUTCOME_OUTCOME_PUBLICATION_PATTERNS",
        "const MODES = new Map([",
    )
    publication = re.search(
        r"const PREOUTCOME_OUTCOME_PUBLICATION_PATTERNS = fixedDiagnosticPatterns\(\[(.*?)\]\);",
        catalog,
        re.DOTALL,
    )
    assert publication is not None
    assert re.findall(r'"([A-Z0-9_]+)"', publication.group(1)) == [
        "ENTRY_OUTCOME_PUBLICATION_OR_READBACK_FAILED"
    ]
    family_matches = re.findall(
        r'fixedDiagnosticFamily\("([A-Z0-9_]+)", \[(.*?)\]\)',
        catalog,
        re.DOTALL,
    )
    actual_families = {
        disposition: tuple(re.findall(r'"([A-Za-z0-9_]+)"', body))
        for disposition, body in family_matches
    }
    assert actual_families == PREOUTCOME_SIGNATURE_FAMILIES
    assert sum(len(values) for values in actual_families.values()) == 24

    pattern_builder = _function_block(source, "fixedDiagnosticPatterns")
    assert pattern_builder.count('Buffer.from(literal, "ascii")') == 1
    assert pattern_builder.count('Buffer.from(literal, "utf16le")') == 1
    classifier = _function_block(source, "classifyFixedPreOutcomeStderr")
    fixed_contains = _function_block(source, "fixedPatternAppears")
    fixed_equals = _function_block(source, "fixedWholeBufferEquals")
    assert "bytes.indexOf(pattern.ascii) >= 0" in fixed_contains
    assert "bytes.indexOf(pattern.utf16le) >= 0" in fixed_contains
    assert "bytes.equals(pattern.ascii)" in fixed_equals
    assert "bytes.equals(pattern.utf16le)" in fixed_equals
    _ordered(
        classifier,
        "fixedWholeBufferEquals(bytes, pattern)",
        'observedDisposition = "ENTRY_OUTCOME_PUBLICATION_SIGNATURE"',
        "fixedPatternAppears(bytes, pattern)",
        "observedDisposition === null",
        "observedDisposition !== family.disposition",
        "multipleFamilies = true",
        '"MULTIPLE_SIGNATURE_FAMILIES_WITHHELD"',
        '"NONEMPTY_UNCLASSIFIED_WITHHELD"',
    )
    classifier_surface = classifier + fixed_contains + fixed_equals
    for forbidden in (
        ".toString(",
        "TextDecoder",
        "String.from",
        "RegExp",
        ".match(",
        ".replace(",
        ".normalize(",
        ".toLowerCase(",
        ".toUpperCase(",
        "createHash",
        "upperSha256",
        ".digest(",
        "JSON.",
        ".slice(",
        ".subarray(",
    ):
        assert forbidden not in classifier_surface


def test_rule157_shape_bounds_reserved_seam_and_lifecycle_gate_are_exact() -> None:
    source = _text(TRANSPORT)
    assert "const MAX_CAPTURE_BYTES = 262_144;" in source
    assert "const MAX_AGGREGATE_CAPTURE_BYTES = 524_288;" in source
    assert "const MAX_PREOUTCOME_DIAGNOSTIC_STDERR_BYTES = 32_768;" in source
    assert "const PREOUTCOME_CLASSIFIER_BUDGET_MS = 2_000;" in source

    validate_plan = _function_block(source, "validatePlan")
    for exact_binding in (
        'record.canonical_origin !== "https://rule99-stage-a.invalid"',
        'record.canonical_uri !==\n        "https://rule99-stage-a.invalid/inert-official-document-text"',
        'record.expected_media_type !== "text/plain"',
        'record.provider_label !== "INERT_FIXTURE"',
        'record.product_label !== "INERT_FIXTURE"',
        "record.fixture_path !== FIXTURE_PATH",
        "record.fixture_sha256 !== identities.fixture.sha256",
        "record.fixture_byte_count !== identities.fixture.size",
    ):
        assert validate_plan.count(exact_binding) == 1
    assert "record.canonical_uri_allowlist.length !== 1" in validate_plan
    assert "record.canonical_uri_allowlist[0] !== record.canonical_uri" in validate_plan

    provisional = _function_block(source, "deriveProvisionalPreOutcomeDiagnostic")
    for shape in (
        '"UNAVAILABLE"',
        '"EMPTY"',
        '"NONEMPTY"',
        '"ELIGIBLE_1_TO_32768"',
        '"OVER_LIMIT"',
    ):
        assert shape in provisional
    _ordered(
        provisional,
        'mode === "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL"',
        "hostCaptureLifecycleProved",
        'stdoutShape === "EMPTY"',
        'stderrShape === "ELIGIBLE_1_TO_32768"',
        "classifyFixedPreOutcomeStderr(stderrResult.bytes, outerDeadline)",
    )

    lifecycle = _function_block(source, "hostAndCaptureLifecycleIsProved")
    for predicate in (
        "lifecycleFailure === null",
        "rawSafe",
        "spawnObserved",
        "spawnError === null",
        "Number.isSafeInteger(exitOutcome?.code)",
        "exitOutcome.code !== 0",
        "exitOutcome.signal === null",
        "Number.isSafeInteger(closeOutcome?.code)",
        "closeOutcome.code === exitOutcome.code",
        "closeOutcome.signal === null",
        "closeObservedAt !== null",
        "closeObservedAt < terminationDeadline",
        "!cancellationRequested",
        "!cancellationAccepted",
    ):
        assert lifecycle.count(predicate) == 1


def test_rule157_classifier_deadlines_and_final_selector_are_exact() -> None:
    source = _text(TRANSPORT)
    classifier = _function_block(source, "classifyFixedPreOutcomeStderr")
    _ordered(
        classifier,
        'deadline(outerDeadline, "PREOUTCOME_CLASSIFIER_IMMEDIATELY_BEFORE")',
        "classifierStarted = performance.now()",
        "PREOUTCOME_CLASSIFIER_BUDGET_MS",
        'deadline(outerDeadline, "PREOUTCOME_CLASSIFIER_IMMEDIATELY_AFTER")',
        'return classifierFailed ? "CLASSIFIER_FAILURE_WITHHELD" : disposition',
    )
    assert "await " not in classifier
    assert "setTimeout" not in classifier
    assert "outerDeadline =" not in classifier
    assert "throw " not in classifier

    exact_absence = _function_block(source, "identityIsExactlyAbsent")
    _ordered(
        exact_absence,
        "Buffer.isBuffer(identity?.bytes)",
        "identity.bytes.length === 0",
        'identity?.path === ""',
        'identity.sha256 === "NOT_APPLICABLE"',
        "identity.size === 0",
    )
    for predicate in (
        "Buffer.isBuffer(identity?.bytes)",
        "identity.bytes.length === 0",
        'identity?.path === ""',
        'identity.sha256 === "NOT_APPLICABLE"',
        "identity.size === 0",
    ):
        assert exact_absence.count(predicate) == 1

    selector = _function_block(source, "selectPreOutcomeDiagnosticDisposition")
    _ordered(
        selector,
        'mode !== "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL"',
        'return "NOT_APPLICABLE_NONINERT_MODE"',
        "!overwriteConfirmed",
        'return "RAW_BUFFER_OVERWRITE_UNCONFIRMED_WITHHELD"',
        "if (diagnosticCandidate)",
        'diagnosticStorageState === "FINAL_EXACT_DIAGNOSTIC"',
        '? "NONEMPTY_UNCLASSIFIED_WITHHELD"',
        ': "DIAGNOSTIC_STDERR_PUBLICATION_OR_READBACK_FAILED"',
        "!finalOutcomeAbsenceProved",
        'return "NOT_RUN_ENTRY_OUTCOME_NOT_EXACTLY_ABSENT"',
        "!finalArtifactAbsenceProved",
        'return "NOT_RUN_FINAL_ARTIFACT_ABSENCE_UNPROVED"',
        "!provisional.hostCaptureLifecycleProved",
        'return "NOT_RUN_HOST_OR_CAPTURE_LIFECYCLE_UNPROVED"',
        'provisional.stdoutShape === "NONEMPTY"',
        'return "RAW_STDOUT_NONEMPTY_WITHHELD"',
        'provisional.stderrShape === "EMPTY"',
        'return "RAW_STDERR_EMPTY"',
        'provisional.stderrShape === "OVER_LIMIT"',
        'return "RAW_STDERR_OVER_LIMIT_WITHHELD"',
        'provisional.classifierDisposition ?? "CLASSIFIER_FAILURE_WITHHELD"',
    )
    for disposition in PREOUTCOME_DIAGNOSTIC_DISPOSITIONS:
        assert disposition in source

    runner = source[
        source.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    _ordered(
        runner,
        "let finalRelatedPendingAbsenceProved = true",
        "finalIntentAbsenceProved = identityIsExactlyAbsent(finalIntentIdentity)",
        "finalEvidenceAbsenceProved = identityIsExactlyAbsent(finalEvidenceIdentity)",
        "finalOutcomeAbsenceProved = Boolean(",
        "outcomeInitialReadProved &&",
        "outcomeInitiallyExactlyAbsent &&",
        "identityIsExactlyAbsent(outcomeIdentity)",
        "const finalArtifactAbsenceProved = Boolean(",
        "finalRelatedPendingAbsenceProved &&",
        "finalIntentAbsenceProved &&",
        "finalEvidenceAbsenceProved",
        "const preoutcomeDiagnosticDisposition = selectPreOutcomeDiagnosticDisposition({",
        "stdout = await publishCreateOnceBytes(",
        "stderr = await publishCreateOnceBytes(",
        "const terminal = buildTerminalRecord(binding, {",
    )
    assert runner.count("selectPreOutcomeDiagnosticDisposition({") == 1


def test_rule157_overwrite_failure_is_fail_closed_and_preserves_primary() -> None:
    source = _text(TRANSPORT)
    runner = source[
        source.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    for disposition in RAW_OVERWRITE_DISPOSITIONS:
        assert disposition in runner
    _ordered(
        runner,
        "allRawCaptureOverwriteConfirmed =",
        'mode === "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL" && !allRawCaptureOverwriteConfirmed',
        'refuse("RAW_BUFFER_OVERWRITE_UNCONFIRMED")',
        "const failure = lifecycleFailure ?? diagnosticFailure ?? rawOverwriteFailure ??",
    )
    assert runner.count("rawOverwriteFailure === null") >= 3
    assert (
        'cleanupDisposition: rawOverwriteFailure === null\n      ? terminalOutcome.cleanup_disposition\n      : "CLEANUP_FAILURE"'
        in runner
    )
    primary_regions = re.findall(
        r"const failure = lifecycleFailure \?\? diagnosticFailure \?\? rawOverwriteFailure \?\?"
        r"(.*?)refuse\(",
        runner,
        re.DOTALL,
    )
    assert len(primary_regions) == 2
    assert all("CLASSIFIER_FAILURE_WITHHELD" not in region for region in primary_regions)
    terminal_builder = _function_block(source, "buildTerminalRecord")
    assert "cleanup_disposition: result.cleanupDisposition" in terminal_builder
    assert "raw_child_capture_overwrite_disposition: result.rawChildCaptureOverwriteDisposition" in terminal_builder


def test_rule157_raw_privacy_and_publication_surface_are_exact() -> None:
    source = _text(TRANSPORT)
    terminal_builder = _function_block(source, "buildTerminalRecord")
    assert "diagnostic.identityPersisted" in terminal_builder
    assert "diagnostic.persisted" in terminal_builder
    assert (
        "NONAUTHORITATIVE_MEMORY_ONLY_SIGNATURE_CLASSIFICATION / "
        in source
    )
    assert "NOT_RAW_CAPTURE_EVIDENCE / NOT_CAUSAL_PROOF / NOT_INDEPENDENT_ATTESTATION" in source
    validate_plan = _function_block(source, "validatePlan")
    for exact_plan_member in (
        "diagnostic_stderr_byte_limit",
        "diagnostic_stderr_path",
        "diagnostic_stderr_pending_path",
    ):
        assert exact_plan_member in validate_plan

    runner = source[
        source.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    assert runner.count("await publishCreateOnceBytes(") == 3
    assert runner.count("attemptRule173DiagnosticSync({") == 1
    assert "rawStderr: stderrResult.bytes" in runner
    assert "rawStderr: stdoutResult.bytes" not in runner
    _ordered(
        runner,
        "plan.stdout_capture_pending_path",
        "normalizedStdout",
        "plan.stderr_capture_pending_path",
        "normalizedStderr",
        "plan.terminal_pending_path",
        "terminalBytes",
    )
    final_return_start = runner.rindex("return Object.freeze({")
    final_return_end = runner.index("\n  });", final_return_start) + len("\n  });")
    final_return = runner[final_return_start:final_return_end]
    caller_keys = tuple(
        re.findall(r"^    ([A-Za-z][A-Za-z0-9]*)(?=:|,$)", final_return, re.MULTILINE)
    )
    assert caller_keys == (
        "actionId",
        "attempt",
        "assurance",
        "entryExitCode",
        "mode",
        "stderrByteCount",
        "stderrSha256",
        "stdoutByteCount",
        "stdoutSha256",
        "terminalByteCount",
        "terminalPath",
        "terminalSha256",
        "terminalStatus",
    )
    for forbidden_caller_field in (
        "preoutcomeDiagnostic",
        "rawChildCapture",
        "diagnosticDisposition",
        "rawCapture",
    ):
        assert forbidden_caller_field not in final_return


def test_transport_guard_publication_identity_and_close_deadline_are_exact() -> None:
    source = _text(TRANSPORT)
    prologue = source[: source.index("const INVOCATION_KEY = Symbol.for(")]
    for disclosure in (
        "Beyond normal module loading, its top-level logic",
        "installs only the disclosed process-local nonconfigurable once guard",
        "issues no child-process creation, filesystem I/O, or network contact",
    ):
        assert disclosure in prologue
    guard = _unique_span(source, "const INVOCATION_KEY = Symbol.for(", "function refuse(code)")
    _ordered(
        guard,
        "Object.getOwnPropertyDescriptor(globalThis, INVOCATION_KEY)",
        "if (existingInvocationDescriptor === undefined)",
        "let consumed = false",
        "if (consumed) return false",
        "consumed = true",
        "Object.defineProperty(globalThis, INVOCATION_KEY",
        "configurable: false",
        "enumerable: false",
        "writable: false",
        "} else {",
        "consume()",
        "return false",
    )
    assert "globalThis[INVOCATION_KEY]" not in guard
    assert guard.count("Object.defineProperty(globalThis, INVOCATION_KEY") == 1
    runner = source[source.index("export async function runRule99PublicOfficialDocumentTextTransport") :]
    assert runner.count("invocationGuard.consume()") == 1
    assert "TRANSPORT_INVOCATION_ALREADY_CONSUMED" in runner
    assert 'new URL(import.meta.url).search !== ""' in runner
    assert 'new URL(import.meta.url).hash !== ""' in runner

    read = _function_block(source, "readBoundedFile")
    for token in (
        "handle.stat({ bigint: true })",
        "metadata.nlink !== 1n",
        "metadata.size > BigInt(maximum)",
        "dev: metadata.dev",
        "ino: metadata.ino",
    ):
        assert token in read

    publish = _function_block(source, "publishCreateOnceBytes")
    _ordered(
        publish,
        "const pendingIdentity = await readBoundedFile(",
        "await link(pending, final)",
        "const linkedPending = await lstat(pending, { bigint: true })",
        "const linkedFinal = await lstat(final, { bigint: true })",
        "linkedPending.nlink !== 2n",
        "linkedFinal.nlink !== 2n",
        "linkedPending.dev !== pendingIdentity.dev",
        "linkedPending.ino !== pendingIdentity.ino",
        "linkedFinal.dev !== pendingIdentity.dev",
        "linkedFinal.ino !== pendingIdentity.ino",
        "await unlink(pending)",
        "await proveAbsent(pending",
        "const finalIdentity = await readBoundedFile(",
        "finalIdentity.dev !== pendingIdentity.dev",
        "finalIdentity.ino !== pendingIdentity.ino",
    )
    close_handle = _function_block(source, "closeHandle")
    _assert_tight_order(
        close_handle,
        (
            "`${label}_CLOSE_BEFORE`",
            "await handle.close()",
            "`${label}_CLOSE_AFTER`",
            "return failure",
        ),
        260,
    )
    _assert_tight_order(
        publish,
        (
            "`${label}_CREATE_BEFORE`",
            'open(pending, "wx+")',
            "`${label}_CREATE_AFTER`",
        ),
        150,
    )
    _assert_tight_order(
        publish,
        (
            "`${label}_WRITE_BEFORE`",
            "handle.write(bytes, offset, bytes.length - offset, offset)",
            "`${label}_WRITE_AFTER`",
            "offset += written.bytesWritten",
        ),
        220,
    )
    _assert_tight_order(
        publish,
        (
            "`${label}_SYNC_BEFORE`",
            "await handle.sync()",
            "`${label}_SYNC_AFTER`",
            "primary = error",
            "primary = await closeHandle(handle, deadlineAt, `${label}_PENDING_HANDLE`, primary)",
            "if (primary !== null) throw primary",
        ),
        230,
    )

    _ordered(
        runner,
        "child.once(\"close\"",
        "closeObservedAt = performance.now()",
        "cancellationAccepted = child.kill() || cancellationAccepted",
        "closeObservedAt >= outerDeadline",
        "closeObservedAt >= cancellationDeadline",
        'lifecycleFailure = refuse("HOST_CANCELLATION_DEADLINE_EXCEEDED")',
    )
    assert source.count("cancellationAccepted = false") == 1


def test_transport_observed_close_converges_on_one_terminal_and_preserves_first_failure() -> None:
    source = _text(TRANSPORT)
    runner = source[
        source.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    assert runner.count("HOST_TERMINATION_UNOBSERVED_ACTION_REMAINS_OPEN") == 1
    assert runner.count("TERMINAL_PUBLICATION_OR_READBACK_FAILED") == 1
    assert runner.count("buildTerminalRecord(binding, {") == 1
    assert runner.count("plan.terminal_pending_path,") == 1
    lifecycle_region = _unique_span(
        runner,
        "if (child !== null) {",
        "let postChildFailure = null",
    )
    assert re.findall(r'throw refuse\("([A-Z0-9_]+)"\)', lifecycle_region) == [
        "HOST_TERMINATION_UNOBSERVED_ACTION_REMAINS_OPEN"
    ]
    for first_failure_guard in (
        'lifecycleFailure ??= refuse(\n        normalizedFailureCode(error, "CAPTURE_SETTLEMENT_FAILED")',
        'lifecycleFailure ??= refuse("CAPTURE_SETTLEMENT_UNOBSERVED")',
        "if (lifecycleFailure === null && spawnError !== null)",
        "lifecycleFailure === null &&\n      ((!spawnObserved && spawnError === null)",
        "if (lifecycleFailure === null && !rawCaptureTupleIsSafe(stdoutResult, stderrResult))",
        "if (lifecycleFailure === null && cancellationRequested)",
    ):
        assert first_failure_guard in lifecycle_region
    _ordered(
        runner,
        "if (child !== null)",
        "let observedClose = await settleBy(closed, terminationDeadline)",
        "observedClose = await settleBy(closed, outerDeadline)",
        "eraseCaptureConsumersThroughSettlement()",
        'throw refuse("HOST_TERMINATION_UNOBSERVED_ACTION_REMAINS_OPEN")',
        "let postChildFailure = null",
        "const preservePostChildFailure = (error, fallback) =>",
        "if (postChildFailure === null)",
        "postChildFailure = refuse(normalizedFailureCode(error, fallback))",
        "const failure = lifecycleFailure ?? rawOverwriteFailure ?? postChildFailure ?? outcomeFailure ??",
        "const terminal = buildTerminalRecord(binding, {",
        "terminalIdentity = await publishCreateOnceBytes(",
        "plan.terminal_pending_path,",
        'throw refuse("TERMINAL_PUBLICATION_OR_READBACK_FAILED")',
    )
    assert runner.index("let postChildFailure = null") > runner.index(
        'throw refuse("HOST_TERMINATION_UNOBSERVED_ACTION_REMAINS_OPEN")'
    )
    dispositions = set(
        re.findall(
            r'outcomeValidationDisposition\s*=\s*"([A-Z0-9_]+)"',
            runner,
        )
    )
    assert dispositions == {
        "OUTCOME_RECORD_MISSING_OR_INVALID",
        "OUTCOME_OR_ARTIFACT_VALIDATION_FAILED",
        "OUTCOME_RECORD_VALIDATED",
        "OUTCOME_OR_ARTIFACT_FINAL_RECHECK_FAILED",
    }
    primary_token = (
        "const failure = lifecycleFailure ?? rawOverwriteFailure ?? postChildFailure ?? "
        "outcomeFailure ??"
    )
    first_primary_start = runner.index(primary_token)
    first_primary_end = runner.index("let normalizedPrimaryEstablished", first_primary_start)
    first_primary = runner[first_primary_start:first_primary_end]
    _ordered(
        first_primary,
        primary_token,
        "implementationFailure ??",
        "normalizedFailureCode(",
        "normalizedStderr = Buffer.from(refusalCode, \"ascii\")",
    )
    assert "HOST_CAPTURE_UNSAFE_OR_UNCLASSIFIED" not in first_primary
    terminal_publication = runner.index("terminalIdentity = await publishCreateOnceBytes(")
    final_return = runner.index("return Object.freeze({", terminal_publication)
    assert final_return > terminal_publication
    assert runner.count("return Object.freeze({") == 1


def test_transport_parse_hash_and_terminal_deadline_brackets_are_exception_safe() -> None:
    source = _text(TRANSPORT)
    parse = _function_block(source, "parseCanonicalRecord")
    _ordered(
        parse,
        "`${label}_PARSE_IMMEDIATELY_BEFORE`",
        "record = JSON.parse(identity.bytes.toString(\"utf8\"))",
        'primaryFailure = preserveMarkedRefusal(error, `${label}_PARSE_FAILED`)',
        "`${label}_PARSE_IMMEDIATELY_AFTER`",
        "if (primaryFailure === null) primaryFailure = error",
        "if (primaryFailure !== null) throw primaryFailure",
        "`${label}_CANONICALIZE_IMMEDIATELY_BEFORE`",
        "canonicalJson(record)",
        "if (!identity.bytes.equals(expected))",
        'primaryFailure = preserveMarkedRefusal(error, `${label}_CANONICALIZE_FAILED`)',
        "`${label}_CANONICALIZE_IMMEDIATELY_AFTER`",
        "if (primaryFailure === null) primaryFailure = error",
        "if (primaryFailure !== null) throw primaryFailure",
        "return record",
    )
    assert parse.count("_PARSE_IMMEDIATELY_BEFORE") == 1
    assert parse.count("_PARSE_IMMEDIATELY_AFTER") == 1
    assert parse.count("_CANONICALIZE_IMMEDIATELY_BEFORE") == 1
    assert parse.count("_CANONICALIZE_IMMEDIATELY_AFTER") == 1
    _assert_tight_order(
        parse,
        (
            "`${label}_PARSE_IMMEDIATELY_BEFORE`",
            "primaryFailure = error",
            "if (primaryFailure === null)",
        ),
        180,
    )
    parse_operation = parse.index('record = JSON.parse(identity.bytes.toString("utf8"))')
    parse_after = parse.index("`${label}_PARSE_IMMEDIATELY_AFTER`")
    assert 0 < parse_after - parse_operation < 450
    canonical_operation = parse.index("canonicalJson(record)")
    canonical_after = parse.index("`${label}_CANONICALIZE_IMMEDIATELY_AFTER`")
    assert 0 < canonical_after - canonical_operation < 450

    hashing = _function_block(source, "upperSha256")
    _ordered(
        hashing,
        "`${label}_HASH_BEFORE`",
        'createHash("sha256").update(bytes).digest("hex").toUpperCase()',
        'primaryFailure = preserveMarkedRefusal(error, `${label}_HASH_FAILED`)',
        "`${label}_HASH_AFTER`",
        "if (primaryFailure === null) primaryFailure = error",
        "if (primaryFailure !== null) throw primaryFailure",
        "return result",
    )

    runner = source[source.index("export async function runRule99PublicOfficialDocumentTextTransport") :]
    _assert_tight_order(
        runner,
        (
            "const planIdentity = await readBoundedFile(",
            '"PLAN",',
            "if (planIdentity.sha256 !== planSha256)",
            'parseCanonicalRecord(planIdentity, "PLAN", prespawnDeadline)',
            "validatePlan(plan, { actionId, attempt, mode }, { entry, fixture, transport })",
        ),
        300,
    )
    canonical_terminal = _unique_span(
        runner,
        "let terminalIdentity;",
        "terminalIdentity = await publishCreateOnceBytes(",
    )
    _ordered(
        canonical_terminal,
        "let terminalCanonicalFailure = null",
        'deadline(outerDeadline, "TERMINAL_CANONICALIZE_IMMEDIATELY_BEFORE")',
        "terminalBytes = canonicalRecordBytes(terminal)",
        "terminalCanonicalFailure = error",
        'deadline(outerDeadline, "TERMINAL_CANONICALIZE_IMMEDIATELY_AFTER")',
        "if (terminalCanonicalFailure !== null) throw terminalCanonicalFailure",
    )


def test_transport_terminal_actual_byte_crossbinding_and_polarity_is_exact() -> None:
    source = _text(TRANSPORT)
    terminal_builder = _function_block(source, "buildTerminalRecord")
    terminal_key_list = tuple(
        re.findall(r"(?m)^    ([a-z0-9_]+):", terminal_builder)
    )
    terminal_keys = set(terminal_key_list)
    assert len(terminal_key_list) == len(terminal_keys) == 87
    assert terminal_keys == TERMINAL_V2_KEYS
    for diagnostic_key in TERMINAL_KEYS - TERMINAL_V2_KEYS:
        assert f"{diagnostic_key}:" in terminal_builder
    assert len(TERMINAL_KEYS) == 91
    canonical_json = _function_block(source, "canonicalJson")
    assert "Object.keys(value)" in canonical_json
    assert ".sort()" in canonical_json
    assert "function validateCallerTerminalRecord" in source
    assert "function validateCallerDiagnosticInventorySync" in source
    assert "validatePublishedEvidence" not in source
    for crossbinding in (
        "authority_consumed: outcome.authority_consumed",
        "authority_disposition: outcome.authority_disposition",
        "cleanup_disposition: result.cleanupDisposition",
        "contact_phase: outcome.contact_phase",
        "content_encoding: outcome.content_encoding",
        "content_length: outcome.content_length",
        "content_type: outcome.content_type",
        "entry_exit_code: result.entryExitCode",
        "entry_sha256: binding.entrySha256",
        "entry_status: result.entryStatus",
        "evidence_byte_count: result.evidence.size",
        "evidence_path: result.evidence.path",
        "evidence_sha256: result.evidence.sha256",
        "intent_byte_count: result.intent.size",
        "intent_path: result.intent.path",
        "intent_sha256: result.intent.sha256",
        "observed_status_code: outcome.observed_status_code",
        "outcome_byte_count: result.outcomeIdentity.size",
        "outcome_path: result.outcomeIdentity.path",
        "outcome_sha256: result.outcomeIdentity.sha256",
        "outcome_validation_disposition: result.outcomeValidationDisposition",
        "plan_sha256: binding.planSha256",
        "preoutcome_diagnostic_assurance: binding.diagnosticEnabled",
        "preoutcome_diagnostic_disposition: result.preoutcomeDiagnosticDisposition",
        "product_label: binding.productLabel",
        "provider_label: binding.providerLabel",
        "raw_child_capture_identity_persisted: binding.diagnosticEnabled",
        "raw_child_capture_overwrite_disposition: result.rawChildCaptureOverwriteDisposition",
        "raw_child_capture_persisted: binding.diagnosticEnabled",
        'refusal_code: success ? "NONE" : result.refusalCode',
        "retrieval_clock_assurance: outcome.retrieval_clock_assurance",
        "retrieval_time_disposition: outcome.retrieval_time_disposition",
        "retrieval_time_utc: outcome.retrieval_time_utc",
        "returned_text_schema: binding.returnedTextSchema",
        "source_identifier_sha256: result.sourceIdentifierSha256",
        "stderr_byte_count: result.stderr.size",
        "stderr_path: result.stderr.path",
        "stderr_sha256: result.stderr.sha256",
        "stdout_byte_count: result.stdout.size",
        "stdout_path: result.stdout.path",
        "stdout_sha256: result.stdout.sha256",
        "transport_sha256: binding.transportSha256",
    ):
        assert terminal_builder.count(crossbinding) == 1

    outcome_reader = _function_block(source, "readOutcomeArtifacts")
    for token in (
        "intentRecord.schema !== INTENT_SCHEMA",
        "intentRecord.action_id !== binding.actionId",
        "intentRecord.attempt !== binding.attempt",
        "intentRecord.mode !== binding.mode",
        "intentRecord.connector_operation !== CONNECTOR_OPERATION",
        "intentRecord.provider_label !== binding.providerLabel",
        "intentRecord.product_label !== binding.productLabel",
        "intentRecord.source_identifier_sha256 !== binding.sourceIdentifierSha256",
        "intentRecord.authority_disposition !== expectedAuthority",
        "intentRecord.contact_phase !== expectedPhase",
        "intent.size !== outcome.intentClaim.size",
        "intent.sha256 !== outcome.intentClaim.sha256",
        "evidence.size !== outcome.evidenceClaim.size",
        "evidence.sha256 !== outcome.evidenceClaim.sha256",
        "evidence.size !== outcome.record.content_length",
    ):
        assert token in outcome_reader
    _ordered(
        outcome_reader,
        'proveAbsent(binding.intentPendingPath, deadlineAt, "INTENT_PENDING_FINAL")',
        'proveAbsent(binding.evidencePendingPath, deadlineAt, "EVIDENCE_PENDING_FINAL")',
        'proveAbsent(binding.intentPath, deadlineAt, "INTENT_FINAL_ABSENT")',
        'readBoundedFile(binding.intentPath, MAX_OUTCOME_BYTES, deadlineAt, "INTENT_FINAL")',
        'parseCanonicalRecord(intent, "INTENT", deadlineAt)',
        'proveAbsent(binding.evidencePath, deadlineAt, "EVIDENCE_FINAL_ABSENT")',
        "binding.evidencePath,",
        "binding.bodyByteLimit,",
        '"EVIDENCE_FINAL",',
    )

    runner = source[
        source.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    compact_runner = re.sub(r"\s+", " ", runner)
    _ordered(
        compact_runner,
        "readOptionalKnownFile( plan.outcome_path,",
        'parseCanonicalRecord(outcomeIdentity, "ENTRY_OUTCOME", outerDeadline)',
        "validateEntryOutcome(outcomeRecord, binding, exitCode)",
        "readOutcomeArtifacts(validatedOutcome, binding, outerDeadline)",
        "readBoundedFile( expectedPlanPath,",
        "readBoundedFile( ENTRYPOINT,",
        "readBoundedFile( EXPECTED_TRANSPORT_SOURCE,",
        "reverifyKnownIdentity( plan.intent_path,",
        "reverifyKnownIdentity( plan.evidence_path,",
        "reverifyKnownIdentity( plan.outcome_path,",
        "selectPreOutcomeDiagnosticDisposition({",
        "publishCreateOnceBytes( plan.stdout_capture_pending_path,",
        "publishCreateOnceBytes( plan.stderr_capture_pending_path,",
        "[plan.stdout_capture_pending_path, \"STDOUT_PENDING_TERMINAL_RECHECK\"]",
        "[plan.stderr_capture_pending_path, \"STDERR_PENDING_TERMINAL_RECHECK\"]",
        "await proveAbsent(pendingPath, outerDeadline, label)",
        "reverifyKnownIdentity( plan.stdout_capture_path,",
        "reverifyKnownIdentity( plan.stderr_capture_path,",
        "buildTerminalRecord(binding, {",
        "canonicalRecordBytes(terminal)",
        "publishCreateOnceBytes( plan.terminal_pending_path,",
        "readBoundedFile( plan.terminal_path,",
        "validateCallerTerminalRecord(",
        "validateCallerDiagnosticInventorySync(",
    )
    source_pending_recheck = _unique_span(
        runner,
        "let finalRelatedPendingAbsenceProved = true",
        "let finalIntentIdentity = artifacts.intent",
    )
    assert re.findall(
        r'^\s*\[plan\.([a-z_]+), "([A-Z_]+)"\],$',
        source_pending_recheck,
        re.MULTILINE,
    ) == [
        ("intent_pending_path", "INTENT_PENDING_TERMINAL_RECHECK"),
        ("evidence_pending_path", "EVIDENCE_PENDING_TERMINAL_RECHECK"),
        ("outcome_pending_path", "OUTCOME_PENDING_TERMINAL_RECHECK"),
    ]
    assert source_pending_recheck.count(
        "await proveAbsent(pendingPath, outerDeadline, label);"
    ) == 1
    _ordered(
        source_pending_recheck,
        "await proveAbsent(pendingPath, outerDeadline, label);",
        "finalRelatedPendingAbsenceProved = false",
        'preservePostChildFailure(error, "ENTRY_ARTIFACT_PENDING_FINAL_RECHECK_FAILED")',
        'outcomeValidationDisposition = "OUTCOME_OR_ARTIFACT_FINAL_RECHECK_FAILED"',
    )
    capture_pending_recheck = _unique_span(
        runner,
        'for (const [pendingPath, label] of [\n    [plan.stdout_capture_pending_path,',
        'try {\n    await reverifyKnownIdentity(\n      plan.stdout_capture_path,',
    )
    assert re.findall(
        r'^\s*\[plan\.([a-z_]+), "([A-Z_]+)"\],$',
        capture_pending_recheck,
        re.MULTILINE,
    ) == [
        ("stdout_capture_pending_path", "STDOUT_PENDING_TERMINAL_RECHECK"),
        ("stderr_capture_pending_path", "STDERR_PENDING_TERMINAL_RECHECK"),
    ]
    assert compact_runner.count("reverifyKnownIdentity(") == 5
    assert compact_runner.count("buildTerminalRecord(binding, {") == 1
    final_publication = compact_runner.rfind("publishCreateOnceBytes(")
    assert "plan.terminal_pending_path," in compact_runner[
        final_publication : final_publication + 500
    ]


def test_transport_terminal_reduced_assurance_disclosures_are_exact() -> None:
    source = _text(TRANSPORT)
    terminal = _function_block(source, "buildTerminalRecord")
    for token in (
        "candidate_disposition: success",
        "? (inert ? INERT_CANDIDATE_DISPOSITION : LIVE_CANDIDATE_DISPOSITION)",
        ": REFUSAL_DISPOSITION",
        'child_process_absence: "NOT_INDEPENDENTLY_PROVED"',
        "clean_environment_proof: false",
        'filesystem_access_evidence: "INCOMPLETE__APPLICATION_DECLARED_ONLY"',
        'filesystem_containment: "NOT_PROVIDED"',
        "hermeticity: false",
        'identity_assurance: "NOT_SEALED__DRIFT_DETECTION_ONLY"',
        "network_egress_protection: false",
        'os_dns_tls_certificate_network_closure: "UNTESTED_TRUSTED_HOST_ASSUMPTION"',
        'outside_root_contact_extent: "NOT_INDEPENDENTLY_PROVED"',
        'process_tree_containment: "NOT_PROVIDED"',
        'raw_header_bytes: "RAW_HEADER_BYTES_NOT_CAPTURED"',
        'result_assurance: "REDUCED_ASSURANCE / NOT_INDEPENDENT_ATTESTATION"',
        'terminal_self_publication_attestation: "NOT_CLAIMED"',
        'trusted_host_assurance: "UNAUTHENTICATED_STAGE_A_PROCESS_HOST_ASSUMPTION"',
        'trusted_host_substrate_assurance: "UNATTESTED_TRUSTED_HOST_ASSUMPTION"',
        "refusal_code: success ? \"NONE\" : result.refusalCode",
        "truncation_disposition: success",
        '? "NOT_TRUNCATED"',
        ': "NO_SUCCESSFUL_CANDIDATE__TRUNCATION_NOT_CLAIMED"',
    ):
        assert token in terminal

    assert terminal.count("CERTIFICATE_REVOCATION_RETRIEVAL_REQUESTED_DISABLED / ") == 2
    assert terminal.count("OS_ROOT_STORE_UNAUTHENTICATED / ") == 2
    assert terminal.count(
        "AUXILIARY_OS_CERTIFICATE_CONTACT_ABSENCE_NOT_INDEPENDENTLY_PROVED"
    ) == 2
    for field in ("wire_observation_disposition", "wire_framing"):
        assert f"{field}:" in terminal
    assert terminal.count("RAW_HEADER_BYTES_NOT_CAPTURED / WIRE_FRAMING_NOT_CAPTURED / ") == 2
    assert terminal.count("POST_CONTENT_LENGTH_WIRE_BYTES_NOT_OBSERVABLE / ") == 2
    assert terminal.count(
        "DUPLICATE_OR_RAW_HEADER_FORMAT_NOT_INDEPENDENTLY_OBSERVED"
    ) == 2
    for fragment in (
        "UNAUTHENTICATED_STAGE_A_PROCESS_HOST_ASSUMPTION / ",
        "UNATTESTED_TRUSTED_HOST_ASSUMPTION / REDUCED_ASSURANCE / ",
        "NOT_INDEPENDENT_ATTESTATION / NOT_SEALED__DRIFT_DETECTION_ONLY",
        "UNAUTHENTICATED_ORCHESTRATION_ASSUMPTION / NOT_ACCEPTED_SUPERVISOR / NOT_INDEPENDENT_EVIDENCE_SOURCE",
        "TEXT_REPRESENTATION_ONLY / ORIGINAL_PROVIDER_RESPONSE_BYTES_NOT_CAPTURED / ",
        "NOT_ORIGINAL_RESPONSE_OR_PACKAGE_EVIDENCE",
    ):
        assert fragment in source


def test_synchronized_rule136_documentation_and_exact_timeline_segment() -> None:
    blocks: list[bytes] = []
    for relative in DOCS_WITH_SYNCHRONIZED_BLOCK:
        raw = _bytes(relative)
        assert raw.count(RULE136_START) == 1
        assert raw.count(RULE136_END) == 1
        start = raw.index(RULE136_START)
        end = raw.index(RULE136_END, start) + len(RULE136_END)
        blocks.append(raw[start:end])
    assert all(block == blocks[0] for block in blocks[1:])
    block = blocks[0]
    assert len(block) == RULE136_BLOCK_BYTES
    assert hashlib.sha256(block).hexdigest().upper() == RULE136_BLOCK_SHA256

    block_text = block.decode("utf-8", errors="strict")
    for relative in (
        "scripts\\phase3d_rule99_public_official_document_text_transport.mjs",
        "scripts\\phase3d_rule99_public_official_document_text_entry.ps1",
        "tests\\fixtures\\phase3d_rule99_public_official_document_text_inert_response.v1.json",
        "tests\\test_phase3d_rule99_public_official_document_text.py",
    ):
        assert relative in block_text
    for phrase in (
        "exactly these eleven paths",
        "43 total",
        "STATIC_IMPLEMENTATION_CANDIDATE / IDENTITY_PINS_RESOLVED / NOT_REVIEWED / NOT_ACCEPTED / NOT_EFFECTIVE",
        "PENDING_THREE_FRESH_ZERO_FINDING_REVIEWS",
        "PENDING_EXACT_FINAL_READBACK",
        "PENDING_DIRECT_USER_ACCEPTANCE",
        "NO_PROCESS_REHEARSAL_PROVIDER_NETWORK_SOURCE_OR_TIER1_CONTACT",
        "Authoring-process incident:",
    ):
        assert phrase in block_text
    for relative in (
        "scripts/phase3d_rule99_public_official_document_text_entry.ps1",
        "scripts/phase3d_rule99_public_official_document_text_transport.mjs",
        "tests/fixtures/phase3d_rule99_public_official_document_text_inert_response.v1.json",
    ):
        assert FROZEN_IDENTITIES[relative][1] not in block_text

    timeline = _bytes("docs/timeline/PROJECT_TIMELINE.md")
    prefix = timeline[:TIMELINE_PREFIX_BYTES]
    assert len(prefix) == TIMELINE_PREFIX_BYTES
    assert hashlib.sha256(prefix).hexdigest().upper() == TIMELINE_PREFIX_SHA256
    rule136_start = TIMELINE_PREFIX_BYTES + 1
    rule136_end = rule136_start + len(block)
    assert timeline[TIMELINE_PREFIX_BYTES:rule136_start] == b"\n"
    assert timeline[rule136_start:rule136_end] == block
    assert len(timeline) > rule136_end
    assert timeline[rule136_end:rule136_end + 1] == b"\n"
    assert timeline.count(RULE136_START) == 1
    assert timeline.count(RULE136_END) == 1


def test_rule136_source_mentions_only_expected_project_components() -> None:
    combined = _text(TRANSPORT) + _text(ENTRY)
    for name in (
        "phase3d_rule99_public_official_document_text_transport.mjs",
        "phase3d_rule99_public_official_document_text_entry.ps1",
        "phase3d_rule99_public_official_document_text_inert_response.v1.json",
    ):
        assert name in combined
    for forbidden in (
        "phase3d_cpython_native_metadata_helper",
        "phase3d_cpython_supply",
        "phase3d_host_closure_attestation",
        "M:\\",
        "C:\\Users\\",
        ".venv",
    ):
        assert forbidden not in combined


def test_synchronized_rule161_documentation_and_exact_timeline_append() -> None:
    blocks: list[bytes] = []
    for relative in DOCS_WITH_SYNCHRONIZED_BLOCK:
        raw = _rule174_reconstructed_rule172_document(relative)
        assert raw.count(RULE161_START) == 1
        assert raw.count(RULE161_END) == 1
        start = raw.index(RULE161_START)
        marker_end = raw.index(RULE161_END, start) + len(RULE161_END)
        assert raw[marker_end:marker_end + 2] == b"\n\n"
        blocks.append(raw[start:marker_end + 1])

        reconstructed = raw
        for later_rule in (172, 170, 169, 168, 166, 165, 164, 162, 161):
            reconstructed = _remove_synchronized_status_block(
                reconstructed, later_rule
            )
        expected_bytes, expected_sha256 = RULE160_ACCEPTED_DOCUMENT_IDENTITIES[relative]
        assert len(reconstructed) == expected_bytes
        assert hashlib.sha256(reconstructed).hexdigest().upper() == expected_sha256

        assert reconstructed.count(RULE160_START) == 1
        assert reconstructed.count(RULE160_END) == 1
        rule160_start = reconstructed.index(RULE160_START)
        rule160_marker_end = (
            reconstructed.index(RULE160_END, rule160_start) + len(RULE160_END)
        )
        assert reconstructed[rule160_marker_end:rule160_marker_end + 1] == b"\n"
        rule160_block = reconstructed[rule160_start:rule160_marker_end + 1]
        assert len(rule160_block) == RULE160_BLOCK_BYTES
        assert (
            hashlib.sha256(rule160_block).hexdigest().upper()
            == RULE160_BLOCK_SHA256
        )

    assert all(block == blocks[0] for block in blocks[1:])
    block = blocks[0]
    assert len(block) == RULE161_BLOCK_BYTES
    assert hashlib.sha256(block).hexdigest().upper() == RULE161_BLOCK_SHA256

    block_text = block.decode("utf-8", errors="strict")
    for phrase in (
        "Rule 160 is therefore\nACCEPTED / EFFECTIVE / COMPLETE / CLOSED",
        "REFUSED / ENTRY_OUTCOME_MISSING / exit 0xFFFF0000",
        "It neither proves that\nRule 159 followed that path",
        "The entry point places one outer try immediately after the unchanged",
        "The outer catch snapshots its own error as OuterFailure",
        "The existing sole outcome-publication try remains after the outer catch",
        "ENTRY_OUTCOME_PUBLICATION_OR_READBACK_FAILED",
        "does not and cannot catch or diagnose source parsing or compilation failure",
        "Rule 161 is exactly ten paths and no eleventh:",
        "Rule 161 is static only",
        "PENDING_THREE_FRESH_ZERO_FINDING_REVIEWS",
        "PENDING_ROOT_CONTROLLED_FINAL_READBACK",
        "PENDING_RULE149_DELEGATED_ACCEPTANCE",
        "NO_PLAN_ACTIONID_PROCESS_REHEARSAL_TIER1_RULE2_PHASE3_COMPLETION_OR_PHASE4_AUTHORITY",
    ):
        assert phrase in block_text

    for forbidden in (
        FROZEN_IDENTITIES[
            "scripts/phase3d_rule99_public_official_document_text_entry.ps1"
        ][1],
        FROZEN_IDENTITIES[
            "scripts/phase3d_rule99_public_official_document_text_transport.mjs"
        ][1],
        "RULE161_THREE_FRESH_REVIEWS_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3",
        "RULE161_FINAL_READBACK_CONFIRMED",
        "RULE161_ACCEPTED_UNDER_USER_DELEGATED_RULE149_PHASE3_AUTHORITY",
        "RULE161_DELEGATED_ACCEPTANCE_EFFECTIVE_COMPLETE_CLOSED",
    ):
        assert forbidden not in block_text

    timeline = _bytes("docs/timeline/PROJECT_TIMELINE.md")
    prefix = timeline[:RULE161_TIMELINE_PREFIX_BYTES]
    assert len(prefix) == RULE161_TIMELINE_PREFIX_BYTES
    assert (
        hashlib.sha256(prefix).hexdigest().upper()
        == RULE161_TIMELINE_PREFIX_SHA256
    )
    rule161_start = RULE161_TIMELINE_PREFIX_BYTES + 1
    rule161_end = rule161_start + len(block)
    assert timeline[RULE161_TIMELINE_PREFIX_BYTES:rule161_start] == b"\n"
    assert timeline[rule161_start:rule161_end] == block
    assert len(timeline) > rule161_end
    assert timeline[rule161_end:rule161_end + 1] == b"\n"
    assert timeline.count(RULE161_START) == 1
    assert timeline.count(RULE161_END) == 1


def test_synchronized_rule165_documentation_and_exact_timeline_append() -> None:
    blocks: list[bytes] = []
    for relative in DOCS_WITH_SYNCHRONIZED_BLOCK:
        raw = _rule174_reconstructed_rule172_document(relative)
        assert raw.count(RULE165_START) == 1
        assert raw.count(RULE165_END) == 1
        start = raw.index(RULE165_START)
        marker_end = raw.index(RULE165_END, start) + len(RULE165_END)
        assert raw[marker_end:marker_end + 2] == b"\n\n"
        blocks.append(raw[start:marker_end + 1])

        reconstructed = raw
        for later_rule in (172, 170, 169, 168, 166, 165):
            reconstructed = _remove_synchronized_status_block(
                reconstructed, later_rule
            )
        expected_bytes, expected_sha256 = RULE164_ACCEPTED_DOCUMENT_IDENTITIES[relative]
        assert len(reconstructed) == expected_bytes
        assert hashlib.sha256(reconstructed).hexdigest().upper() == expected_sha256

        assert reconstructed.count(RULE164_START) == 1
        assert reconstructed.count(RULE164_END) == 1
        rule164_start = reconstructed.index(RULE164_START)
        rule164_marker_end = (
            reconstructed.index(RULE164_END, rule164_start) + len(RULE164_END)
        )
        assert reconstructed[rule164_marker_end:rule164_marker_end + 1] == b"\n"
        rule164_block = reconstructed[rule164_start:rule164_marker_end + 1]
        assert len(rule164_block) == RULE164_BLOCK_BYTES
        assert (
            hashlib.sha256(rule164_block).hexdigest().upper()
            == RULE164_BLOCK_SHA256
        )

    assert all(block == blocks[0] for block in blocks[1:])
    block = blocks[0]
    assert len(block) == RULE165_BLOCK_BYTES
    assert hashlib.sha256(block).hexdigest().upper() == RULE165_BLOCK_SHA256

    block_text = block.decode("utf-8", errors="strict")
    for phrase in (
        "Rule 164 is ACCEPTED / EFFECTIVE / COMPLETE / CLOSED",
        "independently visible static coverage seam",
        "does not establish that Rule\n163 reached that phase",
        "the\nfirst executable token is the existing outer try",
        "require exactly eight\n   elements",
        "assign Mode, ActionId, Attempt, and PlanSha256 only after all checks pass",
        "ENTRY_OUTCOME_PUBLICATION_OR_READBACK_FAILED",
        "transport change is limited to its exact\nentry byte-count and SHA-256 pin",
        "Rule 165 is exactly ten paths and no eleventh:",
        "Rule 165 is dormant static implementation",
        "PENDING_THREE_FRESH_ZERO_FINDING_REVIEWS",
        "PENDING_ROOT_CONTROLLED_FINAL_READBACK",
        "PENDING_RULE149_DELEGATED_ACCEPTANCE",
        "NO_PLAN_ACTIONID_PROCESS_REHEARSAL_TIER1_RULE2_PHASE3_COMPLETION_OR_PHASE4_AUTHORITY",
    ):
        assert phrase in block_text

    for forbidden in (
        FROZEN_IDENTITIES[
            "scripts/phase3d_rule99_public_official_document_text_entry.ps1"
        ][1],
        FROZEN_IDENTITIES[
            "scripts/phase3d_rule99_public_official_document_text_transport.mjs"
        ][1],
        "RULE165_THREE_FRESH_REVIEWS_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3",
        "RULE165_FINAL_READBACK_CONFIRMED",
        "RULE165_ACCEPTED_UNDER_USER_DELEGATED_RULE149_PHASE3_AUTHORITY",
        "RULE165_DELEGATED_ACCEPTANCE_EFFECTIVE_COMPLETE_CLOSED",
    ):
        assert forbidden not in block_text

    timeline = _bytes("docs/timeline/PROJECT_TIMELINE.md")
    prefix = timeline[:RULE165_TIMELINE_PREFIX_BYTES]
    assert len(prefix) == RULE165_TIMELINE_PREFIX_BYTES
    assert (
        hashlib.sha256(prefix).hexdigest().upper()
        == RULE165_TIMELINE_PREFIX_SHA256
    )
    rule165_start = RULE165_TIMELINE_PREFIX_BYTES + 1
    rule165_end = rule165_start + len(block)
    assert timeline[RULE165_TIMELINE_PREFIX_BYTES:rule165_start] == b"\n"
    assert timeline[rule165_start:rule165_end] == block
    assert len(timeline) > rule165_end
    assert timeline[rule165_end:rule165_end + 1] == b"\n"
    assert timeline.count(RULE165_START) == 1
    assert timeline.count(RULE165_END) == 1


def test_synchronized_rule169_snapshot_reconstructs_rule168_and_owns_timeline_tail() -> None:
    rule169_blocks: list[bytes] = []
    rule168_blocks: list[bytes] = []
    for relative in DOCS_WITH_SYNCHRONIZED_BLOCK:
        current = _rule174_reconstructed_rule172_document(relative)
        rule170_current = _remove_synchronized_status_block(current, 172)
        raw = _remove_synchronized_status_block(rule170_current, 170)
        assert (
            len(raw),
            hashlib.sha256(raw).hexdigest().upper(),
        ) == RULE169_CURRENT_DOCUMENT_IDENTITIES[relative]

        assert raw.count(RULE169_START) == 1
        assert raw.count(RULE169_END) == 1
        rule169_start = raw.index(RULE169_START)
        rule169_marker_end = (
            raw.index(RULE169_END, rule169_start) + len(RULE169_END)
        )
        assert raw[rule169_marker_end : rule169_marker_end + 2] == b"\n\n"
        rule169_blocks.append(raw[rule169_start : rule169_marker_end + 1])

        reconstructed = _remove_synchronized_status_block(raw, 169)
        expected = RULE168_ACCEPTED_DOCUMENT_IDENTITIES[relative]
        assert (
            len(reconstructed),
            hashlib.sha256(reconstructed).hexdigest().upper(),
        ) == expected

        assert raw.count(RULE168_START) == 1
        assert raw.count(RULE168_END) == 1
        rule168_start = raw.index(RULE168_START)
        rule168_marker_end = (
            raw.index(RULE168_END, rule168_start) + len(RULE168_END)
        )
        assert rule169_start < rule168_start
        assert raw[rule168_marker_end : rule168_marker_end + 2] == b"\n\n"
        rule168_blocks.append(raw[rule168_start : rule168_marker_end + 1])

    timeline_relative = "docs/timeline/PROJECT_TIMELINE.md"
    timeline_current = _bytes(timeline_relative)
    timeline = timeline_current[
        : RULE169_CURRENT_DOCUMENT_IDENTITIES[timeline_relative][0]
    ]
    assert (
        len(timeline),
        hashlib.sha256(timeline).hexdigest().upper(),
    ) == RULE169_CURRENT_DOCUMENT_IDENTITIES[timeline_relative]
    prefix = timeline[:RULE169_TIMELINE_PREFIX_BYTES]
    assert (len(prefix), hashlib.sha256(prefix).hexdigest().upper()) == (
        RULE169_TIMELINE_PREFIX_BYTES,
        RULE169_TIMELINE_PREFIX_SHA256,
    )
    assert (
        len(prefix),
        hashlib.sha256(prefix).hexdigest().upper(),
    ) == RULE168_ACCEPTED_DOCUMENT_IDENTITIES[timeline_relative]
    timeline_rule169_start = RULE169_TIMELINE_PREFIX_BYTES + 1
    assert timeline[
        RULE169_TIMELINE_PREFIX_BYTES:timeline_rule169_start
    ] == b"\n"
    assert timeline.count(RULE169_START) == 1
    assert timeline.count(RULE169_END) == 1
    assert timeline.index(RULE169_START) == timeline_rule169_start
    timeline_rule169_block = timeline[timeline_rule169_start:]
    assert timeline_rule169_block.endswith(RULE169_END + b"\n")
    rule169_blocks.append(timeline_rule169_block)

    assert timeline.count(RULE168_START) == 1
    assert timeline.count(RULE168_END) == 1
    timeline_rule168_start = timeline.index(RULE168_START)
    timeline_rule168_marker_end = (
        timeline.index(RULE168_END, timeline_rule168_start) + len(RULE168_END)
    )
    assert (
        timeline[timeline_rule168_marker_end : timeline_rule168_marker_end + 2]
        == b"\n\n"
    )
    rule168_blocks.append(
        timeline[timeline_rule168_start : timeline_rule168_marker_end + 1]
    )

    assert len(rule169_blocks) == 7
    assert all(block == rule169_blocks[0] for block in rule169_blocks[1:])
    rule169_block = rule169_blocks[0]
    assert (
        len(rule169_block),
        hashlib.sha256(rule169_block).hexdigest().upper(),
    ) == (RULE169_BLOCK_BYTES, RULE169_BLOCK_SHA256)

    assert len(rule168_blocks) == 7
    assert all(block == rule168_blocks[0] for block in rule168_blocks[1:])
    rule168_block = rule168_blocks[0]
    assert (
        len(rule168_block),
        hashlib.sha256(rule168_block).hexdigest().upper(),
    ) == (RULE168_BLOCK_BYTES, RULE168_BLOCK_SHA256)

    block_text = rule169_block.decode("utf-8", errors="strict")
    for required in (
        "The exact accepted Rule 168 documentation identities are:",
        "Rule 168 is ACCEPTED /\nEFFECTIVE / COMPLETE / CLOSED",
        "Rule 169 is static implementation and documentation only.",
        "nine\n   exact preimage reconstructions",
        "byte-exact focused-test reconstruction is unavailable",
        "must not be fabricated",
        "bounded-edit-inventory limitation",
        "Before delegated acceptance, three fresh independent tracks must each return",
        "Evidence order forbids this block from recording Rule 169 final identities",
        "PENDING_THREE_FRESH_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3_REVIEWS",
        "PENDING_ROOT_CONTROLLED_FINAL_READBACK",
        "PENDING_RULE149_DELEGATED_ACCEPTANCE",
        "NOT_ACCEPTED / NOT_EFFECTIVE",
        "NO_PLAN_ACTIONID_ATTEMPT_EXECUTION_OR_OUTCOME_AUTHORIZED",
    ):
        assert required in block_text
    for forbidden in (
        FROZEN_IDENTITIES[
            "scripts/phase3d_rule99_public_official_document_text_entry.ps1"
        ][1],
        FROZEN_IDENTITIES[
            "scripts/phase3d_rule99_public_official_document_text_transport.mjs"
        ][1],
        "RULE169_THREE_FRESH_REVIEWS_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3",
        "RULE169_FINAL_READBACK_CONFIRMED",
        "RULE169_ACCEPTED_UNDER_USER_DELEGATED_RULE149_PHASE3_AUTHORITY",
        "RULE169_DELEGATED_ACCEPTANCE_EFFECTIVE_COMPLETE_CLOSED",
        "Rule 169 is ACCEPTED / EFFECTIVE / COMPLETE / CLOSED",
    ):
        assert forbidden not in block_text


# RULE170_FOCUSED_TEST_UPDATE_START
RULE170_START = b"<!-- RULE170_STATUS_BLOCK_START -->"
RULE170_END = b"<!-- RULE170_STATUS_BLOCK_END -->"
RULE170_BLOCK_BYTES = 34_200
RULE170_BLOCK_SHA256 = "D7A2DB889131492C27576D5BDF0B5D433BD696099ABD107776264F35625BA12D"
RULE170_TIMELINE_PREFIX_BYTES = 2_253_737
RULE170_TIMELINE_PREFIX_SHA256 = (
    "2BD779B0ACA7623BBFE4D04403B3B48F099FC5B9D47DF98D3C38523901479651"
)
RULE170_CURRENT_DOCUMENT_IDENTITIES = {
    "README.md": (
        1_211_830,
        "1647CE2AD535EFBC7B84CD84335404FF02D06CBF3606EC4917A3A4CCF442A014",
    ),
    "docs/CURRENT_PHASE.md": (
        1_634_833,
        "E63763ACCC59F562B1139C8A37C3AEBE438AEAD76A606FB54D541875BAA4C3E2",
    ),
    "docs/PROJECT_COMPLETION_PLAN.md": (
        1_187_262,
        "066B6FA18D606B8CEC848226998582CCB60388227B772DC1E1957010DCBBAB5B",
    ),
    "docs/PROJECT_MEMORY.md": (
        1_760_601,
        "F803CAF36159E6046EA01C3A29A793D50200863398F6FC5522328FAE935F3DF3",
    ),
    "docs/ROADMAP.md": (
        1_195_229,
        "54BFFB1F02DD1B532A6B3DFB20F004948438022EA5A313E5062D1B4C7936260C",
    ),
    "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md": (
        1_527_586,
        "B0C7BBB1A575F3993291A943796DDDFBBFAC66CC3EF6DD2272CB04A19CD70919",
    ),
    "docs/timeline/PROJECT_TIMELINE.md": (
        2_287_938,
        "8F3A57640BF2521FDCDE139F4E495D4AF3299D01F8D720BCB3B115221E83B188",
    ),
}
RULE170_PLAN = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/plans/"
    "inert-official-document-text-rehearsal/"
    "aadcff4f2b126699a054f20d3573ef14/attempt-000001/action-plan.json"
)
RULE170_PLAN_IDENTITY = (
    7_571,
    "A69AA2778899FF1B62DBAEEC157C521F4508AB11FA5FDECA6E4D73451E746C2E",
)
RULE166_ACCEPTED_PLAN = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/plans/"
    "inert-official-document-text-rehearsal/"
    "e29a2e230529fe67164b63b7fcaa9d55/attempt-000001/action-plan.json"
)
RULE166_ACCEPTED_PLAN_IDENTITY = (
    7_570,
    "8471939F36211DF344035ED9705D9B2E44D864315C2E562522E9462ABA3A65FE",
)
RULE166_START = b"<!-- RULE166_STATUS_BLOCK_START -->"
RULE166_END = b"<!-- RULE166_STATUS_BLOCK_END -->"
RULE166_OUTER_IDENTITY = (
    16_314,
    "A7445AF50690D1E1F59FF7111675A67434A277A1E8321D9A99825C800DEFE268",
)
RULE166_CALLER_IDENTITY = (
    10_314,
    "9804E269CE4B8F103C6BA76C7795D6BD8FF89E6615AF79635F32626425F7BAF8",
)
RULE171_OUTER_IDENTITY = (
    16_314,
    "CB02F38291AD629ECC383EE2DDEE32A5DE8E009A6317FEED01436F4F97157FE4",
)
RULE171_CALLER_IDENTITY = (
    10_314,
    "8A6C1ED91677A9D5EFF1C190C449AB847FFDC415CAEB72E75D4B3522CA4D1990",
)
RULE170_CHANGED_PLAN_KEYS = {
    "action_id",
    "action_root",
    "capture_root",
    "entry_byte_count",
    "entry_sha256",
    "evidence_path",
    "evidence_pending_path",
    "intent_path",
    "intent_pending_path",
    "outcome_path",
    "outcome_pending_path",
    "plan_path",
    "stderr_capture_path",
    "stderr_capture_pending_path",
    "stdout_capture_path",
    "stdout_capture_pending_path",
    "temp_root",
    "terminal_path",
    "terminal_pending_path",
    "transport_byte_count",
    "transport_sha256",
    "work_root",
}
RULE170_TEST_PREIMAGE_IDENTITY = (
    251_806,
    "57B81CC4013791420E2783EEA7F4C94DBAE90DD1ACE54421F81E78AA5C75DD24",
)
RULE170_ADAPTATION_ONE_OLD = (
    b"        raw = _bytes(relative)\n"
    b"        assert _identity(relative) == "
    b"RULE169_CURRENT_DOCUMENT_IDENTITIES[relative]\n"
)
RULE170_ADAPTATION_ONE_NEW = (
    b"        current = _bytes(relative)\n"
    b"        raw = _remove_synchronized_status_block(current, 170)\n"
    b"        assert (\n"
    b"            len(raw),\n"
    b"            hashlib.sha256(raw).hexdigest().upper(),\n"
    b"        ) == RULE169_CURRENT_DOCUMENT_IDENTITIES[relative]\n"
)
RULE170_ADAPTATION_TWO_OLD = (
    b"    timeline = _bytes(timeline_relative)\n"
    b"    assert _identity(timeline_relative) == "
    b"RULE169_CURRENT_DOCUMENT_IDENTITIES[\n"
    b"        timeline_relative\n"
    b"    ]\n"
)
RULE170_ADAPTATION_TWO_NEW = (
    b"    timeline_current = _bytes(timeline_relative)\n"
    b"    timeline = timeline_current[\n"
    b"        : RULE169_CURRENT_DOCUMENT_IDENTITIES[timeline_relative][0]\n"
    b"    ]\n"
    b"    assert (\n"
    b"        len(timeline),\n"
    b"        hashlib.sha256(timeline).hexdigest().upper(),\n"
    b"    ) == RULE169_CURRENT_DOCUMENT_IDENTITIES[timeline_relative]\n"
)
RULE170_ADAPTATION_THREE_OLD = (
    b"        for later_rule in (169, 168, 166, 165, 164, 162, 161):\n"
)
RULE170_ADAPTATION_THREE_NEW = (
    b"        for later_rule in (170, 169, 168, 166, 165, 164, 162, 161):\n"
)
RULE170_ADAPTATION_FOUR_OLD = b"        for later_rule in (169, 168, 166, 165):\n"
RULE170_ADAPTATION_FOUR_NEW = (
    b"        for later_rule in (170, 169, 168, 166, 165):\n"
)
RULE170_ADAPTATION_FIVE_OLD = (
    b'    source = _text("tests/'
    b'test_phase3d_rule99_public_official_document_text.py")\n'
)
RULE170_ADAPTATION_FIVE_NEW = (
    b"    source = _rule170_reconstructed_focused_test_preimage().decode(\n"
    b'        "utf-8", errors="strict"\n'
    b"    )\n"
)
RULE170_TEST_UPDATE_MARKER = b"\n\n# RULE170_FOCUSED_TEST_UPDATE_START\n"


def _rule170_reconstructed_focused_test_preimage() -> bytes:
    raw = _rule172_reconstructed_focused_test_preimage()
    replacements = (
        (RULE170_ADAPTATION_ONE_NEW, RULE170_ADAPTATION_ONE_OLD),
        (RULE170_ADAPTATION_TWO_NEW, RULE170_ADAPTATION_TWO_OLD),
        (RULE170_ADAPTATION_THREE_NEW, RULE170_ADAPTATION_THREE_OLD),
        (RULE170_ADAPTATION_FOUR_NEW, RULE170_ADAPTATION_FOUR_OLD),
        (RULE170_ADAPTATION_FIVE_NEW, RULE170_ADAPTATION_FIVE_OLD),
    )
    for current, predecessor in replacements:
        assert raw.count(current) == 1
        raw = raw.replace(current, predecessor, 1)
    assert raw.count(RULE170_TEST_UPDATE_MARKER) == 1
    return raw[: raw.index(RULE170_TEST_UPDATE_MARKER)]


def test_rule170_snapshot_reconstructs_rule169_and_owns_timeline_tail() -> None:
    blocks: list[bytes] = []
    for relative in DOCS_WITH_SYNCHRONIZED_BLOCK:
        current = _rule174_reconstructed_rule172_document(relative)
        raw = _remove_synchronized_status_block(current, 172)
        assert (
            len(raw),
            hashlib.sha256(raw).hexdigest().upper(),
        ) == RULE170_CURRENT_DOCUMENT_IDENTITIES[relative]
        assert raw.count(RULE170_START) == 1
        assert raw.count(RULE170_END) == 1
        start = raw.index(RULE170_START)
        marker_end = raw.index(RULE170_END, start) + len(RULE170_END)
        assert raw[marker_end : marker_end + 2] == b"\n\n"
        blocks.append(raw[start : marker_end + 1])

        reconstructed = _remove_synchronized_status_block(raw, 170)
        assert (
            len(reconstructed),
            hashlib.sha256(reconstructed).hexdigest().upper(),
        ) == RULE169_CURRENT_DOCUMENT_IDENTITIES[relative]

    timeline_relative = "docs/timeline/PROJECT_TIMELINE.md"
    timeline_current = _bytes(timeline_relative)
    timeline = timeline_current[:RULE172_TIMELINE_PREFIX_BYTES]
    assert (
        len(timeline),
        hashlib.sha256(timeline).hexdigest().upper(),
    ) == RULE170_CURRENT_DOCUMENT_IDENTITIES[timeline_relative]
    prefix = timeline[:RULE170_TIMELINE_PREFIX_BYTES]
    assert (len(prefix), hashlib.sha256(prefix).hexdigest().upper()) == (
        RULE170_TIMELINE_PREFIX_BYTES,
        RULE170_TIMELINE_PREFIX_SHA256,
    )
    assert (
        len(prefix),
        hashlib.sha256(prefix).hexdigest().upper(),
    ) == RULE169_CURRENT_DOCUMENT_IDENTITIES[timeline_relative]
    timeline_rule170_start = RULE170_TIMELINE_PREFIX_BYTES + 1
    assert timeline[
        RULE170_TIMELINE_PREFIX_BYTES:timeline_rule170_start
    ] == b"\n"
    assert timeline.count(RULE170_START) == 1
    assert timeline.count(RULE170_END) == 1
    assert timeline.index(RULE170_START) == timeline_rule170_start
    timeline_block = timeline[timeline_rule170_start:]
    assert timeline_block.endswith(RULE170_END + b"\n")
    blocks.append(timeline_block)

    assert len(blocks) == 7
    assert all(block == blocks[0] for block in blocks[1:])
    block = blocks[0]
    assert (len(block), hashlib.sha256(block).hexdigest().upper()) == (
        RULE170_BLOCK_BYTES,
        RULE170_BLOCK_SHA256,
    )
    block_text = block.decode("utf-8", errors="strict")
    for required in (
        "Rule 169 is ACCEPTED /\nEFFECTIVE / COMPLETE / CLOSED",
        "Rule 170 is exactly nine paths and no tenth",
        "focused test's exact accepted Rule 169 preimage is 251,806 bytes",
        "reconstructs its own accepted Rule 169 preimage",
        "reversing exactly five\nbounded Rule 170 substitutions",
        "exactly eight byte-exact preimage reconstructions",
        "every eventually accepted Rule 170 final nine-path\nidentity",
        "terminal-LF Rule 170 block identity and all seven byte-identical\ncopies",
        "PENDING_THREE_FRESH_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3_REVIEWS",
        "PENDING_ROOT_CONTROLLED_FINAL_READBACK",
        "PENDING_RULE149_DELEGATED_ACCEPTANCE",
        "NOT_ACCEPTED / NOT_EFFECTIVE",
        "NO_RESET_IMPORT_RUNNER_PROCESS_REHEARSAL_TIER1_RULE2_PHASE3_COMPLETION_OR_PHASE4_AUTHORITY",
    ):
        assert required in block_text
    for forbidden in (
        "RULE170_THREE_FRESH_REVIEWS_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3",
        "RULE170_FINAL_READBACK_CONFIRMED",
        "RULE170_ACCEPTED_UNDER_USER_DELEGATED_RULE149_PHASE3_AUTHORITY",
        "RULE170_DELEGATED_ACCEPTANCE_EFFECTIVE_COMPLETE_CLOSED",
        "Rule 170 is ACCEPTED / EFFECTIVE / COMPLETE / CLOSED",
    ):
        assert forbidden not in block_text


def test_rule170_plan_is_exact_canonical_22_value_successor() -> None:
    current_raw = RULE170_PLAN.read_bytes()
    accepted_raw = RULE166_ACCEPTED_PLAN.read_bytes()
    assert (
        len(current_raw),
        hashlib.sha256(current_raw).hexdigest().upper(),
    ) == RULE170_PLAN_IDENTITY
    assert (
        len(accepted_raw),
        hashlib.sha256(accepted_raw).hexdigest().upper(),
    ) == RULE166_ACCEPTED_PLAN_IDENTITY

    assert current_raw.isascii()
    assert not current_raw.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in current_raw
    assert b"\x00" not in current_raw
    assert current_raw.endswith(b"\n")
    assert not current_raw.endswith(b"\n\n")
    assert current_raw.count(b"\n") == 1

    current = json.loads(current_raw.decode("ascii"))
    accepted = json.loads(accepted_raw.decode("ascii"))
    assert current_raw == (
        json.dumps(current, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
        .encode("ascii")
        + b"\n"
    )
    assert len(current) == 66
    assert list(current) == sorted(current)
    assert set(current) == RULE170_PLAN_KEYS
    assert current.keys() == accepted.keys()
    changed = {key for key in current if current[key] != accepted[key]}
    assert changed == RULE170_CHANGED_PLAN_KEYS
    assert len(changed) == 22
    assert sum(current[key] == accepted[key] for key in current) == 44
    assert current["action_id"] == "aadcff4f2b126699a054f20d3573ef14"
    assert current["attempt"] == "attempt-000001"
    assert current["mode"] == "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL"
    assert current["entry_byte_count"] == 101_055
    assert current["entry_sha256"] == (
        "FAD0A509CD8843ADB616732EF3F392A48D6B9A907C3B6C7D3F8657D2728981F1"
    )
    assert current["transport_byte_count"] == 115_348
    assert current["transport_sha256"] == (
        "67C43331041056576C0881876C735F00938677496CE20BAAEA3F57A2B5759155"
    )
    assert (current["entry_byte_count"], current["entry_sha256"]) == (
        101_055,
        "FAD0A509CD8843ADB616732EF3F392A48D6B9A907C3B6C7D3F8657D2728981F1",
    )
    assert (current["transport_byte_count"], current["transport_sha256"]) == (
        115_348,
        "67C43331041056576C0881876C735F00938677496CE20BAAEA3F57A2B5759155",
    )
    assert _identity(
        "tests/fixtures/phase3d_rule99_public_official_document_text_inert_response.v1.json"
    ) == (current["fixture_byte_count"], current["fixture_sha256"])
    assert (current["fixture_byte_count"], current["fixture_sha256"]) == (
        352,
        "D5779BBD8DCF043D05F7B99BAD23503E435FF1738DAB91466AACE8D207DC80D1",
    )
    assert re.fullmatch(r"[0-9a-f]{32}", current["action_id"])
    assert current["application_retry_count"] == 0
    assert {
        key: current[key]
        for key in (
            "preflight_deadline_seconds",
            "http_deadline_seconds",
            "entry_work_deadline_seconds",
            "entry_publication_deadline_seconds",
            "host_cancellation_deadline_seconds",
            "host_termination_deadline_seconds",
            "outer_deadline_seconds",
            "publication_reserve_seconds",
            "termination_reserve_seconds",
        )
    } == {
        "preflight_deadline_seconds": 30,
        "http_deadline_seconds": 120,
        "entry_work_deadline_seconds": 180,
        "entry_publication_deadline_seconds": 210,
        "host_cancellation_deadline_seconds": 240,
        "host_termination_deadline_seconds": 270,
        "outer_deadline_seconds": 300,
        "publication_reserve_seconds": 30,
        "termination_reserve_seconds": 30,
    }
    assert current["connector_arguments"] == {
        "completion_option": "RESPONSE_HEADERS_READ",
        "http_version": "1.1",
        "request_body": "NONE",
        "uri_source": "EXACT_CANONICAL_URI",
    }
    assert current["request_headers"] == {
        "Accept": "text/html, text/plain, application/json",
        "Accept-Charset": "utf-8",
        "Accept-Encoding": "identity",
        "Cache-Control": "no-store, no-cache",
        "Connection": "close",
        "User-Agent": "MRIE-Rule99-StageA/1.0",
    }
    assert current["exclusions"] == accepted["exclusions"]
    assert current["terminal_states"] == [
        "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL_CANDIDATE",
        "RULE99_PUBLIC_OFFICIAL_DOCUMENT_EVIDENCE_CANDIDATE",
        "REFUSED",
    ]
    path_keys = (
        "action_root",
        "capture_root",
        "entry_path",
        "evidence_path",
        "evidence_pending_path",
        "intent_path",
        "intent_pending_path",
        "outcome_path",
        "outcome_pending_path",
        "plan_path",
        "stderr_capture_path",
        "stderr_capture_pending_path",
        "stdout_capture_path",
        "stdout_capture_pending_path",
        "temp_root",
        "terminal_path",
        "terminal_pending_path",
        "transport_path",
        "work_root",
    )
    path_values = [current[key] for key in path_keys]
    assert len(path_values) == 19
    assert len({value.casefold() for value in path_values}) == 19
    assert current["fixture_path"].casefold() not in {
        value.casefold() for value in path_values
    }
    action_bound_keys = (
        "capture_root",
        "evidence_path",
        "evidence_pending_path",
        "intent_path",
        "intent_pending_path",
        "outcome_path",
        "outcome_pending_path",
        "stderr_capture_path",
        "stderr_capture_pending_path",
        "stdout_capture_path",
        "stdout_capture_pending_path",
        "temp_root",
        "terminal_path",
        "terminal_pending_path",
        "work_root",
    )
    action_root = ROOT / (
        "reports/phase3d-rule99-public-official-document-text/actions/"
        "inert-official-document-text-rehearsal/"
        "aadcff4f2b126699a054f20d3573ef14/attempt-000001"
    )
    assert action_root.is_dir()
    for key in action_bound_keys:
        assert current["action_id"] in current[key]
    assert sorted(path.name for path in RULE170_PLAN.parent.iterdir()) == [
        "action-plan.json"
    ]


def test_rule171_prospective_caller_is_exact_rule166_derivation() -> None:
    raw = _bytes("docs/CURRENT_PHASE.md")

    def block(start_marker: bytes, end_marker: bytes) -> bytes:
        assert raw.count(start_marker) == 1
        assert raw.count(end_marker) == 1
        start = raw.index(start_marker)
        end = raw.index(end_marker, start) + len(end_marker)
        return raw[start:end]

    def outer_source(status_block: bytes) -> bytes:
        start_marker = b"~~~javascript\n"
        end_marker = b"\n~~~"
        assert status_block.count(start_marker) == 1
        start = status_block.index(start_marker) + len(start_marker)
        assert status_block.count(end_marker, start) == 1
        end = status_block.index(end_marker, start)
        return status_block[start:end]

    accepted_outer = outer_source(block(RULE166_START, RULE166_END))
    prospective_outer = outer_source(block(RULE170_START, RULE170_END))
    assert (
        len(accepted_outer),
        hashlib.sha256(accepted_outer).hexdigest().upper(),
    ) == RULE166_OUTER_IDENTITY
    assert (
        len(prospective_outer),
        hashlib.sha256(prospective_outer).hexdigest().upper(),
    ) == RULE171_OUTER_IDENTITY

    assert accepted_outer.count(b"rule166") == 59
    assert accepted_outer.count(b"RULE166") == 7
    assert accepted_outer.count(b"Rule 166") == 1
    assert accepted_outer.count(b"e29a2e230529fe67164b63b7fcaa9d55") == 2
    assert accepted_outer.count(
        b"8471939F36211DF344035ED9705D9B2E44D864315C2E562522E9462ABA3A65FE"
    ) == 1
    derived = (
        accepted_outer.replace(b"rule166", b"rule170")
        .replace(b"RULE166", b"RULE170")
        .replace(b"Rule 166", b"Rule 170")
        .replace(
            b"e29a2e230529fe67164b63b7fcaa9d55",
            b"aadcff4f2b126699a054f20d3573ef14",
        )
        .replace(
            b"8471939F36211DF344035ED9705D9B2E44D864315C2E562522E9462ABA3A65FE",
            b"A69AA2778899FF1B62DBAEEC157C521F4508AB11FA5FDECA6E4D73451E746C2E",
        )
    )
    assert prospective_outer == derived

    caller_start = b"  code: String.raw`"
    caller_end = b"`,\n  timeout_ms:"
    assert accepted_outer.count(caller_start) == 1
    assert prospective_outer.count(caller_start) == 1
    accepted_caller_start = accepted_outer.index(caller_start) + len(caller_start)
    prospective_caller_start = prospective_outer.index(caller_start) + len(caller_start)
    accepted_caller = accepted_outer[
        accepted_caller_start : accepted_outer.index(caller_end, accepted_caller_start)
    ]
    prospective_caller = prospective_outer[
        prospective_caller_start : prospective_outer.index(
            caller_end, prospective_caller_start
        )
    ]
    assert (
        len(accepted_caller),
        hashlib.sha256(accepted_caller).hexdigest().upper(),
    ) == RULE166_CALLER_IDENTITY
    assert (
        len(prospective_caller),
        hashlib.sha256(prospective_caller).hexdigest().upper(),
    ) == RULE171_CALLER_IDENTITY
    for source in (prospective_outer, prospective_caller):
        assert source.isascii()
        assert b"\r" not in source
        assert b"\xe2\x80\xa8" not in source
        assert b"\xe2\x80\xa9" not in source
        assert b"${" not in source
        assert not source.endswith(b"\n")
    assert prospective_outer.count(b"`") == 2
    assert prospective_caller.count(b"`") == 0
    assert prospective_outer.count(b"tools.mcp__node_repl__js_reset({})") == 1
    assert prospective_outer.count(b"tools.mcp__node_repl__js({") == 1
    assert prospective_outer.count(b"await tools.mcp__node_repl__") == 2
    assert prospective_caller.count(
        b'await import("file:///C:/Projects/Market%20Rotation%20Intelligence%20Engine/'
        b'scripts/phase3d_rule99_public_official_document_text_transport.mjs")'
    ) == 1
    assert prospective_caller.count(
        b"runRule99PublicOfficialDocumentTextTransport({"
    ) == 1
    assert prospective_caller.count(
        b"mrie.rule136.public-official-document-text.transport.invocation.v1"
    ) == 1
    for binding in (
        b'actionId:"aadcff4f2b126699a054f20d3573ef14"',
        b'attempt:"attempt-000001"',
        b'mode:"INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL"',
        b'planSha256:"A69AA2778899FF1B62DBAEEC157C521F4508AB11FA5FDECA6E4D73451E746C2E"',
    ):
        assert prospective_caller.count(binding) == 1


def test_rule170_focused_test_update_reconstructs_exact_rule169_preimage() -> None:
    reconstructed = _rule170_reconstructed_focused_test_preimage()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE170_TEST_PREIMAGE_IDENTITY


# RULE172_FOCUSED_TEST_UPDATE_START
RULE172_START = b"<!-- RULE172_STATUS_BLOCK_START -->"
RULE172_END = b"<!-- RULE172_STATUS_BLOCK_END -->"
RULE172_BLOCK_BYTES = 15_051
RULE172_BLOCK_SHA256 = "7CF4E9ECC4F7D80894185F4140D2597F714499FDD0C4D42F1D80C1B624A7F8A7"
RULE172_TIMELINE_PREFIX_BYTES = 2_287_938
RULE172_TIMELINE_PREFIX_SHA256 = (
    "8F3A57640BF2521FDCDE139F4E495D4AF3299D01F8D720BCB3B115221E83B188"
)
RULE172_CURRENT_DOCUMENT_IDENTITIES = {
    "README.md": (
        1_226_882,
        "FF9C82F9D0266204C53F2F8A5DEEE87B52E3D4092DBB057837C1678DD5409669",
    ),
    "docs/CURRENT_PHASE.md": (
        1_649_885,
        "27E16290A5EC71468A6C1040735E913C9343609C1DF3A6A62BB10567FBBEEB72",
    ),
    "docs/PROJECT_COMPLETION_PLAN.md": (
        1_202_314,
        "3EBC6D32BAD37B8D7D14AC692EE7AD4BE14339866B6BD65CA2C8F939A0638B15",
    ),
    "docs/PROJECT_MEMORY.md": (
        1_775_653,
        "2B5BC502F97F617AE81406CFA03670897E243DDF65F0B6DA4EB4ED0E87DA984A",
    ),
    "docs/ROADMAP.md": (
        1_210_281,
        "D2BC75DD7B2BABF62730EC6E4D68E2F434365CCC2F13670536032166391223F0",
    ),
    "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md": (
        1_542_638,
        "9CFFD76B261D6352873C06D58E593C3FC1AFAE4A32747FFE1413399B4A7C0F49",
    ),
    "docs/timeline/PROJECT_TIMELINE.md": (
        2_302_990,
        "BEBC0985A9A4CC972F339FD9495D0E0B2518D4E42AC7B37B7BFCA3933AE8ECA0",
    ),
}
RULE172_TEST_PREIMAGE_IDENTITY = (
    272_419,
    "5D0B5119A2100CD45A47CA71E59D44FF7DCCAB9BCDA6197595119DB890A5662D",
)
RULE171_ACTION_ROOT = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/actions/"
    "inert-official-document-text-rehearsal/"
    "aadcff4f2b126699a054f20d3573ef14/attempt-000001"
)
RULE167_ACTION_ROOT = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/actions/"
    "inert-official-document-text-rehearsal/"
    "e29a2e230529fe67164b63b7fcaa9d55/attempt-000001"
)
RULE171_STDOUT_IDENTITY = (
    0,
    "E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855",
)
RULE171_STDERR_IDENTITY = (
    21,
    "750DBE046F23044D9B9D453B57D98DE806064ACC6AF10E4FF0CCE7F8CA6EF9FD",
)
RULE171_TERMINAL_IDENTITY = (
    5_504,
    "5D6EA5740641B4F30AABBDD64E6D2B3922B1CFDD688EA7F7BEBE6449A2AAC7DE",
)
RULE167_TERMINAL_IDENTITY = (
    5_504,
    "E9E27E50C4D032F6F8C7230EBE3C2DACB242C01890AFD97FE5EE95448229CF8F",
)
RULE171_CALLER_PAYLOAD_IDENTITY = (
    939,
    "D8882B2CBDF04E8BD476E6D82FF71FEFC3118D298A79F046EC1E5629E721579A",
)
RULE171_CALLER_PAYLOAD = r"""{"kind":"TRANSPORT_RESULT","result":{"actionId":"aadcff4f2b126699a054f20d3573ef14","attempt":"attempt-000001","assurance":"UNAUTHENTICATED_ORCHESTRATION_ASSUMPTION / NOT_ACCEPTED_SUPERVISOR / NOT_INDEPENDENT_EVIDENCE_SOURCE","entryExitCode":4294901760,"mode":"INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL","stderrByteCount":21,"stderrSha256":"750DBE046F23044D9B9D453B57D98DE806064ACC6AF10E4FF0CCE7F8CA6EF9FD","stdoutByteCount":0,"stdoutSha256":"E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855","terminalByteCount":5504,"terminalPath":"C:\\Projects\\Market Rotation Intelligence Engine\\reports\\phase3d-rule99-public-official-document-text\\actions\\inert-official-document-text-rehearsal\\aadcff4f2b126699a054f20d3573ef14\\attempt-000001\\evidence\\terminal.json","terminalSha256":"5D6EA5740641B4F30AABBDD64E6D2B3922B1CFDD688EA7F7BEBE6449A2AAC7DE","terminalStatus":"REFUSED"},"schema":"mrie.rule170.node_repl_caller_result.v1"}""".encode(
    "ascii"
)

RULE172_ADAPTATION_ONE_OLD = (
    b"        current = _bytes(relative)\n"
    b"        raw = _remove_synchronized_status_block(current, 170)\n"
)
RULE172_ADAPTATION_ONE_NEW = (
    b"        current = _bytes(relative)\n"
    b"        rule170_current = _remove_synchronized_status_block(current, 172)\n"
    b"        raw = _remove_synchronized_status_block(rule170_current, 170)\n"
)
RULE172_ADAPTATION_TWO_OLD = (
    b"        for later_rule in "
    b"(170, 169, 168, 166, 165, 164, 162, 161):\n"
)
RULE172_ADAPTATION_TWO_NEW = (
    b"        for later_rule in "
    b"(172, 170, 169, 168, 166, 165, 164, 162, 161):\n"
)
RULE172_ADAPTATION_THREE_OLD = (
    b"        for later_rule in "
    b"(170, 169, 168, 166, 165):\n"
)
RULE172_ADAPTATION_THREE_NEW = (
    b"        for later_rule in "
    b"(172, 170, 169, 168, 166, 165):\n"
)
RULE172_ADAPTATION_FOUR_OLD = (
    b"        raw = _bytes(relative)\n"
    b"        assert _identity(relative) == "
    b"RULE170_CURRENT_DOCUMENT_IDENTITIES[relative]\n"
)
RULE172_ADAPTATION_FOUR_NEW = (
    b"        current = _bytes(relative)\n"
    b"        raw = _remove_synchronized_status_block(current, 172)\n"
    b"        assert (\n"
    b"            len(raw),\n"
    b"            hashlib.sha256(raw).hexdigest().upper(),\n"
    b"        ) == RULE170_CURRENT_DOCUMENT_IDENTITIES[relative]\n"
)
RULE172_ADAPTATION_FIVE_OLD = (
    b"    timeline = _bytes(timeline_relative)\n"
    b"    assert _identity(timeline_relative) == "
    b"RULE170_CURRENT_DOCUMENT_IDENTITIES[\n"
    b"        timeline_relative\n"
    b"    ]\n"
)
RULE172_ADAPTATION_FIVE_NEW = (
    b"    timeline_current = _bytes(timeline_relative)\n"
    b"    timeline = timeline_current[:RULE172_TIMELINE_PREFIX_BYTES]\n"
    b"    assert (\n"
    b"        len(timeline),\n"
    b"        hashlib.sha256(timeline).hexdigest().upper(),\n"
    b"    ) == RULE170_CURRENT_DOCUMENT_IDENTITIES[timeline_relative]\n"
)
RULE172_ADAPTATION_SIX_OLD = (
    b"    assert not action_root.exists()\n"
    b"    for key in action_bound_keys:\n"
    b'        assert current["action_id"] in current[key]\n'
    b"        assert not Path(current[key]).exists()\n"
)
RULE172_ADAPTATION_SIX_NEW = (
    b"    assert action_root.is_dir()\n"
    b"    for key in action_bound_keys:\n"
    b'        assert current["action_id"] in current[key]\n'
)
RULE172_ADAPTATION_SEVEN_OLD = (
    b'    raw = _bytes("tests/'
    b'test_phase3d_rule99_public_official_document_text.py")\n'
)
RULE172_ADAPTATION_SEVEN_NEW = (
    b"    raw = _rule172_reconstructed_"
    b"focused_test_preimage()\n"
)
RULE172_TEST_UPDATE_MARKER = b"\n\n# RULE172_FOCUSED_TEST_UPDATE_START\n"


def _rule172_reconstructed_focused_test_preimage() -> bytes:
    raw = _rule209_reconstructed_rule180_focused_test()
    replacements = (
        (RULE172_ADAPTATION_ONE_NEW, RULE172_ADAPTATION_ONE_OLD),
        (RULE172_ADAPTATION_TWO_NEW, RULE172_ADAPTATION_TWO_OLD),
        (RULE172_ADAPTATION_THREE_NEW, RULE172_ADAPTATION_THREE_OLD),
        (RULE172_ADAPTATION_FOUR_NEW, RULE172_ADAPTATION_FOUR_OLD),
        (RULE172_ADAPTATION_FIVE_NEW, RULE172_ADAPTATION_FIVE_OLD),
        (RULE172_ADAPTATION_SIX_NEW, RULE172_ADAPTATION_SIX_OLD),
        (RULE172_ADAPTATION_SEVEN_NEW, RULE172_ADAPTATION_SEVEN_OLD),
    )
    for current, predecessor in replacements:
        assert raw.count(current) == 1
        raw = raw.replace(current, predecessor, 1)
    assert raw.count(RULE172_TEST_UPDATE_MARKER) == 1
    return raw[: raw.index(RULE172_TEST_UPDATE_MARKER)]


def test_rule172_snapshot_reconstructs_rule170_and_owns_timeline_tail() -> None:
    blocks: list[bytes] = []
    for relative in DOCS_WITH_SYNCHRONIZED_BLOCK:
        current = _rule174_reconstructed_rule172_document(relative)
        assert (
            len(current),
            hashlib.sha256(current).hexdigest().upper(),
        ) == RULE172_CURRENT_DOCUMENT_IDENTITIES[relative]
        assert current.count(RULE172_START) == 1
        assert current.count(RULE172_END) == 1
        start = current.index(RULE172_START)
        marker_end = current.index(RULE172_END, start) + len(RULE172_END)
        assert current[marker_end : marker_end + 2] == b"\n\n"
        blocks.append(current[start : marker_end + 1])

        reconstructed = _remove_synchronized_status_block(current, 172)
        assert (
            len(reconstructed),
            hashlib.sha256(reconstructed).hexdigest().upper(),
        ) == RULE170_CURRENT_DOCUMENT_IDENTITIES[relative]

    timeline_relative = "docs/timeline/PROJECT_TIMELINE.md"
    timeline = _rule174_reconstructed_rule172_timeline()
    assert (
        len(timeline),
        hashlib.sha256(timeline).hexdigest().upper(),
    ) == RULE172_CURRENT_DOCUMENT_IDENTITIES[timeline_relative]
    prefix = timeline[:RULE172_TIMELINE_PREFIX_BYTES]
    assert (
        len(prefix),
        hashlib.sha256(prefix).hexdigest().upper(),
    ) == (
        RULE172_TIMELINE_PREFIX_BYTES,
        RULE172_TIMELINE_PREFIX_SHA256,
    )
    assert (
        len(prefix),
        hashlib.sha256(prefix).hexdigest().upper(),
    ) == RULE170_CURRENT_DOCUMENT_IDENTITIES[timeline_relative]
    timeline_rule172_start = RULE172_TIMELINE_PREFIX_BYTES + 1
    assert timeline[
        RULE172_TIMELINE_PREFIX_BYTES:timeline_rule172_start
    ] == b"\n"
    assert timeline.count(RULE172_START) == 1
    assert timeline.count(RULE172_END) == 1
    assert timeline.index(RULE172_START) == timeline_rule172_start
    timeline_block = timeline[timeline_rule172_start:]
    assert timeline_block.endswith(RULE172_END + b"\n")
    blocks.append(timeline_block)

    assert len(blocks) == 7
    assert all(block == blocks[0] for block in blocks[1:])
    block = blocks[0]
    assert (
        len(block),
        hashlib.sha256(block).hexdigest().upper(),
    ) == (RULE172_BLOCK_BYTES, RULE172_BLOCK_SHA256)
    block_text = block.decode("utf-8", errors="strict")
    for required in (
        "Accepted Rule 170 closure",
        "Rule 171 exact one-shot execution",
        "Rule 171 and Rule 167 terminals have the same 87 sorted keys",
        "No source correction is justified by this evidence.",
        "Rule 172 is exactly eight paths and no ninth",
        "PENDING_THREE_FRESH_ZERO_FINDING_REVIEWS",
        "PENDING_ROOT_CONTROLLED_FINAL_READBACK",
        "PENDING_RULE149_DELEGATED_ACCEPTANCE",
        "NOT_ACCEPTED / NOT_EFFECTIVE",
        "NO_FUTURE_CORRECTION_PLAN_ACTIONID_PROCESS_REHEARSAL_TIER1_RULE2_PHASE3_COMPLETION_OR_PHASE4_AUTHORITY",
    ):
        assert required in block_text
    for forbidden in (
        "RULE172_THREE_FRESH_REVIEWS_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3",
        "RULE172_FINAL_READBACK_CONFIRMED",
        "RULE172_ACCEPTED_UNDER_USER_DELEGATED_RULE149_PHASE3_AUTHORITY",
        "RULE172_DELEGATED_ACCEPTANCE_EFFECTIVE_COMPLETE_CLOSED",
        "Rule 172 is ACCEPTED / EFFECTIVE / COMPLETE / CLOSED",
    ):
        assert forbidden not in block_text


def test_rule171_closed_evidence_is_exact_canonical_and_permanent() -> None:
    assert RULE171_ACTION_ROOT.is_dir()
    assert sorted(path.name for path in RULE171_ACTION_ROOT.iterdir()) == [
        "capture",
        "evidence",
        "temp",
        "work",
    ]
    assert all(
        (RULE171_ACTION_ROOT / name).is_dir()
        for name in ("capture", "evidence", "temp", "work")
    )
    assert list((RULE171_ACTION_ROOT / "temp").iterdir()) == []
    assert list((RULE171_ACTION_ROOT / "work").iterdir()) == []
    assert sorted(
        path.name for path in (RULE171_ACTION_ROOT / "capture").iterdir()
    ) == ["stderr.bin", "stdout.bin"]
    assert sorted(
        path.name for path in (RULE171_ACTION_ROOT / "evidence").iterdir()
    ) == ["terminal.json"]

    stdout = (RULE171_ACTION_ROOT / "capture" / "stdout.bin").read_bytes()
    stderr = (RULE171_ACTION_ROOT / "capture" / "stderr.bin").read_bytes()
    terminal_raw = (
        RULE171_ACTION_ROOT / "evidence" / "terminal.json"
    ).read_bytes()
    assert (
        len(stdout),
        hashlib.sha256(stdout).hexdigest().upper(),
    ) == RULE171_STDOUT_IDENTITY
    assert (
        len(stderr),
        hashlib.sha256(stderr).hexdigest().upper(),
    ) == RULE171_STDERR_IDENTITY
    assert stderr == b"ENTRY_OUTCOME_MISSING"
    assert (
        len(terminal_raw),
        hashlib.sha256(terminal_raw).hexdigest().upper(),
    ) == RULE171_TERMINAL_IDENTITY

    plan = json.loads(RULE170_PLAN.read_text(encoding="ascii"))
    assert Path(plan["action_root"]) == RULE171_ACTION_ROOT
    assert Path(plan["stdout_capture_path"]) == (
        RULE171_ACTION_ROOT / "capture" / "stdout.bin"
    )
    assert Path(plan["stderr_capture_path"]) == (
        RULE171_ACTION_ROOT / "capture" / "stderr.bin"
    )
    assert Path(plan["terminal_path"]) == (
        RULE171_ACTION_ROOT / "evidence" / "terminal.json"
    )
    for key in (
        "stdout_capture_pending_path",
        "stderr_capture_pending_path",
        "terminal_pending_path",
        "intent_pending_path",
        "evidence_pending_path",
        "outcome_pending_path",
        "intent_path",
        "evidence_path",
        "outcome_path",
    ):
        assert not Path(plan[key]).exists()

    terminal = json.loads(terminal_raw.decode("ascii"))
    assert len(terminal) == 87
    assert list(terminal) == sorted(terminal)
    assert terminal_raw == (
        json.dumps(terminal, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
        .encode("ascii")
        + b"\n"
    )
    assert terminal["action_id"] == "aadcff4f2b126699a054f20d3573ef14"
    assert terminal["attempt"] == "attempt-000001"
    assert terminal["mode"] == "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL"
    assert terminal["status"] == "REFUSED"
    assert terminal["refusal_code"] == "ENTRY_OUTCOME_MISSING"
    assert terminal["entry_status"] == "ENTRY_OUTCOME_UNAVAILABLE"
    assert terminal["entry_exit_code"] == 0xFFFF0000
    assert terminal["cleanup_disposition"] == "CLEANUP_FAILURE"
    assert (
        terminal["outcome_validation_disposition"]
        == "OUTCOME_OR_ARTIFACT_VALIDATION_FAILED"
    )
    assert (
        terminal["candidate_disposition"]
        == "NO_CANDIDATE / REFUSED / NO_EVIDENCE_ACCEPTED"
    )
    assert (
        terminal["preoutcome_diagnostic_disposition"]
        == "NONEMPTY_UNCLASSIFIED_WITHHELD"
    )
    assert terminal["raw_child_capture_persisted"] is False
    assert terminal["raw_child_capture_identity_persisted"] is False
    assert terminal["authority_consumed"] is False
    assert (
        terminal["authority_disposition"]
        == "NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT"
    )
    assert terminal["plan_sha256"] == RULE170_PLAN_IDENTITY[1]
    assert terminal["entry_sha256"] == RULE174_ACCEPTED_SOURCE_IDENTITIES[
        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"
    ][1]
    assert terminal["transport_sha256"] == RULE174_ACCEPTED_SOURCE_IDENTITIES[
        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"
    ][1]
    assert terminal["fixture_sha256"] == FROZEN_IDENTITIES[
        "tests/fixtures/phase3d_rule99_public_official_document_text_inert_response.v1.json"
    ][1]
    assert terminal["stdout_byte_count"] == RULE171_STDOUT_IDENTITY[0]
    assert terminal["stdout_sha256"] == RULE171_STDOUT_IDENTITY[1]
    assert terminal["stderr_byte_count"] == RULE171_STDERR_IDENTITY[0]
    assert terminal["stderr_sha256"] == RULE171_STDERR_IDENTITY[1]

    assert (
        len(RULE171_CALLER_PAYLOAD),
        hashlib.sha256(RULE171_CALLER_PAYLOAD).hexdigest().upper(),
    ) == RULE171_CALLER_PAYLOAD_IDENTITY
    caller = json.loads(RULE171_CALLER_PAYLOAD.decode("ascii"))
    assert caller["kind"] == "TRANSPORT_RESULT"
    assert caller["schema"] == "mrie.rule170.node_repl_caller_result.v1"
    result = caller["result"]
    assert result["actionId"] == terminal["action_id"]
    assert result["attempt"] == terminal["attempt"]
    assert result["mode"] == terminal["mode"]
    assert result["entryExitCode"] == terminal["entry_exit_code"]
    assert result["stdoutByteCount"] == terminal["stdout_byte_count"]
    assert result["stdoutSha256"] == terminal["stdout_sha256"]
    assert result["stderrByteCount"] == terminal["stderr_byte_count"]
    assert result["stderrSha256"] == terminal["stderr_sha256"]
    assert result["terminalByteCount"] == RULE171_TERMINAL_IDENTITY[0]
    assert result["terminalSha256"] == RULE171_TERMINAL_IDENTITY[1]
    assert Path(result["terminalPath"]) == (
        RULE171_ACTION_ROOT / "evidence" / "terminal.json"
    )
    assert result["terminalStatus"] == terminal["status"]


def test_rule171_and_rule167_exact_six_field_delta_and_no_cause_claim() -> None:
    rule171_raw = (
        RULE171_ACTION_ROOT / "evidence" / "terminal.json"
    ).read_bytes()
    rule167_raw = (
        RULE167_ACTION_ROOT / "evidence" / "terminal.json"
    ).read_bytes()
    assert (
        len(rule171_raw),
        hashlib.sha256(rule171_raw).hexdigest().upper(),
    ) == RULE171_TERMINAL_IDENTITY
    assert (
        len(rule167_raw),
        hashlib.sha256(rule167_raw).hexdigest().upper(),
    ) == RULE167_TERMINAL_IDENTITY
    rule171 = json.loads(rule171_raw.decode("ascii"))
    rule167 = json.loads(rule167_raw.decode("ascii"))
    assert list(rule171) == sorted(rule171)
    assert list(rule167) == sorted(rule167)
    assert list(rule171) == list(rule167)
    assert len(rule171) == 87
    differing = {key for key in rule171 if rule171[key] != rule167[key]}
    assert differing == {
        "action_id",
        "entry_sha256",
        "plan_sha256",
        "stderr_path",
        "stdout_path",
        "transport_sha256",
    }
    assert sum(rule171[key] == rule167[key] for key in rule171) == 81
    block = _bytes("docs/CURRENT_PHASE.md")
    start = block.index(RULE172_START)
    end = block.index(RULE172_END, start) + len(RULE172_END)
    block_text = block[start:end].decode("utf-8", errors="strict")
    assert "No source correction is justified by this evidence." in block_text
    assert "It does not establish a unique\ncause" in block_text
    assert (
        "Rule 171 supplies no accepted rehearsal, Rule 2, Phase 3 advancement"
        in block_text
    )


def test_rule172_focused_test_update_reconstructs_exact_rule170_preimage() -> None:
    reconstructed = _rule172_reconstructed_focused_test_preimage()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE172_TEST_PREIMAGE_IDENTITY


# RULE174_FOCUSED_TEST_UPDATE_START


def test_rule174_inert_only_plan_successor_is_exact_and_live_v2_is_unchanged() -> None:
    entry = _text(ENTRY)
    transport = _text(TRANSPORT)
    entry_contract = _function_block(entry, "Get-MrieModeContract")
    transport_modes = _unique_span(
        transport,
        "const MODES = new Map([",
        "const INVOCATION_KEY = Symbol.for(",
    )
    for token in (
        "diagnosticEnabled: true",
        "terminalSchema: TERMINAL_SCHEMA_V3",
        "diagnosticEnabled: false",
        "terminalSchema: TERMINAL_SCHEMA_V2",
    ):
        assert transport_modes.count(token) == 1
    assert "diagnostic_enabled = $true" in entry_contract
    assert "terminal_schema = $TerminalSchemaV3" in entry_contract
    assert "diagnostic_enabled = $false" in entry_contract
    assert "terminal_schema = $TerminalSchemaV2" in entry_contract

    transport_plan = _function_block(transport, "validatePlan")
    entry_plan = _function_block(entry, "Assert-MriePlan")
    assert len(RULE170_PLAN_KEYS) == 66
    assert len(PLAN_KEYS) == 69
    assert len(RULE170_PATH_BINDING_KEYS) == 19
    assert len(PATH_BINDING_KEYS) == 21
    for key in PLAN_KEYS - RULE170_PLAN_KEYS:
        assert f'"{key}"' in transport_plan
        assert f"'{key}'" in entry_plan
    for leaf in ("raw-child-stderr.bin", "raw-child-stderr.bin.pending"):
        assert transport_plan.count(f'"{leaf}"') == 1
        assert entry_plan.count(f"'{leaf}'") == 1
    assert (
        "record.diagnostic_stderr_byte_limit !== "
        "MAX_PREOUTCOME_DIAGNOSTIC_STDERR_BYTES" in transport_plan
    )
    assert (
        "$Plan.diagnostic_stderr_byte_limit -ne $MaximumDiagnosticStderrBytes"
        in entry_plan
    )
    assert "record.terminal_schema !== config.terminalSchema" in transport_plan
    assert "$Plan.terminal_schema -cne $Contract.terminal_schema" in entry_plan

    runner = transport[
        transport.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    prespawn = _unique_span(
        runner,
        "const prespawnAbsentPlanKeys = [",
        "await createActionDirectories(paths, mode, actionId, attempt, prespawnDeadline)",
    )
    assert '"diagnostic_stderr_path"' in prespawn
    assert '"diagnostic_stderr_pending_path"' in prespawn
    assert "if (paths.diagnosticEnabled)" in prespawn
    assert prespawn.index("await proveAbsent(") < runner.index("SPAWN_IMMEDIATELY_BEFORE")


def test_rule174_sensitive_publisher_is_sync_create_once_and_cleans_every_readback() -> None:
    source = _text(TRANSPORT)
    publisher = _function_block(source, "publishSensitiveDiagnosticSync")
    reader = _function_block(source, "readSensitiveDiagnosticIdentitySync")
    closer = _function_block(source, "closeDescriptorSync")
    for block in (publisher, reader, closer):
        assert "await " not in block
    _ordered(
        publisher,
        'openSync(pending, "wx+")',
        "writeSync(descriptor, bytes, offset, bytes.length - offset, offset)",
        "offset += bytesWritten",
        "fsyncSync(descriptor)",
        "closeDescriptorSync(",
        "DIAGNOSTIC_STDERR_PENDING_READBACK",
        "linkSync(pending, final)",
        "lstatSync(pending, { bigint: true })",
        "lstatSync(final, { bigint: true })",
        "unlinkSync(pending)",
        "DIAGNOSTIC_STDERR_PENDING_POSTPUBLICATION",
        "DIAGNOSTIC_STDERR_FINAL_READBACK",
        "finalIdentity.nlink !== 1n",
    )
    assert publisher.count("proveAbsentSync(pending") == 2
    assert publisher.count("proveAbsentSync(final") == 1
    assert "Buffer.from(bytes" not in publisher
    assert "rawStderr: stderrResult.bytes" in source
    assert "rawStderr: stdoutResult.bytes" not in source
    _ordered(
        reader,
        'assertDirectExistingSync(candidate, "sensitiveFile", deadlineAt, label)',
        "bytes = Buffer.alloc(byteCount)",
        "readSync(descriptor, bytes, offset, bytes.length - offset, offset)",
        "extra = Buffer.alloc(1)",
        "readSync(descriptor, extra, 0, 1, offset)",
        "upperSha256(bytes, deadlineAt, label)",
        "closeDescriptorSync(descriptor, deadlineAt, label, primary)",
        "overwriteMutableBufferAndVerify(bytes)",
        "overwriteMutableBufferAndVerify(extra)",
        "bytes = null",
        "extra = null",
    )
    assert "metadata.nlink > 2n" in reader
    assert "nlink: metadata.nlink" in reader
    direct = _function_block(source, "assertDirectExistingSync")
    assert 'kind === "sensitiveFile"' in direct
    assert "leaf.nlink !== 1 && leaf.nlink !== 2" in direct
    for operation in (
        "DIAGNOSTIC_STDERR_CREATE",
        "DIAGNOSTIC_STDERR_WRITE",
        "DIAGNOSTIC_STDERR_FSYNC",
        "DIAGNOSTIC_STDERR_LINK",
        "DIAGNOSTIC_STDERR_UNLINK_PENDING",
    ):
        assert operation in publisher
    assert "unlinkSync(final" not in publisher
    assert "renameSync" not in publisher
    assert "writeFileSync" not in publisher


def test_rule174_inventory_has_exact_seven_states_and_conservative_priority() -> None:
    source = _text(TRANSPORT)
    state_region = _unique_span(
        source,
        "const DIAGNOSTIC_STORAGE_STATES = Object.freeze([",
        "const TEXT_REPRESENTATION",
    )
    assert set(re.findall(r'"([A-Z0-9_]+)"', state_region)) == DIAGNOSTIC_STORAGE_STATES
    assert len(DIAGNOSTIC_STORAGE_STATES) == 7
    inventory = _function_block(source, "inventorySensitiveDiagnosticSync")
    _ordered(
        inventory,
        "final.presenceFailure ?? pending.presenceFailure",
        "!final.presenceProved || !pending.presenceProved",
        '"LOCATION_OR_ABSENCE_UNPROVED_FAILURE_MATERIAL"',
        "if (final.exists && pending.exists)",
        "final.exists && final.identity === null",
        '"FINAL_IDENTITY_UNPROVED_FAILURE_MATERIAL"',
        "pending.exists && pending.identity === null",
        '"PENDING_IDENTITY_UNPROVED_FAILURE_MATERIAL"',
        "if (final.exists)",
        "publicationSucceeded &&",
        "!pending.exists &&",
        "final.identity.nlink === 1n",
        '"FINAL_EXACT_DIAGNOSTIC"',
        '"FINAL_EXACT_FAILURE_MATERIAL"',
        "if (pending.exists)",
        '"PENDING_EXACT_FAILURE_MATERIAL"',
        '"ABSENCE_PROVED_NO_RAW_LEAF"',
    )
    both = _unique_span(
        inventory,
        "if (final.exists && pending.exists)",
        "if (final.exists)",
    )
    for token in (
        '"LOCATION_OR_ABSENCE_UNPROVED_FAILURE_MATERIAL"',
        '"UNPROVED"',
        '"DIAGNOSTIC_STDERR_MULTIPLE_DURABLE_PATHS_UNREPRESENTABLE"',
    ):
        assert token in both
    assert '"DIAGNOSTIC_STDERR_FINAL_SECOND_LINK_LOCATION_UNPROVED"' in inventory
    assert '"DIAGNOSTIC_STDERR_PENDING_SECOND_LINK_LOCATION_UNPROVED"' in inventory
    polarity = _function_block(source, "diagnosticInventoryRecord")
    assert 'const absenceProved = storageState === "ABSENCE_PROVED_NO_RAW_LEAF"' in polarity
    assert "identityPersisted: exactIdentity" in polarity
    assert "persisted: !absenceProved" in polarity
    caller_terminal = _function_block(source, "validateCallerTerminalRecord")
    for sentinel in ('"UNPROVED"', '"NOT_APPLICABLE"'):
        assert sentinel in caller_terminal
    caller_inventory = _function_block(source, "validateCallerDiagnosticInventorySync")
    for token in (
        'assertDirectExistingSync(normalized, "sensitiveFile", deadlineAt, label)',
        'storageState === "FINAL_EXACT_FAILURE_MATERIAL"',
        "final.nlink !== 1n",
        "final.size !== record.diagnostic_stderr_byte_count",
        'storageState === "FINAL_IDENTITY_UNPROVED_FAILURE_MATERIAL"',
        'storageState === "PENDING_EXACT_FAILURE_MATERIAL"',
        'storageState === "PENDING_IDENTITY_UNPROVED_FAILURE_MATERIAL"',
        "pending.nlink !== 1n",
        "pending.size !== record.diagnostic_stderr_byte_count",
    ):
        assert token in caller_inventory


def test_rule174_raw_retention_exception_is_narrow_synchronous_and_cleanup_first() -> None:
    source = _text(TRANSPORT)
    runner = source[
        source.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    retention = _unique_span(
        runner,
        "let provisionalPreOutcomeDiagnostic = unavailableProvisionalPreOutcomeDiagnostic()",
        "let postChildFailure = null",
    )
    assert "await " not in retention
    _ordered(
        retention,
        "const rule173DiagnosticCandidate = Boolean(",
        "binding.diagnosticEnabled &&",
        "lifecycleFailure === null &&",
        "provisionalPreOutcomeDiagnostic.hostCaptureLifecycleProved &&",
        'provisionalPreOutcomeDiagnostic.stdoutShape === "EMPTY"',
        'provisionalPreOutcomeDiagnostic.stderrShape === "ELIGIBLE_1_TO_32768"',
        '"NONEMPTY_UNCLASSIFIED_WITHHELD"',
        "Buffer.isBuffer(stderrResult?.bytes)",
        "attemptRule173DiagnosticSync({",
        "rawStderr: stderrResult.bytes",
        "rawCaptureOverwrite = zeroRawCaptures(stdoutResult, stderrResult)",
        "stdoutResult = null",
        "stderrResult = null",
        "captureSettlement = null",
        "capturePromises = null",
        "captureConsumers = null",
    )
    attempt = _function_block(source, "attemptRule173DiagnosticSync")
    for exact_absence in (
        "RULE173_INTENT_FINAL_ABSENT",
        "RULE173_INTENT_PENDING_ABSENT",
        "RULE173_EVIDENCE_FINAL_ABSENT",
        "RULE173_EVIDENCE_PENDING_ABSENT",
        "RULE173_OUTCOME_FINAL_ABSENT",
        "RULE173_OUTCOME_PENDING_ABSENT",
        "RULE173_DIAGNOSTIC_FINAL_IMMEDIATE_PREPUBLICATION",
        "RULE173_DIAGNOSTIC_PENDING_IMMEDIATE_PREPUBLICATION",
    ):
        assert exact_absence in attempt
    assert "await " not in attempt
    assert retention.count("attemptRule173DiagnosticSync({") == 1
    assert runner.count("spawn(POWERSHELL_HOST, argumentsVector, {") == 1
    assert runner.count("invocationGuard.consume()") == 1
    assert "attempt-000002" not in source


def test_rule174_terminal_v3_and_direct_caller_readback_are_exact() -> None:
    source = _text(TRANSPORT)
    terminal = _function_block(source, "buildTerminalRecord")
    for key in TERMINAL_KEYS - TERMINAL_V2_KEYS:
        assert f"{key}:" in terminal
    assert "schema: binding.terminalSchema" in terminal
    assert "RULE173_DIAGNOSTIC_ASSURANCE" in terminal
    assert (
        "SENSITIVE_LOCAL_DIAGNOSTIC / UNTRUSTED_CHILD_STDERR / NOT_CAUSAL_PROOF / "
        in source
    )
    caller_terminal = _function_block(source, "validateCallerTerminalRecord")
    assert "const expectedKeyCount = binding.diagnosticEnabled ? 91 : 87" in caller_terminal
    for binding in (
        "record.action_id !== binding.actionId",
        "record.attempt !== binding.attempt",
        "record.diagnostic_stderr_path !== diagnostic.path",
        "record.diagnostic_stderr_byte_count !== diagnostic.size",
        "record.diagnostic_stderr_sha256 !== diagnostic.sha256",
        "record.raw_child_capture_persisted !== diagnostic.persisted",
        "record.raw_child_capture_identity_persisted !== diagnostic.identityPersisted",
    ):
        assert binding in caller_terminal
    caller_inventory = _function_block(source, "validateCallerDiagnosticInventorySync")
    _ordered(
        caller_inventory,
        'storageState === "FINAL_EXACT_DIAGNOSTIC"',
        "CALLER_RULE173_DIAGNOSTIC_PENDING_ABSENT",
        "readSensitiveDiagnosticIdentitySync(",
        "CALLER_RULE173_DIAGNOSTIC_FINAL_READBACK",
        "identity.nlink !== 1n",
        'storageState === "ABSENCE_PROVED_NO_RAW_LEAF"',
    )
    runner = source[
        source.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    _ordered(
        runner,
        "terminalIdentity = await publishCreateOnceBytes(",
        "const callerTerminalIdentity = await readBoundedFile(",
        "validateCallerTerminalRecord(",
        "validateCallerDiagnosticInventorySync(",
        'throw refuse("ACTION_RESULT_UNAVAILABLE")',
        "return Object.freeze({",
    )
    final_return = runner[runner.rindex("return Object.freeze({") :]
    for forbidden in (
        "diagnosticStderrPath",
        "diagnosticStderrByteCount",
        "diagnosticStderrSha256",
        "diagnosticStderrStorageState",
        "rawChildStderr",
    ):
        assert forbidden not in final_return


# RULE176_FOCUSED_TEST_UPDATE_START
RULE176_REJECTED_RULE174_FOCUSED_TEST_IDENTITY = (
    306_680,
    "3E59E23DF56189EBDCF0B410F045227496D2484D10C5C2CFDEE8F3531626E881",
)
RULE176_TEST_UPDATE_MARKER = b"\n\n# RULE176_FOCUSED_TEST_UPDATE_START\n"
RULE176_DOCSTRING_CURRENT = b'"""Static-only Rule 176 contract tests.\n'
RULE176_DOCSTRING_PREDECESSOR = b'"""Static-only Rule 174 contract tests.\n'
RULE176_GOVERNANCE_CURRENT = (
    b'CURRENT_GOVERNANCE_IDENTITIES = {\n'
    b'    "AGENTS.md": (208_412, "1A9110F6215A2F0528BB9EE062BC4989AF2D66521FC7C641EFF22FAD755D9E6E"),\n'
    b'    "docs/OPERATING_MODEL.md": (\n'
    b'        193_270,\n'
    b'        "F55B4FF08B8482A6CD1D4AC20B75CFFDB1EBFB08E052F52EEB2C24E967E3A753",\n'
    b'    ),\n'
    b'    "docs/adr/0011-content-hash-evidence-invariant-and-tiered-authority.md": (\n'
    b'        242_765,\n'
    b'        "FD2B838548C91205F5D2295BA98C8F450819F973D5E0E82483D87D63BE281FB2",\n'
    b'    ),\n'
    b'}\n'
)
RULE176_GOVERNANCE_PREDECESSOR = (
    b'CURRENT_GOVERNANCE_IDENTITIES = {\n'
    b'    "AGENTS.md": (205_465, "D8D9545BDAE43354C9CF987FF524F1FCFB64741FDF1825E65127C93FEAE8C36E"),\n'
    b'    "docs/OPERATING_MODEL.md": (\n'
    b'        190_323,\n'
    b'        "23F3A264660E1DE33FE84D7257781A6EBB79813D7C1C67BDBB858A4400938E75",\n'
    b'    ),\n'
    b'    "docs/adr/0011-content-hash-evidence-invariant-and-tiered-authority.md": (\n'
    b'        239_818,\n'
    b'        "8A0F488894706C9F58BA9495E3DDEA80DF923A785E80A86C77384A48C0234434",\n'
    b'    ),\n'
    b'}\n'
)

RULE174_FOCUSED_TEST_PREIMAGE_IDENTITY = (
    290_658,
    "5C27A647817FDEC910C6DD407CCE1B5796D63DF056FE2A59BCD29ADC7C19F84F",
)
RULE174_FOCUSED_TEST_PREFIX_IDENTITY = (
    294_318,
    "434E874250132284496E2D2B234B573D8EDAB367776CA60CC229D7D3F07075F4",
)
RULE174_TEST_UPDATE_MARKER = b"\n\n# RULE174_FOCUSED_TEST_UPDATE_START\n"


def _rule176_reconstructed_rule174_focused_test() -> bytes:
    raw = _rule209_reconstructed_rule180_focused_test()
    replacements = (
        (RULE176_DOCSTRING_CURRENT, RULE176_DOCSTRING_PREDECESSOR),
        (RULE176_GOVERNANCE_CURRENT, RULE176_GOVERNANCE_PREDECESSOR),
    )
    for current, predecessor in replacements:
        assert raw.count(current) == 1
        raw = raw.replace(current, predecessor, 1)
    assert raw.count(RULE176_TEST_UPDATE_MARKER) == 1
    reconstructed = raw[: raw.index(RULE176_TEST_UPDATE_MARKER)]
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE176_REJECTED_RULE174_FOCUSED_TEST_IDENTITY
    return reconstructed


def _rule174_reconstructed_rule172_document(relative: str) -> bytes:
    raw = _bytes(relative)
    for later_rule in (180, 179, 177, 176, 175, 174, 173):
        raw = _remove_synchronized_status_block(raw, later_rule)

    assert raw.count(RULE172_START) == 1
    rule172_start = raw.index(RULE172_START)
    assert raw[rule172_start - 3 : rule172_start] == b"\n\n\n"
    raw = raw[: rule172_start - 1] + raw[rule172_start:]

    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE172_CURRENT_DOCUMENT_IDENTITIES[relative]
    return raw


def _rule174_reconstructed_rule172_timeline() -> bytes:
    relative = "docs/timeline/PROJECT_TIMELINE.md"
    expected = RULE172_CURRENT_DOCUMENT_IDENTITIES[relative]
    current = _bytes(relative)
    assert len(current) > expected[0]
    reconstructed = current[: expected[0]]
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == expected
    return reconstructed


RULE174_TEST_INVERSE_EDITS = (
    (0, 1, b'"""Static-only Rule 169 contract tests.\n'),
    (76, 78, b'        101_055,\n        "FAD0A509CD8843ADB616732EF3F392A48D6B9A907C3B6C7D3F8657D2728981F1",\n'),
    (80, 82, b'        115_348,\n        "67C43331041056576C0881876C735F00938677496CE20BAAEA3F57A2B5759155",\n'),
    (163, 164, b'    "AGENTS.md": (194_113, "9D022FFFAC24E5EA142789DAF83D36B43E986222CB5A0D21F9E6EF901B289573"),\n'),
    (165, 167, b'        178_970,\n        "22AB9A24C46DC938B9179A57D1D2BE36B051B4F1FD33A84D25166751BD26C10D",\n'),
    (169, 171, b'        228_464,\n        "539009FF1C151E542F9A10EFCA6AD7DB91E38F7D478A994C92ECCEDCA082F465",\n'),
    (185, 186, b"PLAN_KEYS = {\n"),
    (253, 258, b""),
    (259, 260, b"PATH_BINDING_KEYS = (\n"),
    (279, 283, b""),
    (463, 464, b"TERMINAL_KEYS = TERMINAL_V1_KEYS | {\n"),
    (470, 485, b""),
    (506, 507, b""),
    (510, 512, b""),
    (772, 772, b'        "Terminal": "mrie.rule99.public_official_document_text.terminal.v2",\n'),
    (778, 778, b'        "Terminal": "TERMINAL_SCHEMA",\n'),
    (784, 784, b'        "Terminal": "terminal_schema",\n'),
    (790, 797, b""),
    (802, 803, b""),
    (901, 906, b"    assert len(plan_keys) == len(PLAN_KEYS)\n    assert set(plan_keys) == PLAN_KEYS\n"),
    (915, 919, b"    assert len(expected_path_keys) == len(PATH_BINDING_KEYS)\n    assert set(expected_path_keys) == set(PATH_BINDING_KEYS)\n"),
    (926, 932, b"    assert len(collision_keys) == len(PATH_BINDING_KEYS)\n    assert set(collision_keys) == set(PATH_BINDING_KEYS)\n"),
    (1405, 1406, b"    for v2_only in TERMINAL_KEYS - TERMINAL_V1_KEYS:\n"),
    (1660, 1662, b""),
    (1665, 1669, b"    assert len(plan_keys) == len(PLAN_KEYS)\n    assert set(plan_keys) == PLAN_KEYS\n"),
    (1670, 1674, b"    assert set(binding_keys) == set(PATH_BINDING_KEYS)\n    assert len(binding_keys) == len(PATH_BINDING_KEYS)\n"),
    (1687, 1689, b""),
    (1704, 1705, b""),
    (4804, 4808, b'        "const chunk = Buffer.from(chunkValue)",\n'),
    (4822, 4831, b""),
    (4886, 4888, b""),
    (4914, 4914, b'        "createHash(",\n        ".digest(",\n'),
    (5132, 5136, b""),
    (5189, 5190, b'        "const failure = lifecycleFailure ?? rawOverwriteFailure ?? postChildFailure ?? outcomeFailure ??",\n'),
    (5197, 5199, b'        r"const failure = lifecycleFailure \\?\\? rawOverwriteFailure \\?\\? postChildFailure \\?\\? "\n        r"outcomeFailure \\?\\?(.*?)refuse\\(",\n'),
    (5212, 5214, b'    assert "raw_child_capture_identity_persisted: false" in terminal_builder\n    assert "raw_child_capture_persisted: false" in terminal_builder\n'),
    (5220, 5224, b'    for forbidden_plan_member in (\n        "preoutcome_diagnostic",\n        "raw_child_capture",\n        "diagnostic_path",\n        "diagnostic_pending_path",\n'),
    (5225, 5226, b"        assert forbidden_plan_member not in validate_plan\n"),
    (5231, 5234, b""),
    (5557, 5561, b"    assert terminal_keys == TERMINAL_KEYS\n"),
    (5564, 5566, b'    assert "validateTerminal" not in source\n'),
    (5590, 5591, b'        "preoutcome_diagnostic_assurance: PREOUTCOME_DIAGNOSTIC_ASSURANCE",\n'),
    (5594, 5595, b'        "raw_child_capture_identity_persisted: false",\n'),
    (5596, 5597, b'        "raw_child_capture_persisted: false",\n'),
    (5672, 5675, b""),
    (5849, 5850, b"        raw = _bytes(relative)\n"),
    (5938, 5939, b"        raw = _bytes(relative)\n"),
    (6028, 6029, b"        current = _bytes(relative)\n"),
    (6329, 6330, b"        current = _bytes(relative)\n"),
    (6438, 6439, b"    assert set(current) == PLAN_KEYS\n"),
    (6455, 6463, b'    assert _identity(\n        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"\n    ) == (current["entry_byte_count"], current["entry_sha256"])\n    assert _identity(\n        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"\n    ) == (current["transport_byte_count"], current["transport_sha256"])\n'),
    (6859, 6860, b"        current = _bytes(relative)\n"),
    (6878, 6879, b"    timeline = _bytes(timeline_relative)\n"),
)


def _rule174_reconstructed_focused_test_preimage() -> bytes:
    raw = _rule176_reconstructed_rule174_focused_test()
    assert raw.count(RULE174_TEST_UPDATE_MARKER) == 1
    prefix = raw[: raw.index(RULE174_TEST_UPDATE_MARKER)]
    assert (
        len(prefix),
        hashlib.sha256(prefix).hexdigest().upper(),
    ) == RULE174_FOCUSED_TEST_PREFIX_IDENTITY

    lines = prefix.splitlines(keepends=True)
    assert len(lines) == 7_124
    for start, stop, replacement in reversed(RULE174_TEST_INVERSE_EDITS):
        lines[start:stop] = replacement.splitlines(keepends=True)

    reconstructed = b"".join(lines)
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE174_FOCUSED_TEST_PREIMAGE_IDENTITY
    return reconstructed


def test_rule176_reconstructs_rejected_rule174_focused_test_exactly() -> None:
    reconstructed = _rule176_reconstructed_rule174_focused_test()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE176_REJECTED_RULE174_FOCUSED_TEST_IDENTITY


def test_rule174_focused_test_update_reconstructs_exact_rule172_preimage() -> None:
    reconstructed = _rule174_reconstructed_focused_test_preimage()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE174_FOCUSED_TEST_PREIMAGE_IDENTITY


def test_rule176_node_fs_import_and_sync_authority_are_exact() -> None:
    source = _text(TRANSPORT)
    all_imports = tuple(
        re.findall(
            r'(?ms)^import\s+(?:\{.*?\}|[^;\n]+)\s+from\s+"([^"]+)";$',
            source,
        )
    )
    assert all_imports == (
        "node:buffer",
        "node:child_process",
        "node:crypto",
        "node:fs",
        "node:fs/promises",
        "node:os",
        "node:path",
        "node:perf_hooks",
        "node:timers",
        "node:url",
    )

    imports = re.findall(
        r'(?ms)^import \{\n((?:  [A-Za-z][A-Za-z0-9]*,\n)+)\} from "node:fs";$',
        source,
    )
    assert len(imports) == 1
    assert source.count('from "node:fs";') == 1
    assert tuple(
        re.findall(r"(?m)^  ([A-Za-z][A-Za-z0-9]*),$", imports[0])
    ) == (
        "closeSync",
        "fstatSync",
        "fsyncSync",
        "linkSync",
        "lstatSync",
        "openSync",
        "readSync",
        "realpathSync",
        "unlinkSync",
        "writeSync",
    )

    publisher = _function_block(source, "publishSensitiveDiagnosticSync")
    outside_publisher = source.replace(publisher, "", 1)

    def call_pattern(name: str) -> str:
        return rf"(?<![A-Za-z0-9_$]){re.escape(name)}\s*\("

    assert len(re.findall(call_pattern("linkSync"), source)) == 1
    assert len(re.findall(call_pattern("unlinkSync"), source)) == 1
    assert len(re.findall(call_pattern("linkSync"), publisher)) == 1
    assert len(re.findall(call_pattern("unlinkSync"), publisher)) == 1
    assert re.search(call_pattern("linkSync"), outside_publisher) is None
    assert re.search(call_pattern("unlinkSync"), outside_publisher) is None
    assert publisher.count("linkSync(pending, final)") == 1
    assert publisher.count("unlinkSync(pending)") == 1
    assert "unlinkSync(final" not in source


RULE176_START = b"<!-- RULE176_STATUS_BLOCK_START -->"
RULE176_END = b"<!-- RULE176_STATUS_BLOCK_END -->"
RULE176_BLOCK_IDENTITY = (
    11_948,
    "33C877D8B0219B53113322132B9C47170685186D2F82BA55E2C71902A375D723",
)
RULE176_TIMELINE_PREFIX_IDENTITY = (
    2_342_976,
    "D538B2B1D38DF73C44823E2D9CE59C6D85E44A4E9E25C4220C59FEEF969AA550",
)
RULE176_DOCUMENT_PREIMAGE_IDENTITIES = {
    "README.md": (
        1_266_869,
        "B036B5B3EFA29FFF71183A59DF6A0B41CFFB4D3F0F1C3A35D4582C0434C7CD93",
    ),
    "docs/CURRENT_PHASE.md": (
        1_689_872,
        "3DA2D4AB208401A4EFB26002AA97E8ED4A92F1A48C037838621B8034E465E7B1",
    ),
    "docs/PROJECT_COMPLETION_PLAN.md": (
        1_242_301,
        "F268A526CE217092DB6B2D961359216042F19B25B61FA2E0E39A4B040BF53F1B",
    ),
    "docs/PROJECT_MEMORY.md": (
        1_815_640,
        "0B7134D2D20F5877582E71E9CD61F8A8BAF0C75D47D51712485F16A16A263564",
    ),
    "docs/ROADMAP.md": (
        1_250_268,
        "A8DAF9253E241D444ED842AE43535C33DE79D9686F0B1758299D9BD914928636",
    ),
    "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md": (
        1_582_625,
        "3D820CD1F99A1AF430580267A3555B397A5BBEF4F5B48124381008623B86AD8E",
    ),
    "docs/timeline/PROJECT_TIMELINE.md": RULE176_TIMELINE_PREFIX_IDENTITY,
}
RULE176_CURRENT_DOCUMENT_IDENTITIES = {
    "README.md": (
        1_278_818,
        "C102C5E6B5744857A2AF88225C29E393898761BE49AD5DF5B97844F597B6B393",
    ),
    "docs/CURRENT_PHASE.md": (
        1_701_821,
        "14FF84BBE713BAA8E02DBE2E9C35FB7059C4F50B891C35F17DA7C1280648C36F",
    ),
    "docs/PROJECT_COMPLETION_PLAN.md": (
        1_254_250,
        "7DB00F8252F2D14833AC03211DF7A878FBFA476911D656665F13A0924D5FD2C3",
    ),
    "docs/PROJECT_MEMORY.md": (
        1_827_589,
        "56CB05D6C75A364B2576DA4DEC14A0EA18ED4253B4A4A38EAF71B73FF9B45380",
    ),
    "docs/ROADMAP.md": (
        1_262_217,
        "D1A3E433DCC6A987C9088F1E54428C75057F541B8C06F640E33D5EA2CCCEF8D2",
    ),
    "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md": (
        1_594_574,
        "8561FB66490D6AEDB264968D8E70F9ECF28EC744B6BA0D2B3727F942338D60AC",
    ),
    "docs/timeline/PROJECT_TIMELINE.md": (
        2_354_925,
        "6DC1899151E98C0424E06C6EB9856A2CB7D263383735E096D41EE24DDA599C04",
    ),
}


def _status_block_with_trailing_lf(raw: bytes, rule: int) -> bytes:
    start_marker = f"<!-- RULE{rule}_STATUS_BLOCK_START -->".encode("ascii")
    end_marker = f"<!-- RULE{rule}_STATUS_BLOCK_END -->".encode("ascii")
    assert raw.count(start_marker) == 1
    assert raw.count(end_marker) == 1
    start = raw.index(start_marker)
    marker_end = raw.index(end_marker, start) + len(end_marker)
    assert raw[marker_end : marker_end + 1] == b"\n"
    return raw[start : marker_end + 1]


def test_rule176_snapshot_reconstructs_all_document_preimages_exactly() -> None:
    blocks: list[bytes] = []
    historical: dict[int, list[bytes]] = {174: [], 175: []}
    for relative in DOCS_WITH_SYNCHRONIZED_BLOCK:
        current = _rule177_reconstructed_rule176_document(relative)
        assert (
            len(current),
            hashlib.sha256(current).hexdigest().upper(),
        ) == RULE176_CURRENT_DOCUMENT_IDENTITIES[relative]
        assert current.index(RULE176_START) < current.index(
            b"<!-- RULE175_STATUS_BLOCK_START -->"
        )
        blocks.append(_status_block_with_trailing_lf(current, 176))
        historical[174].append(_status_block_with_trailing_lf(current, 174))
        historical[175].append(_status_block_with_trailing_lf(current, 175))
        reconstructed = _remove_synchronized_status_block(current, 176)
        assert (
            len(reconstructed),
            hashlib.sha256(reconstructed).hexdigest().upper(),
        ) == RULE176_DOCUMENT_PREIMAGE_IDENTITIES[relative]

    timeline_relative = "docs/timeline/PROJECT_TIMELINE.md"
    timeline = _rule177_reconstructed_rule176_timeline()
    assert (
        len(timeline),
        hashlib.sha256(timeline).hexdigest().upper(),
    ) == RULE176_CURRENT_DOCUMENT_IDENTITIES[timeline_relative]
    prefix_bytes, prefix_sha256 = RULE176_TIMELINE_PREFIX_IDENTITY
    prefix = timeline[:prefix_bytes]
    assert (
        len(prefix),
        hashlib.sha256(prefix).hexdigest().upper(),
    ) == (prefix_bytes, prefix_sha256)
    assert timeline[prefix_bytes : prefix_bytes + 1] == b"\n"
    timeline_block = timeline[prefix_bytes + 1 :]
    assert timeline_block == _status_block_with_trailing_lf(timeline, 176)
    blocks.append(timeline_block)
    historical[174].append(_status_block_with_trailing_lf(timeline, 174))
    historical[175].append(_status_block_with_trailing_lf(timeline, 175))

    assert len(blocks) == 7
    assert all(block == blocks[0] for block in blocks[1:])
    assert (
        len(blocks[0]),
        hashlib.sha256(blocks[0]).hexdigest().upper(),
    ) == RULE176_BLOCK_IDENTITY
    for rule, expected in (
        (
            174,
            (
                13_141,
                "3D60D089C3D23312476D8F59AB1E4EA2926A51D4D314B6CFF4B633683649C8F3",
            ),
        ),
        (
            175,
            (
                9_005,
                "91971C33864C5438B5E1335017910CCC6D2F75E99CFA859158FACED638DE704B",
            ),
        ),
    ):
        assert len(historical[rule]) == 7
        assert all(block == historical[rule][0] for block in historical[rule][1:])
        assert (
            len(historical[rule][0]),
            hashlib.sha256(historical[rule][0]).hexdigest().upper(),
        ) == expected

    block_text = blocks[0].decode("utf-8", errors="strict")
    for required in (
        "Rule 175 is therefore DIRECTLY ACCEPTED / EFFECTIVE",
        "REJECT / ONE_P1 / TWO_P2 / ZERO_P3",
        "permanently REJECTED / NOT ACCEPTED /\nNOT EFFECTIVE",
        "Rule 176 is exactly eight paths and no ninth",
        "complete 54-operation Rule 174 inverse, comprising 53 exact",
        "PENDING_THREE_FRESH_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3_REVIEWS",
        "PENDING_ROOT_CONTROLLED_FINAL_READBACK",
        "PENDING_RULE149_DELEGATED_ACCEPTANCE",
        "NO_PLAN_ACTIONID_ATTEMPT_RESET_PROCESS_DIAGNOSTIC_READ_CORRECTION_RUN_RETRY_RULE2_TIER1_PHASE3_CLOSURE_OR_PHASE4_AUTHORITY",
    ):
        assert required in block_text
    for forbidden in (
        "RULE176_THREE_FRESH_REVIEWS_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3",
        "RULE176_FINAL_READBACK_CONFIRMED",
        "RULE176_ACCEPTED_UNDER_USER_DELEGATED_RULE149_PHASE3_AUTHORITY",
        "Rule 176 is ACCEPTED / EFFECTIVE / COMPLETE / CLOSED",
    ):
        assert forbidden not in block_text


# RULE177_FOCUSED_TEST_UPDATE_START
RULE177_ACCEPTED_RULE176_FOCUSED_TEST_IDENTITY = (
    324_227,
    "2AE06355FE8904783DF20FA3D4F06058F205D17A03F4DBB25E0889D18FD80118",
)
RULE177_TEST_UPDATE_MARKER = b"\n\n# RULE177_FOCUSED_TEST_UPDATE_START\n"
RULE177_DOCSTRING_CURRENT = b'"""Static-only Rule 177 contract tests.\n'
RULE177_DOCSTRING_PREDECESSOR = b'"""Static-only Rule 176 contract tests.\n'
RULE177_LATER_RULES_CURRENT = b"    for later_rule in (177, 176, 175, 174, 173):\n"
RULE177_LATER_RULES_PREDECESSOR = b"    for later_rule in (176, 175, 174, 173):\n"
RULE177_RULE176_DOCUMENT_CURRENT = (
    b"        current = _rule177_reconstructed_rule176_document(relative)\n"
)
RULE177_RULE176_DOCUMENT_PREDECESSOR = b"        current = _bytes(relative)\n"
RULE177_RULE176_TIMELINE_CURRENT = (
    b"    timeline = _rule177_reconstructed_rule176_timeline()\n"
)
RULE177_RULE176_TIMELINE_PREDECESSOR = b"    timeline = _bytes(timeline_relative)\n"

RULE177_START = b"<!-- RULE177_STATUS_BLOCK_START -->"
RULE177_END = b"<!-- RULE177_STATUS_BLOCK_END -->"
RULE177_BLOCK_IDENTITY = (
    34_215,
    "5B4A5A13028B0B597C1029EFA86346FDAD51D65E6106799E8C09F9EC9522C3E5",
)
RULE177_TIMELINE_PREFIX_IDENTITY = (
    2_354_925,
    "6DC1899151E98C0424E06C6EB9856A2CB7D263383735E096D41EE24DDA599C04",
)
RULE177_CURRENT_DOCUMENT_IDENTITIES = {
    "README.md": (
        1_313_034,
        "0E4218610BCA6128E466888D8B3F4CA1729D5CBEAC173D54BB35679E84917D52",
    ),
    "docs/CURRENT_PHASE.md": (
        1_736_037,
        "69CDC9CC0CF2B1AF7FDFE306F53887D6EB668A2BB4FBA1A915480A0B0281E917",
    ),
    "docs/PROJECT_COMPLETION_PLAN.md": (
        1_288_466,
        "58D3CEAA519C387ECBB3EC8E5328ADBDA0EF30AC3A3434158DAD16FC39D734F4",
    ),
    "docs/PROJECT_MEMORY.md": (
        1_861_805,
        "5154E9ECC66F37F9505B53080F92334347188E6EF954F6918663C31971B9E3FB",
    ),
    "docs/ROADMAP.md": (
        1_296_433,
        "7FBBE1E06CE08BCC51B824193F974A8652C9E95B6C4317B32969179B317C8B9F",
    ),
    "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md": (
        1_628_790,
        "FFFF197F91DBB0CCAF017BEBC0E344135392985E11D140690514C50EF1361E99",
    ),
    "docs/timeline/PROJECT_TIMELINE.md": (
        2_389_141,
        "A5314CC385B3F104FAB25B2BF9C5EA92C70A451697976E3BB94955A2131513F3",
    ),
}

RULE177_PLAN = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/plans/"
    "inert-official-document-text-rehearsal/"
    "f1763d9a4b2c4e08a7516d0c9e2b483f/attempt-000001/action-plan.json"
)
RULE177_PLAN_IDENTITY = (
    8_150,
    "46A68D30AC5D69A02B6326D06053624A50EBC77330F34A3B8AC7C20DE6F0445E",
)
RULE178_ACTION_ROOT = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/actions/"
    "inert-official-document-text-rehearsal/"
    "f1763d9a4b2c4e08a7516d0c9e2b483f/attempt-000001"
)
RULE178_OUTER_IDENTITY = (
    16_626,
    "49838216918B6D10504B9CF244A717C6EF54AAEECAA2382DFF6AF7C47B312547",
)
RULE178_CALLER_IDENTITY = (
    10_585,
    "6254CE766717BFC7CDF81841683B355CF9DAD1DC8D4CDEA6E974B783AD533788",
)
RULE177_ADDED_PLAN_KEYS = {
    "diagnostic_stderr_byte_limit",
    "diagnostic_stderr_path",
    "diagnostic_stderr_pending_path",
}
RULE177_CHANGED_PLAN_KEYS = {
    "action_id",
    "action_root",
    "capture_root",
    "entry_byte_count",
    "entry_sha256",
    "evidence_path",
    "evidence_pending_path",
    "intent_path",
    "intent_pending_path",
    "outcome_path",
    "outcome_pending_path",
    "plan_path",
    "stderr_capture_path",
    "stderr_capture_pending_path",
    "stdout_capture_path",
    "stdout_capture_pending_path",
    "temp_root",
    "terminal_path",
    "terminal_pending_path",
    "terminal_schema",
    "transport_byte_count",
    "transport_sha256",
    "work_root",
}
RULE177_PATH_KEYS = (
    "action_root",
    "capture_root",
    "diagnostic_stderr_path",
    "diagnostic_stderr_pending_path",
    "entry_path",
    "evidence_path",
    "evidence_pending_path",
    "intent_path",
    "intent_pending_path",
    "outcome_path",
    "outcome_pending_path",
    "plan_path",
    "stderr_capture_path",
    "stderr_capture_pending_path",
    "stdout_capture_path",
    "stdout_capture_pending_path",
    "temp_root",
    "terminal_path",
    "terminal_pending_path",
    "transport_path",
    "work_root",
)
RULE177_SCOPE = set(DOCS_WITH_SYNCHRONIZED_BLOCK) | {
    "docs/timeline/PROJECT_TIMELINE.md",
    "tests/test_phase3d_rule99_public_official_document_text.py",
    (
        "reports/phase3d-rule99-public-official-document-text/plans/"
        "inert-official-document-text-rehearsal/"
        "f1763d9a4b2c4e08a7516d0c9e2b483f/attempt-000001/action-plan.json"
    ),
}


def _rule177_reconstructed_rule176_document(relative: str) -> bytes:
    current = _rule179_reconstructed_rule177_document(relative)
    assert (
        len(current),
        hashlib.sha256(current).hexdigest().upper(),
    ) == RULE177_CURRENT_DOCUMENT_IDENTITIES[relative]
    reconstructed = _remove_synchronized_status_block(current, 177)
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE176_CURRENT_DOCUMENT_IDENTITIES[relative]
    return reconstructed


def _rule177_reconstructed_rule176_timeline() -> bytes:
    relative = "docs/timeline/PROJECT_TIMELINE.md"
    current = _rule179_reconstructed_rule177_timeline()
    assert (
        len(current),
        hashlib.sha256(current).hexdigest().upper(),
    ) == RULE177_CURRENT_DOCUMENT_IDENTITIES[relative]
    prefix_bytes, prefix_sha256 = RULE177_TIMELINE_PREFIX_IDENTITY
    reconstructed = current[:prefix_bytes]
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == (prefix_bytes, prefix_sha256)
    assert (prefix_bytes, prefix_sha256) == RULE176_CURRENT_DOCUMENT_IDENTITIES[relative]
    return reconstructed


def _rule177_reconstructed_rule176_focused_test() -> bytes:
    raw = _rule179_reconstructed_rule177_focused_test()
    replacements = (
        (RULE177_DOCSTRING_CURRENT, RULE177_DOCSTRING_PREDECESSOR),
        (RULE177_LATER_RULES_CURRENT, RULE177_LATER_RULES_PREDECESSOR),
        (RULE177_RULE176_DOCUMENT_CURRENT, RULE177_RULE176_DOCUMENT_PREDECESSOR),
        (RULE177_RULE176_TIMELINE_CURRENT, RULE177_RULE176_TIMELINE_PREDECESSOR),
    )
    for current, predecessor in replacements:
        assert raw.count(current) == 1
        raw = raw.replace(current, predecessor, 1)
    assert raw.count(RULE177_TEST_UPDATE_MARKER) == 1
    reconstructed = raw[: raw.index(RULE177_TEST_UPDATE_MARKER)]
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE177_ACCEPTED_RULE176_FOCUSED_TEST_IDENTITY
    return reconstructed


def _rule177_outer_source(raw: bytes, rule: int) -> bytes:
    block = _status_block_with_trailing_lf(raw, rule)
    start_marker = b"~~~javascript\n"
    end_marker = b"\n~~~"
    assert block.count(start_marker) == 1
    start = block.index(start_marker) + len(start_marker)
    assert block.count(end_marker, start) == 1
    return block[start : block.index(end_marker, start)]


def _rule177_embedded_caller(outer: bytes) -> bytes:
    start_marker = b"  code: String.raw`"
    end_marker = b"`,\n  timeout_ms:"
    assert outer.count(start_marker) == 1
    start = outer.index(start_marker) + len(start_marker)
    assert outer.count(end_marker, start) == 1
    return outer[start : outer.index(end_marker, start)]


def test_rule177_focused_test_reconstructs_accepted_rule176_exactly() -> None:
    reconstructed = _rule177_reconstructed_rule176_focused_test()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE177_ACCEPTED_RULE176_FOCUSED_TEST_IDENTITY


def test_rule177_plan_is_exact_canonical_rule170_successor() -> None:
    current_raw = RULE177_PLAN.read_bytes()
    predecessor_raw = RULE170_PLAN.read_bytes()
    assert (
        len(current_raw),
        hashlib.sha256(current_raw).hexdigest().upper(),
    ) == RULE177_PLAN_IDENTITY
    assert (
        len(predecessor_raw),
        hashlib.sha256(predecessor_raw).hexdigest().upper(),
    ) == RULE170_PLAN_IDENTITY
    assert current_raw.isascii()
    assert not current_raw.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in current_raw
    assert b"\x00" not in current_raw
    assert current_raw.endswith(b"\n")
    assert not current_raw.endswith(b"\n\n")
    assert current_raw.count(b"\n") == 1

    current = json.loads(current_raw.decode("ascii"))
    predecessor = json.loads(predecessor_raw.decode("ascii"))
    assert current_raw == (
        json.dumps(current, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
        .encode("ascii")
        + b"\n"
    )
    assert len(current) == 69
    assert list(current) == sorted(current)
    assert set(current) == set(predecessor) | RULE177_ADDED_PLAN_KEYS
    added = set(current) - set(predecessor)
    removed = set(predecessor) - set(current)
    changed = {
        key for key in predecessor if current[key] != predecessor[key]
    }
    unchanged = {
        key for key in predecessor if current[key] == predecessor[key]
    }
    assert added == RULE177_ADDED_PLAN_KEYS
    assert removed == set()
    assert changed == RULE177_CHANGED_PLAN_KEYS
    assert len(changed) == 23
    assert len(unchanged) == 43

    assert current["action_id"] == "f1763d9a4b2c4e08a7516d0c9e2b483f"
    assert current["attempt"] == "attempt-000001"
    assert current["mode"] == "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL"
    assert current["schema"] == "mrie.rule99.public_official_document_text.inert_plan.v1"
    assert current["terminal_schema"] == (
        "mrie.rule99.public_official_document_text.terminal.v3"
    )
    assert predecessor["terminal_schema"] == (
        "mrie.rule99.public_official_document_text.terminal.v2"
    )
    assert current["diagnostic_stderr_byte_limit"] == 32_768
    assert current["diagnostic_stderr_path"] == str(
        RULE178_ACTION_ROOT / "evidence" / "raw-child-stderr.bin"
    )
    assert current["diagnostic_stderr_pending_path"] == str(
        RULE178_ACTION_ROOT / "evidence" / "raw-child-stderr.bin.pending"
    )
    assert (current["entry_byte_count"], current["entry_sha256"]) == (
        102_263,
        "39901F9781610037355BC0AC210110ACC00B3496779456D07A15EEF884971604",
    )
    assert (current["transport_byte_count"], current["transport_sha256"]) == (
        150_288,
        "B74DD905032B44B347056D2A1D8148377C2F3CCECD3BDEC062CFAF0BEF603F12",
    )
    assert (current["fixture_byte_count"], current["fixture_sha256"]) == (
        352,
        "D5779BBD8DCF043D05F7B99BAD23503E435FF1738DAB91466AACE8D207DC80D1",
    )
    for relative, plan_identity in (
        (
            "scripts/phase3d_rule99_public_official_document_text_entry.ps1",
            (current["entry_byte_count"], current["entry_sha256"]),
        ),
        (
            "scripts/phase3d_rule99_public_official_document_text_transport.mjs",
            (current["transport_byte_count"], current["transport_sha256"]),
        ),
    ):
        historical = _rule209_reconstructed_rule174_source(relative)
        assert (
            len(historical),
            hashlib.sha256(historical).hexdigest().upper(),
        ) == plan_identity
    assert _identity(
        "tests/fixtures/phase3d_rule99_public_official_document_text_inert_response.v1.json"
    ) == (current["fixture_byte_count"], current["fixture_sha256"])

    path_values = [current[key] for key in RULE177_PATH_KEYS]
    assert len(RULE177_PATH_KEYS) == 21
    assert len(path_values) == 21
    assert len({value.casefold() for value in path_values}) == 21
    assert current["fixture_path"].casefold() not in {
        value.casefold() for value in path_values
    }
    assert RULE178_ACTION_ROOT.is_dir()
    assert sorted(path.name for path in RULE177_PLAN.parent.iterdir()) == [
        "action-plan.json"
    ]


def test_rule178_prospective_caller_is_exact_rule170_derivation() -> None:
    raw = _bytes("docs/CURRENT_PHASE.md")
    predecessor_outer = _rule177_outer_source(raw, 170)
    prospective_outer = _rule177_outer_source(raw, 177)
    assert (
        len(predecessor_outer),
        hashlib.sha256(predecessor_outer).hexdigest().upper(),
    ) == RULE171_OUTER_IDENTITY
    assert (
        len(prospective_outer),
        hashlib.sha256(prospective_outer).hexdigest().upper(),
    ) == RULE178_OUTER_IDENTITY

    assert predecessor_outer.count(b"rule170") == 59
    assert predecessor_outer.count(b"RULE170") == 7
    assert predecessor_outer.count(b"Rule 170") == 1
    assert predecessor_outer.count(b"aadcff4f2b126699a054f20d3573ef14") == 2
    assert predecessor_outer.count(
        b"A69AA2778899FF1B62DBAEEC157C521F4508AB11FA5FDECA6E4D73451E746C2E"
    ) == 1
    derived = (
        predecessor_outer.replace(b"rule170", b"rule177")
        .replace(b"RULE170", b"RULE177")
        .replace(b"Rule 170", b"Rule 177")
        .replace(
            b"aadcff4f2b126699a054f20d3573ef14",
            b"f1763d9a4b2c4e08a7516d0c9e2b483f",
        )
        .replace(
            b"A69AA2778899FF1B62DBAEEC157C521F4508AB11FA5FDECA6E4D73451E746C2E",
            b"46A68D30AC5D69A02B6326D06053624A50EBC77330F34A3B8AC7C20DE6F0445E",
        )
    )
    insertions = (
        (
            b'"CONNECTOR_OPERATION","ENTRY_PATH"',
            b'"CONNECTOR_OPERATION","DIAGNOSTIC_STDERR_PATH",'
            b'"DIAGNOSTIC_STDERR_PENDING_PATH","ENTRY_PATH"',
        ),
        (
            b'"BODY_BYTE_LIMIT","ENTRY_PUBLICATION_DEADLINE_SECONDS"',
            b'"BODY_BYTE_LIMIT","DIAGNOSTIC_STDERR_BYTE_LIMIT",'
            b'"ENTRY_PUBLICATION_DEADLINE_SECONDS"',
        ),
        (
            b'"CAPTURE_ROOT","ENTRY_PATH"',
            b'"CAPTURE_ROOT","DIAGNOSTIC_STDERR_PATH",'
            b'"DIAGNOSTIC_STDERR_PENDING_PATH","ENTRY_PATH"',
        ),
        (
            b'"PLAN_CONNECTOR_SCHEMA_OR_RETRY_MISMATCH",'
            b'"CONNECTOR_ARGUMENTS_NOT_OBJECT"',
            b'"PLAN_CONNECTOR_SCHEMA_OR_RETRY_MISMATCH",'
            b'"PLAN_DIAGNOSTIC_STDERR_LIMIT_MISMATCH",'
            b'"CONNECTOR_ARGUMENTS_NOT_OBJECT"',
        ),
        (
            b"const categorizeCode=(value,origin)=>{if(value===",
            b'const categorizeCode=(value,origin)=>{if(value==="ACTION_RESULT_UNAVAILABLE")'
            b'return "TRANSPORT_ACTION_RESULT_UNAVAILABLE";if(value===',
        ),
        (
            b'  "CALLER_MODULE_IMPORT_FAILED",\n'
            b'  "TRANSPORT_INVOCATION_GUARD_REFUSED",',
            b'  "CALLER_MODULE_IMPORT_FAILED",\n'
            b'  "TRANSPORT_ACTION_RESULT_UNAVAILABLE",\n'
            b'  "TRANSPORT_INVOCATION_GUARD_REFUSED",',
        ),
    )
    for predecessor, successor in insertions:
        assert derived.count(predecessor) == 1
        derived = derived.replace(predecessor, successor, 1)
    assert prospective_outer == derived

    predecessor_caller = _rule177_embedded_caller(predecessor_outer)
    prospective_caller = _rule177_embedded_caller(prospective_outer)
    assert (
        len(predecessor_caller),
        hashlib.sha256(predecessor_caller).hexdigest().upper(),
    ) == RULE171_CALLER_IDENTITY
    assert (
        len(prospective_caller),
        hashlib.sha256(prospective_caller).hexdigest().upper(),
    ) == RULE178_CALLER_IDENTITY
    for source in (prospective_outer, prospective_caller):
        assert source.isascii()
        assert b"\r" not in source
        assert b"\xe2\x80\xa8" not in source
        assert b"\xe2\x80\xa9" not in source
        assert b"${" not in source
        assert not source.endswith(b"\n")
    assert prospective_outer.count(b"`") == 2
    assert prospective_caller.count(b"`") == 0
    assert prospective_outer.count(b"tools.mcp__node_repl__js_reset({})") == 1
    assert prospective_outer.count(b"tools.mcp__node_repl__js({") == 1
    assert prospective_caller.count(
        b'await import("file:///C:/Projects/Market%20Rotation%20Intelligence%20Engine/'
        b'scripts/phase3d_rule99_public_official_document_text_transport.mjs")'
    ) == 1
    assert prospective_caller.count(
        b"runRule99PublicOfficialDocumentTextTransport({"
    ) == 1
    assert prospective_caller.count(
        b'if(value==="ACTION_RESULT_UNAVAILABLE")return '
        b'"TRANSPORT_ACTION_RESULT_UNAVAILABLE";'
    ) == 1
    assert prospective_outer.count(
        b'  "TRANSPORT_ACTION_RESULT_UNAVAILABLE",\n'
    ) == 1
    assert b"diagnostic_stderr_" not in prospective_caller
    for binding in (
        b'actionId:"f1763d9a4b2c4e08a7516d0c9e2b483f"',
        b'attempt:"attempt-000001"',
        b'mode:"INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL"',
        b'planSha256:"46A68D30AC5D69A02B6326D06053624A50EBC77330F34A3B8AC7C20DE6F0445E"',
    ):
        assert prospective_caller.count(binding) == 1
    for stale in (b"rule170", b"RULE170", b"Rule 170"):
        assert stale not in prospective_outer


def test_rule177_snapshot_reconstructs_all_preimages_and_scope_exactly() -> None:
    assert len(RULE177_SCOPE) == 9
    assert set(DOCS_WITH_SYNCHRONIZED_BLOCK) < RULE177_SCOPE
    assert "AGENTS.md" not in RULE177_SCOPE
    assert "docs/OPERATING_MODEL.md" not in RULE177_SCOPE
    assert (
        "docs/adr/0011-content-hash-evidence-invariant-and-tiered-authority.md"
        not in RULE177_SCOPE
    )
    assert "scripts/phase3d_rule99_public_official_document_text_entry.ps1" not in RULE177_SCOPE
    assert "scripts/phase3d_rule99_public_official_document_text_transport.mjs" not in RULE177_SCOPE

    blocks: list[bytes] = []
    historical: dict[int, list[bytes]] = {174: [], 175: [], 176: []}
    for relative in DOCS_WITH_SYNCHRONIZED_BLOCK:
        current = _rule179_reconstructed_rule177_document(relative)
        assert (
            len(current),
            hashlib.sha256(current).hexdigest().upper(),
        ) == RULE177_CURRENT_DOCUMENT_IDENTITIES[relative]
        assert current.index(RULE177_START) < current.index(RULE176_START)
        blocks.append(_status_block_with_trailing_lf(current, 177))
        for rule in historical:
            historical[rule].append(_status_block_with_trailing_lf(current, rule))
        reconstructed = _remove_synchronized_status_block(current, 177)
        assert (
            len(reconstructed),
            hashlib.sha256(reconstructed).hexdigest().upper(),
        ) == RULE176_CURRENT_DOCUMENT_IDENTITIES[relative]

    timeline_relative = "docs/timeline/PROJECT_TIMELINE.md"
    timeline = _rule179_reconstructed_rule177_timeline()
    assert (
        len(timeline),
        hashlib.sha256(timeline).hexdigest().upper(),
    ) == RULE177_CURRENT_DOCUMENT_IDENTITIES[timeline_relative]
    prefix_bytes, prefix_sha256 = RULE177_TIMELINE_PREFIX_IDENTITY
    prefix = timeline[:prefix_bytes]
    assert (
        len(prefix),
        hashlib.sha256(prefix).hexdigest().upper(),
    ) == (prefix_bytes, prefix_sha256)
    assert (prefix_bytes, prefix_sha256) == RULE176_CURRENT_DOCUMENT_IDENTITIES[
        timeline_relative
    ]
    assert timeline[prefix_bytes : prefix_bytes + 1] == b"\n"
    timeline_block = timeline[prefix_bytes + 1 :]
    assert timeline_block == _status_block_with_trailing_lf(timeline, 177)
    blocks.append(timeline_block)
    for rule in historical:
        historical[rule].append(_status_block_with_trailing_lf(timeline, rule))

    assert len(blocks) == 7
    assert all(block == blocks[0] for block in blocks[1:])
    assert (
        len(blocks[0]),
        hashlib.sha256(blocks[0]).hexdigest().upper(),
    ) == RULE177_BLOCK_IDENTITY
    for rule, expected in (
        (176, RULE176_BLOCK_IDENTITY),
        (
            175,
            (
                9_005,
                "91971C33864C5438B5E1335017910CCC6D2F75E99CFA859158FACED638DE704B",
            ),
        ),
        (
            174,
            (
                13_141,
                "3D60D089C3D23312476D8F59AB1E4EA2926A51D4D314B6CFF4B633683649C8F3",
            ),
        ),
    ):
        assert len(historical[rule]) == 7
        assert all(
            block == historical[rule][0] for block in historical[rule][1:]
        )
        assert (
            len(historical[rule][0]),
            hashlib.sha256(historical[rule][0]).hexdigest().upper(),
        ) == expected

    block_text = blocks[0].decode("utf-8", errors="strict")
    for required in (
        "ACCEPTED_UNDER_USER_DELEGATED_RULE149_PHASE3_AUTHORITY / EFFECTIVE / COMPLETE /",
        "Rule 171 remains permanently closed",
        "RULE174_PERMANENTLY_REJECTED_NOT_ACCEPTED_NOT_EFFECTIVE",
        "RULE173_DIRECT_USER_ACCEPTANCE_EFFECTIVE",
        "Rule 177 is exactly nine paths and no tenth",
        "RULE177_PLAN_8150_BYTES_46A68D30AC5D69A02B6326D06053624A50EBC77330F34A3B8AC7C20DE6F0445E",
        "RULE178_PROSPECTIVE_OUTER_SOURCE_16626_BYTES_49838216918B6D10504B9CF244A717C6EF54AAEECAA2382DFF6AF7C47B312547",
        "RULE178_PROSPECTIVE_EMBEDDED_CALLER_10585_BYTES_6254CE766717BFC7CDF81841683B355CF9DAD1DC8D4CDEA6E974B783AD533788",
        "PENDING_THREE_FRESH_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3_REVIEWS",
        "PENDING_ROOT_CONTROLLED_FINAL_READBACK",
        "PENDING_RULE149_DELEGATED_ACCEPTANCE",
        "NO_RESET_IMPORT_RUNNER_PROCESS_DIAGNOSTIC_READ_CORRECTION_RUN_RETRY_RULE2_TIER1_PHASE3_CLOSURE_OR_PHASE4_AUTHORITY",
    ):
        assert required in block_text
    for forbidden in (
        "RULE177_THREE_FRESH_REVIEWS_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3",
        "RULE177_FINAL_READBACK_CONFIRMED",
        "RULE177_ACCEPTED_UNDER_USER_DELEGATED_RULE149_PHASE3_AUTHORITY",
        "RULE178_ACTION_AUTHORITY_CONSUMED",
        "Rule 177 is ACCEPTED / EFFECTIVE / COMPLETE / CLOSED",
    ):
        assert forbidden not in block_text


def test_rule177_untouched_boundaries_remain_exact() -> None:
    for relative, expected in CURRENT_GOVERNANCE_IDENTITIES.items():
        current = _rule180_reconstructed_rule179_governance(relative)
        assert (len(current), hashlib.sha256(current).hexdigest().upper()) == expected
    for relative in RULE174_ACCEPTED_SOURCE_IDENTITIES:
        assert _identity(relative) == FROZEN_IDENTITIES[relative]
    assert _identity(
        "tests/fixtures/phase3d_rule99_public_official_document_text_inert_response.v1.json"
    ) == (
        352,
        "D5779BBD8DCF043D05F7B99BAD23503E435FF1738DAB91466AACE8D207DC80D1",
    )


# RULE179_FOCUSED_TEST_UPDATE_START
RULE179_ACCEPTED_RULE177_FOCUSED_TEST_IDENTITY = (
    347_178,
    "11C7F55618A465BE5DE2864611D11A2AB8F9B8997D166C41D9BBDFE60BFB82F0",
)
RULE179_TEST_UPDATE_MARKER = b"\n\n# RULE179_FOCUSED_TEST_UPDATE_START\n"
RULE179_DOCSTRING_CURRENT = b'"""Static-only Rule 179 contract tests.\n'
RULE179_DOCSTRING_PREDECESSOR = b'"""Static-only Rule 177 contract tests.\n'
RULE179_LATER_RULES_CURRENT = (
    b"    for later_rule in (179, 177, 176, 175, 174, 173):\n"
)
RULE179_LATER_RULES_PREDECESSOR = (
    b"    for later_rule in (177, 176, 175, 174, 173):\n"
)
RULE179_RULE177_HELPER_DOCUMENT_CURRENT = (
    b"def _rule177_reconstructed_rule176_document(relative: str) -> bytes:\n"
    b"    current = _rule179_reconstructed_rule177_document(relative)\n"
)
RULE179_RULE177_HELPER_DOCUMENT_PREDECESSOR = (
    b"def _rule177_reconstructed_rule176_document(relative: str) -> bytes:\n"
    b"    current = _bytes(relative)\n"
)
RULE179_RULE177_HELPER_TIMELINE_CURRENT = (
    b"def _rule177_reconstructed_rule176_timeline() -> bytes:\n"
    b'    relative = "docs/timeline/PROJECT_TIMELINE.md"\n'
    b"    current = _rule179_reconstructed_rule177_timeline()\n"
)
RULE179_RULE177_HELPER_TIMELINE_PREDECESSOR = (
    b"def _rule177_reconstructed_rule176_timeline() -> bytes:\n"
    b'    relative = "docs/timeline/PROJECT_TIMELINE.md"\n'
    b"    current = _bytes(relative)\n"
)
RULE179_RULE177_HELPER_FOCUSED_TEST_CURRENT = (
    b"def _rule177_reconstructed_rule176_focused_test() -> bytes:\n"
    b"    raw = _rule179_reconstructed_rule177_focused_test()\n"
)
RULE179_RULE177_HELPER_FOCUSED_TEST_PREDECESSOR = (
    b"def _rule177_reconstructed_rule176_focused_test() -> bytes:\n"
    b'    raw = _bytes("tests/test_phase3d_rule99_public_official_document_text.py")\n'
)
RULE179_RULE177_PLAN_CURRENT = (
    b'    assert current["fixture_path"].casefold() not in {\n'
    b"        value.casefold() for value in path_values\n"
    b"    }\n"
    b"    assert RULE178_ACTION_ROOT.is_dir()\n"
    b"    assert sorted(path.name for path in RULE177_PLAN.parent.iterdir()) == [\n"
)
RULE179_RULE177_PLAN_PREDECESSOR = (
    b'    assert current["fixture_path"].casefold() not in {\n'
    b"        value.casefold() for value in path_values\n"
    b"    }\n"
    b"    assert not RULE178_ACTION_ROOT.exists()\n"
    b'    for child in ("capture", "evidence", "temp", "work"):\n'
    b"        assert not (RULE178_ACTION_ROOT / child).exists()\n"
    b"    for key in (\n"
    b'        "diagnostic_stderr_path",\n'
    b'        "diagnostic_stderr_pending_path",\n'
    b'        "evidence_path",\n'
    b'        "evidence_pending_path",\n'
    b'        "intent_path",\n'
    b'        "intent_pending_path",\n'
    b'        "outcome_path",\n'
    b'        "outcome_pending_path",\n'
    b'        "stderr_capture_path",\n'
    b'        "stderr_capture_pending_path",\n'
    b'        "stdout_capture_path",\n'
    b'        "stdout_capture_pending_path",\n'
    b'        "terminal_path",\n'
    b'        "terminal_pending_path",\n'
    b"    ):\n"
    b"        assert not Path(current[key]).exists()\n"
    b"    assert sorted(path.name for path in RULE177_PLAN.parent.iterdir()) == [\n"
)
RULE179_RULE177_SNAPSHOT_DOCUMENT_CURRENT = (
    b"    historical: dict[int, list[bytes]] = {174: [], 175: [], 176: []}\n"
    b"    for relative in DOCS_WITH_SYNCHRONIZED_BLOCK:\n"
    b"        current = _rule179_reconstructed_rule177_document(relative)\n"
)
RULE179_RULE177_SNAPSHOT_DOCUMENT_PREDECESSOR = (
    b"    historical: dict[int, list[bytes]] = {174: [], 175: [], 176: []}\n"
    b"    for relative in DOCS_WITH_SYNCHRONIZED_BLOCK:\n"
    b"        current = _bytes(relative)\n"
)
RULE179_RULE177_SNAPSHOT_TIMELINE_CURRENT = (
    b'    timeline_relative = "docs/timeline/PROJECT_TIMELINE.md"\n'
    b"    timeline = _rule179_reconstructed_rule177_timeline()\n"
)
RULE179_RULE177_SNAPSHOT_TIMELINE_PREDECESSOR = (
    b'    timeline_relative = "docs/timeline/PROJECT_TIMELINE.md"\n'
    b"    timeline = _bytes(timeline_relative)\n"
)

RULE179_START = b"<!-- RULE179_STATUS_BLOCK_START -->"
RULE179_END = b"<!-- RULE179_STATUS_BLOCK_END -->"
RULE179_BLOCK_IDENTITY = (
    19_221,
    "9928023290E5746C6A1547F2BC46AFE90EA91C5D0F7B8960D1009062306AC560",
)
RULE179_TIMELINE_PREFIX_IDENTITY = (
    2_389_141,
    "A5314CC385B3F104FAB25B2BF9C5EA92C70A451697976E3BB94955A2131513F3",
)
RULE179_CURRENT_DOCUMENT_IDENTITIES = {
    "README.md": (
        1_332_256,
        "94762657C7D9C8B8C4BF1E012B5C12F4A1E0506717E34E717AB47D9EF8A2837D",
    ),
    "docs/CURRENT_PHASE.md": (
        1_755_259,
        "91A81158BB58DCA61AC07C1331CDB8DADE578123103E4836FFEF6B2C9AFA0E4D",
    ),
    "docs/PROJECT_COMPLETION_PLAN.md": (
        1_307_688,
        "9FA355733007724A121CBAC03EDD08EDFE8F524136B0BD6CC10D6416D5AC8501",
    ),
    "docs/PROJECT_MEMORY.md": (
        1_881_027,
        "FD437BCCC21F34C8B936308A6EEB0187FDC6C05E72EFE75159B737A58AF4F257",
    ),
    "docs/ROADMAP.md": (
        1_315_655,
        "49CA4D110E9819422287A070568978BC4FB1E610E87CE0E033615A862024522D",
    ),
    "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md": (
        1_648_012,
        "78DDA7DE50388EB5A56378064D9110772C4FC513E97C4E1A73208D75E49F7E0F",
    ),
    "docs/timeline/PROJECT_TIMELINE.md": (
        2_408_363,
        "74A84F66A8C4F1792B49C0CBDA3D3A4EFFB2C4A81E5A0D20370C8F3BF2A35784",
    ),
}

RULE178_CALLER_PAYLOAD_IDENTITY = (
    939,
    "FABA5F52A9878FF88F5A210F586E2BC77869AE7BFC30608B068D7A74A816A214",
)
RULE178_CALLER_PAYLOAD = rb'{"kind":"TRANSPORT_RESULT","result":{"actionId":"f1763d9a4b2c4e08a7516d0c9e2b483f","attempt":"attempt-000001","assurance":"UNAUTHENTICATED_ORCHESTRATION_ASSUMPTION / NOT_ACCEPTED_SUPERVISOR / NOT_INDEPENDENT_EVIDENCE_SOURCE","entryExitCode":4294901760,"mode":"INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL","stderrByteCount":21,"stderrSha256":"750DBE046F23044D9B9D453B57D98DE806064ACC6AF10E4FF0CCE7F8CA6EF9FD","stdoutByteCount":0,"stdoutSha256":"E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855","terminalByteCount":5975,"terminalPath":"C:\\Projects\\Market Rotation Intelligence Engine\\reports\\phase3d-rule99-public-official-document-text\\actions\\inert-official-document-text-rehearsal\\f1763d9a4b2c4e08a7516d0c9e2b483f\\attempt-000001\\evidence\\terminal.json","terminalSha256":"EA2EAC4DDB687F5840050655EAAC360EA9C8BF0D454F53F0117E3EC75134AAC2","terminalStatus":"REFUSED"},"schema":"mrie.rule177.node_repl_caller_result.v1"}'

RULE178_ACTION_ROOT = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/actions/"
    "inert-official-document-text-rehearsal/"
    "f1763d9a4b2c4e08a7516d0c9e2b483f/attempt-000001"
)
RULE178_TERMINAL = RULE178_ACTION_ROOT / "evidence" / "terminal.json"
RULE178_DIAGNOSTIC = (
    RULE178_ACTION_ROOT / "evidence" / "raw-child-stderr.bin"
)
RULE178_TERMINAL_IDENTITY = (
    5_975,
    "EA2EAC4DDB687F5840050655EAAC360EA9C8BF0D454F53F0117E3EC75134AAC2",
)
RULE178_DIAGNOSTIC_TERMINAL_IDENTITY = (
    284,
    "5EDB30E3E3A9160A582232FA1DB99E9828FFF733375631DD639D9CAFAC789B28",
)
RULE179_SCOPE = set(DOCS_WITH_SYNCHRONIZED_BLOCK) | {
    "docs/timeline/PROJECT_TIMELINE.md",
    "tests/test_phase3d_rule99_public_official_document_text.py",
}


def _rule179_reconstructed_rule177_document(relative: str) -> bytes:
    current = _rule180_reconstructed_rule179_document(relative)
    assert (
        len(current),
        hashlib.sha256(current).hexdigest().upper(),
    ) == RULE179_CURRENT_DOCUMENT_IDENTITIES[relative]
    reconstructed = _remove_synchronized_status_block(current, 179)
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE177_CURRENT_DOCUMENT_IDENTITIES[relative]
    return reconstructed


def _rule179_reconstructed_rule177_timeline() -> bytes:
    relative = "docs/timeline/PROJECT_TIMELINE.md"
    current = _rule180_reconstructed_rule179_timeline()
    assert (
        len(current),
        hashlib.sha256(current).hexdigest().upper(),
    ) == RULE179_CURRENT_DOCUMENT_IDENTITIES[relative]
    prefix_bytes, prefix_sha256 = RULE179_TIMELINE_PREFIX_IDENTITY
    reconstructed = current[:prefix_bytes]
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == (prefix_bytes, prefix_sha256)
    assert (prefix_bytes, prefix_sha256) == RULE177_CURRENT_DOCUMENT_IDENTITIES[
        relative
    ]
    return reconstructed


def _rule179_reconstructed_rule177_focused_test() -> bytes:
    raw = _rule180_reconstructed_rule179_focused_test()
    replacements = (
        (RULE179_DOCSTRING_CURRENT, RULE179_DOCSTRING_PREDECESSOR),
        (RULE179_LATER_RULES_CURRENT, RULE179_LATER_RULES_PREDECESSOR),
        (
            RULE179_RULE177_HELPER_DOCUMENT_CURRENT,
            RULE179_RULE177_HELPER_DOCUMENT_PREDECESSOR,
        ),
        (
            RULE179_RULE177_HELPER_TIMELINE_CURRENT,
            RULE179_RULE177_HELPER_TIMELINE_PREDECESSOR,
        ),
        (
            RULE179_RULE177_HELPER_FOCUSED_TEST_CURRENT,
            RULE179_RULE177_HELPER_FOCUSED_TEST_PREDECESSOR,
        ),
        (RULE179_RULE177_PLAN_CURRENT, RULE179_RULE177_PLAN_PREDECESSOR),
        (
            RULE179_RULE177_SNAPSHOT_DOCUMENT_CURRENT,
            RULE179_RULE177_SNAPSHOT_DOCUMENT_PREDECESSOR,
        ),
        (
            RULE179_RULE177_SNAPSHOT_TIMELINE_CURRENT,
            RULE179_RULE177_SNAPSHOT_TIMELINE_PREDECESSOR,
        ),
    )
    assert len(replacements) == 8
    for current, predecessor in replacements:
        assert raw.count(current) == 1
        raw = raw.replace(current, predecessor, 1)
    assert raw.count(RULE179_TEST_UPDATE_MARKER) == 1
    reconstructed = raw[: raw.index(RULE179_TEST_UPDATE_MARKER)]
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE179_ACCEPTED_RULE177_FOCUSED_TEST_IDENTITY
    return reconstructed


def _rule179_terminal() -> tuple[bytes, dict[str, object]]:
    raw = RULE178_TERMINAL.read_bytes()
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE178_TERMINAL_IDENTITY
    assert raw.endswith(b"\n") and not raw.endswith(b"\n\n")
    assert b"\r" not in raw and all(byte < 128 for byte in raw)
    terminal = json.loads(raw)
    assert isinstance(terminal, dict)
    assert raw == (
        json.dumps(terminal, sort_keys=True, separators=(",", ":")) + "\n"
    ).encode("ascii")
    return raw, terminal


def test_rule179_snapshot_reconstructs_all_rule177_preimages_exactly() -> None:
    blocks: list[bytes] = []
    for relative in DOCS_WITH_SYNCHRONIZED_BLOCK:
        current = _rule180_reconstructed_rule179_document(relative)
        assert (
            len(current),
            hashlib.sha256(current).hexdigest().upper(),
        ) == RULE179_CURRENT_DOCUMENT_IDENTITIES[relative]
        assert current.index(RULE179_START) < current.index(RULE177_START)
        blocks.append(_status_block_with_trailing_lf(current, 179))
        reconstructed = _rule179_reconstructed_rule177_document(relative)
        assert (
            len(reconstructed),
            hashlib.sha256(reconstructed).hexdigest().upper(),
        ) == RULE177_CURRENT_DOCUMENT_IDENTITIES[relative]

    timeline_relative = "docs/timeline/PROJECT_TIMELINE.md"
    timeline = _rule180_reconstructed_rule179_timeline()
    assert (
        len(timeline),
        hashlib.sha256(timeline).hexdigest().upper(),
    ) == RULE179_CURRENT_DOCUMENT_IDENTITIES[timeline_relative]
    prefix = _rule179_reconstructed_rule177_timeline()
    block = _status_block_with_trailing_lf(timeline, 179)
    assert timeline == prefix + b"\n" + block
    blocks.append(block)
    assert len(set(blocks)) == 1
    assert (
        len(blocks[0]),
        hashlib.sha256(blocks[0]).hexdigest().upper(),
    ) == RULE179_BLOCK_IDENTITY
    assert _rule179_reconstructed_rule177_focused_test()
    assert len(RULE179_SCOPE) == 8


def test_rule179_closed_rule178_inventory_is_exact_without_raw_read() -> None:
    assert RULE178_ACTION_ROOT.is_dir()
    assert sorted(path.name for path in RULE178_ACTION_ROOT.parent.iterdir()) == [
        "attempt-000001"
    ]
    assert sorted(path.name for path in RULE178_ACTION_ROOT.iterdir()) == [
        "capture",
        "evidence",
        "temp",
        "work",
    ]
    assert list((RULE178_ACTION_ROOT / "temp").iterdir()) == []
    assert list((RULE178_ACTION_ROOT / "work").iterdir()) == []
    assert sorted(
        path.name for path in (RULE178_ACTION_ROOT / "capture").iterdir()
    ) == ["stderr.bin", "stdout.bin"]
    assert sorted(
        path.name for path in (RULE178_ACTION_ROOT / "evidence").iterdir()
    ) == ["raw-child-stderr.bin", "terminal.json"]

    assert _identity(
        str((RULE178_ACTION_ROOT / "capture" / "stdout.bin").relative_to(ROOT))
    ) == (0, "E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855")
    assert _identity(
        str((RULE178_ACTION_ROOT / "capture" / "stderr.bin").relative_to(ROOT))
    ) == (21, "750DBE046F23044D9B9D453B57D98DE806064ACC6AF10E4FF0CCE7F8CA6EF9FD")
    assert _identity(str(RULE178_TERMINAL.relative_to(ROOT))) == RULE178_TERMINAL_IDENTITY

    diagnostic_stat = RULE178_DIAGNOSTIC.lstat()
    assert not RULE178_DIAGNOSTIC.is_symlink()
    assert RULE178_DIAGNOSTIC.is_file()
    assert diagnostic_stat.st_size == RULE178_DIAGNOSTIC_TERMINAL_IDENTITY[0]
    assert diagnostic_stat.st_nlink == 1

    absent = (
        RULE178_ACTION_ROOT / "capture" / "stderr.bin.pending",
        RULE178_ACTION_ROOT / "capture" / "stdout.bin.pending",
        RULE178_ACTION_ROOT / "evidence" / "raw-child-stderr.bin.pending",
        RULE178_ACTION_ROOT / "evidence" / "terminal.json.pending",
        RULE178_ACTION_ROOT / "evidence" / "source-intent.json",
        RULE178_ACTION_ROOT / "evidence" / "source-intent.json.pending",
        RULE178_ACTION_ROOT / "evidence" / "returned-text.bin",
        RULE178_ACTION_ROOT / "evidence" / "returned-text.bin.pending",
        RULE178_ACTION_ROOT / "evidence" / "entry-outcome.json",
        RULE178_ACTION_ROOT / "evidence" / "entry-outcome.json.pending",
    )
    assert len(absent) == 10
    assert all(not path.exists() and not path.is_symlink() for path in absent)


def test_rule179_terminal_and_caller_crossbindings_are_exact() -> None:
    _, terminal = _rule179_terminal()
    assert len(terminal) == 91
    assert list(terminal) == sorted(terminal)
    assert terminal["schema"] == "mrie.rule99.public_official_document_text.terminal.v3"
    assert terminal["action_id"] == "f1763d9a4b2c4e08a7516d0c9e2b483f"
    assert terminal["attempt"] == "attempt-000001"
    assert terminal["mode"] == "INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL"
    assert terminal["status"] == "REFUSED"
    assert terminal["refusal_code"] == "ENTRY_OUTCOME_MISSING"
    assert terminal["entry_status"] == "ENTRY_OUTCOME_UNAVAILABLE"
    assert terminal["entry_exit_code"] == 0xFFFF0000
    assert terminal["cleanup_disposition"] == "CLEANUP_FAILURE"
    assert terminal["outcome_validation_disposition"] == (
        "OUTCOME_OR_ARTIFACT_VALIDATION_FAILED"
    )
    assert terminal["candidate_disposition"] == (
        "NO_CANDIDATE / REFUSED / NO_EVIDENCE_ACCEPTED"
    )
    assert terminal["diagnostic_stderr_storage_state"] == "FINAL_EXACT_DIAGNOSTIC"
    assert (
        terminal["diagnostic_stderr_byte_count"],
        terminal["diagnostic_stderr_sha256"],
    ) == RULE178_DIAGNOSTIC_TERMINAL_IDENTITY
    assert Path(terminal["diagnostic_stderr_path"]) == RULE178_DIAGNOSTIC
    assert terminal["raw_child_capture_persisted"] is True
    assert terminal["raw_child_capture_identity_persisted"] is True
    assert terminal["preoutcome_diagnostic_disposition"] == (
        "NONEMPTY_UNCLASSIFIED_WITHHELD"
    )
    assert terminal["preoutcome_diagnostic_assurance"] == (
        "SENSITIVE_LOCAL_DIAGNOSTIC / UNTRUSTED_CHILD_STDERR / NOT_CAUSAL_PROOF / "
        "NOT_INDEPENDENT_ATTESTATION / NOT_REHEARSAL_EVIDENCE"
    )
    assert terminal["raw_child_capture_overwrite_disposition"] == (
        "TRANSPORT_OWNED_CAPTURE_BUFFERS_FILLED_ZERO_AND_VERIFIED_AFTER_"
        "RULE173_DIAGNOSTIC_PERSISTENCE"
    )
    assert terminal["authority_consumed"] is False
    assert terminal["authority_disposition"] == (
        "NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT"
    )
    assert terminal["contact_phase"] == "INERT_FIXTURE_ONLY"
    assert terminal["host_spawn_observed"] is True
    assert terminal["host_exit_observed"] is True
    assert terminal["host_close_observed"] is True
    assert terminal["host_signal"] == "NONE"
    assert terminal["host_cancellation_requested"] is False
    assert terminal["host_cancellation_accepted"] is False

    assert (
        len(RULE178_CALLER_PAYLOAD),
        hashlib.sha256(RULE178_CALLER_PAYLOAD).hexdigest().upper(),
    ) == RULE178_CALLER_PAYLOAD_IDENTITY
    payload = json.loads(RULE178_CALLER_PAYLOAD)
    assert list(payload) == ["kind", "result", "schema"]
    assert payload["kind"] == "TRANSPORT_RESULT"
    assert payload["schema"] == "mrie.rule177.node_repl_caller_result.v1"
    result = payload["result"]
    assert result["actionId"] == terminal["action_id"]
    assert result["attempt"] == terminal["attempt"]
    assert result["mode"] == terminal["mode"]
    assert result["entryExitCode"] == terminal["entry_exit_code"]
    assert result["terminalByteCount"] == RULE178_TERMINAL_IDENTITY[0]
    assert result["terminalSha256"] == RULE178_TERMINAL_IDENTITY[1]
    assert result["terminalStatus"] == terminal["status"]
    assert Path(result["terminalPath"]) == RULE178_TERMINAL
    assert result["stdoutByteCount"] == terminal["stdout_byte_count"]
    assert result["stdoutSha256"] == terminal["stdout_sha256"]
    assert result["stderrByteCount"] == terminal["stderr_byte_count"]
    assert result["stderrSha256"] == terminal["stderr_sha256"]
    assert b"diagnostic_stderr" not in RULE178_CALLER_PAYLOAD
    assert b"raw-child-stderr" not in RULE178_CALLER_PAYLOAD


def test_rule179_rule171_terminal_comparison_is_exact_and_noncausal() -> None:
    _, current = _rule179_terminal()
    predecessor_raw = (
        RULE171_ACTION_ROOT / "evidence" / "terminal.json"
    ).read_bytes()
    assert (
        len(predecessor_raw),
        hashlib.sha256(predecessor_raw).hexdigest().upper(),
    ) == RULE171_TERMINAL_IDENTITY
    predecessor = json.loads(predecessor_raw)
    assert len(predecessor) == 87
    added = set(current) - set(predecessor)
    removed = set(predecessor) - set(current)
    assert added == {
        "diagnostic_stderr_byte_count",
        "diagnostic_stderr_path",
        "diagnostic_stderr_sha256",
        "diagnostic_stderr_storage_state",
    }
    assert removed == set()
    changed = {
        key for key in set(current) & set(predecessor) if current[key] != predecessor[key]
    }
    assert changed == {
        "action_id",
        "entry_sha256",
        "plan_sha256",
        "preoutcome_diagnostic_assurance",
        "raw_child_capture_identity_persisted",
        "raw_child_capture_overwrite_disposition",
        "raw_child_capture_persisted",
        "schema",
        "stderr_path",
        "stdout_path",
        "transport_sha256",
    }
    equal = {
        key for key in set(current) & set(predecessor) if current[key] == predecessor[key]
    }
    assert len(changed) == 11
    assert len(equal) == 76
    for key in (
        "status",
        "refusal_code",
        "entry_status",
        "entry_exit_code",
        "cleanup_disposition",
        "outcome_validation_disposition",
        "candidate_disposition",
        "stderr_byte_count",
        "stderr_sha256",
        "stdout_byte_count",
        "stdout_sha256",
    ):
        assert current[key] == predecessor[key]


def test_rule179_evidence_order_and_pending_lifecycle_are_exact() -> None:
    block = _status_block_with_trailing_lf(_bytes("docs/CURRENT_PHASE.md"), 179)
    block_text = block.decode("utf-8")
    for required in (
        "Rule 177 is\nACCEPTED / EFFECTIVE / COMPLETE / CLOSED",
        "Rule 178 then crossed its accepted one-reset/one-caller boundary exactly once",
        "FABA5F52A9878FF88F5A210F586E2BC77869AE7BFC30608B068D7A74A816A214",
        "EA2EAC4DDB687F5840050655EAAC360EA9C8BF0D454F53F0117E3EC75134AAC2",
        "FINAL_EXACT_DIAGNOSTIC",
        "RULE178_RAW_DIAGNOSTIC_CONTENT_NOT_READ",
        "exactly eight paths and no ninth",
        "PENDING_THREE_FRESH_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3_REVIEWS",
        "PENDING_ROOT_CONTROLLED_FINAL_READBACK",
        "PENDING_RULE149_DELEGATED_ACCEPTANCE",
        "NO_DIAGNOSTIC_CONTENT_READ_CAUSE_CORRECTION_RETRY_FUTURE_ACTION_RULE2_TIER1_PHASE3_CLOSURE_OR_PHASE4_AUTHORITY",
    ):
        assert required in block_text
    for forbidden in (
        "RULE179_THREE_FRESH_REVIEWS_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3",
        "RULE179_FINAL_READBACK_CONFIRMED",
        "RULE179_ACCEPTED_UNDER_USER_DELEGATED_RULE149_PHASE3_AUTHORITY",
        "Rule 179 is ACCEPTED / EFFECTIVE / COMPLETE / CLOSED",
        "RULE180_",
    ):
        assert forbidden not in block_text


def test_rule179_untouched_boundaries_remain_exact() -> None:
    assert _identity(str(RULE177_PLAN.relative_to(ROOT))) == RULE177_PLAN_IDENTITY
    for relative, expected in CURRENT_GOVERNANCE_IDENTITIES.items():
        current = _rule180_reconstructed_rule179_governance(relative)
        assert (len(current), hashlib.sha256(current).hexdigest().upper()) == expected
    for relative in RULE174_ACCEPTED_SOURCE_IDENTITIES:
        assert _identity(relative) == FROZEN_IDENTITIES[relative]
    assert _identity(
        "tests/fixtures/phase3d_rule99_public_official_document_text_inert_response.v1.json"
    ) == (
        352,
        "D5779BBD8DCF043D05F7B99BAD23503E435FF1738DAB91466AACE8D207DC80D1",
    )


# RULE180_FOCUSED_TEST_UPDATE_START
RULE180_ACCEPTED_RULE179_FOCUSED_TEST_IDENTITY = (
    368_652,
    "03C5BA6FAFE9E62A87AD92F59528203D2EFDB30CEDA32D9BB06CC51834713D6D",
)
RULE180_TEST_UPDATE_MARKER = b"\n\n# RULE180_FOCUSED_TEST_UPDATE_START\n"
RULE180_DOCSTRING_CURRENT = b'"""Static-only Rule 180 contract tests.\n'
RULE180_DOCSTRING_PREDECESSOR = b'"""Static-only Rule 179 contract tests.\n'
RULE180_LATER_RULES_CURRENT = (
    b"    for later_rule in (180, 179, 177, 176, 175, 174, 173):\n"
)
RULE180_LATER_RULES_PREDECESSOR = (
    b"    for later_rule in (179, 177, 176, 175, 174, 173):\n"
)
RULE180_RULE179_HELPER_DOCUMENT_CURRENT = (
    b"def _rule179_reconstructed_rule177_document(relative: str) -> bytes:\n"
    b"    current = _rule180_reconstructed_rule179_document(relative)\n"
)
RULE180_RULE179_HELPER_DOCUMENT_PREDECESSOR = (
    b"def _rule179_reconstructed_rule177_document(relative: str) -> bytes:\n"
    b"    current = _bytes(relative)\n"
)
RULE180_RULE179_HELPER_TIMELINE_CURRENT = (
    b"def _rule179_reconstructed_rule177_timeline() -> bytes:\n"
    b'    relative = "docs/timeline/PROJECT_TIMELINE.md"\n'
    b"    current = _rule180_reconstructed_rule179_timeline()\n"
)
RULE180_RULE179_HELPER_TIMELINE_PREDECESSOR = (
    b"def _rule179_reconstructed_rule177_timeline() -> bytes:\n"
    b'    relative = "docs/timeline/PROJECT_TIMELINE.md"\n'
    b"    current = _bytes(relative)\n"
)
RULE180_RULE179_HELPER_FOCUSED_TEST_CURRENT = (
    b"def _rule179_reconstructed_rule177_focused_test() -> bytes:\n"
    b"    raw = _rule180_reconstructed_rule179_focused_test()\n"
)
RULE180_RULE179_HELPER_FOCUSED_TEST_PREDECESSOR = (
    b"def _rule179_reconstructed_rule177_focused_test() -> bytes:\n"
    b'    raw = _bytes("tests/test_phase3d_rule99_public_official_document_text.py")\n'
)
RULE180_RULE179_SNAPSHOT_DOCUMENT_CURRENT = (
    b"def test_rule179_snapshot_reconstructs_all_rule177_preimages_exactly() -> None:\n"
    b"    blocks: list[bytes] = []\n"
    b"    for relative in DOCS_WITH_SYNCHRONIZED_BLOCK:\n"
    b"        current = _rule180_reconstructed_rule179_document(relative)\n"
)
RULE180_RULE179_SNAPSHOT_DOCUMENT_PREDECESSOR = (
    b"def test_rule179_snapshot_reconstructs_all_rule177_preimages_exactly() -> None:\n"
    b"    blocks: list[bytes] = []\n"
    b"    for relative in DOCS_WITH_SYNCHRONIZED_BLOCK:\n"
    b"        current = _bytes(relative)\n"
)
RULE180_RULE179_SNAPSHOT_TIMELINE_CURRENT = (
    b'    timeline_relative = "docs/timeline/PROJECT_TIMELINE.md"\n'
    b"    timeline = _rule180_reconstructed_rule179_timeline()\n"
)
RULE180_RULE179_SNAPSHOT_TIMELINE_PREDECESSOR = (
    b'    timeline_relative = "docs/timeline/PROJECT_TIMELINE.md"\n'
    b"    timeline = _bytes(timeline_relative)\n"
)
RULE180_LIVE_GOVERNANCE_CURRENT = (
    b"def test_current_governance_whole_file_identities_are_exact() -> None:\n"
    b"    for relative, expected in RULE180_CURRENT_GOVERNANCE_IDENTITIES.items():\n"
)
RULE180_LIVE_GOVERNANCE_PREDECESSOR = (
    b"def test_current_governance_whole_file_identities_are_exact() -> None:\n"
    b"    for relative, expected in CURRENT_GOVERNANCE_IDENTITIES.items():\n"
)
RULE180_RULE177_GOVERNANCE_CURRENT = (
    b"def test_rule177_untouched_boundaries_remain_exact() -> None:\n"
    b"    for relative, expected in CURRENT_GOVERNANCE_IDENTITIES.items():\n"
    b"        current = _rule180_reconstructed_rule179_governance(relative)\n"
    b"        assert (len(current), hashlib.sha256(current).hexdigest().upper()) == expected\n"
)
RULE180_RULE177_GOVERNANCE_PREDECESSOR = (
    b"def test_rule177_untouched_boundaries_remain_exact() -> None:\n"
    b"    for relative, expected in CURRENT_GOVERNANCE_IDENTITIES.items():\n"
    b"        assert _identity(relative) == expected\n"
)
RULE180_RULE179_GOVERNANCE_CURRENT = (
    b"def test_rule179_untouched_boundaries_remain_exact() -> None:\n"
    b"    assert _identity(str(RULE177_PLAN.relative_to(ROOT))) == RULE177_PLAN_IDENTITY\n"
    b"    for relative, expected in CURRENT_GOVERNANCE_IDENTITIES.items():\n"
    b"        current = _rule180_reconstructed_rule179_governance(relative)\n"
    b"        assert (len(current), hashlib.sha256(current).hexdigest().upper()) == expected\n"
)
RULE180_RULE179_GOVERNANCE_PREDECESSOR = (
    b"def test_rule179_untouched_boundaries_remain_exact() -> None:\n"
    b"    assert _identity(str(RULE177_PLAN.relative_to(ROOT))) == RULE177_PLAN_IDENTITY\n"
    b"    for relative, expected in CURRENT_GOVERNANCE_IDENTITIES.items():\n"
    b"        assert _identity(relative) == expected\n"
)

RULE180_START = b"<!-- RULE180_STATUS_BLOCK_START -->"
RULE180_END = b"<!-- RULE180_STATUS_BLOCK_END -->"
RULE180_AMENDMENT_START = b"<!-- RULE180_AMENDMENT_START -->"
RULE180_AMENDMENT_END = b"<!-- RULE180_AMENDMENT_END -->"
RULE180_BLOCK_IDENTITY = (
    19_269,
    "FABF81679B8942970F4CD2F31461EAACAC59BAD52BA6E1D898BE3D4885CF376C",
)
RULE180_AMENDMENT_IDENTITY = (
    11_482,
    "120099FFDFDAB33BBC2BFFF612828430E06E905D665BC1B307D8069D101E21FF",
)
RULE180_TIMELINE_PREFIX_IDENTITY = RULE179_CURRENT_DOCUMENT_IDENTITIES[
    "docs/timeline/PROJECT_TIMELINE.md"
]
RULE180_CURRENT_DOCUMENT_IDENTITIES = {
    "README.md": (
        1_351_526,
        "E385FF0BDA0401F013385F9372DEBBAA38CE9749205B6E0120B9E6ED92775810",
    ),
    "docs/CURRENT_PHASE.md": (
        1_774_529,
        "1182F16D85F633BB99828AAD882311929829B59050D5331D9D3958A43B6EF9B4",
    ),
    "docs/PROJECT_COMPLETION_PLAN.md": (
        1_326_958,
        "CE12D88F9FB35E5268DCB4EAC0399F1926CC8FDEF7D363783BD9B58D2E41CFCB",
    ),
    "docs/PROJECT_MEMORY.md": (
        1_900_297,
        "38E56D065F5D7EC8872140885A8A2CFDE32528424D6803AF32FDF99572189CC3",
    ),
    "docs/ROADMAP.md": (
        1_334_925,
        "4B9E5A29319C927DD5E3A4653CB1B8410EBDBD042920CC7B34FD277CD1F888EA",
    ),
    "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md": (
        1_667_282,
        "E4119B270A228BF77FC25006828A25F2D9FE62ED2306573DF5536C5BE2849AC6",
    ),
    "docs/timeline/PROJECT_TIMELINE.md": (
        2_427_633,
        "95B74AEE2FBE90CE42FD8AFF2BFF26E60C3B319D3CC7B34B98D1C640A191D7F1",
    ),
}
RULE180_CURRENT_GOVERNANCE_IDENTITIES = {
    "AGENTS.md": (
        219_895,
        "CA0E12177423C8C7B872BE3B699436276991AB09D3B015B6EE93454BAAB2DB2F",
    ),
    "docs/OPERATING_MODEL.md": (
        204_753,
        "17F2CC25FD934EFB251690A458C46B02D1A89FC59FE6C3714854424E4CC600B1",
    ),
    "docs/adr/0011-content-hash-evidence-invariant-and-tiered-authority.md": (
        254_248,
        "7C4D23D10F918012B169F8BAAD9E659227EC898CDC0AA61942B28D4D5A690B7D",
    ),
}

RULE180_REJECTED_PLANS = (
    (
        "c91e8a7b4f2d6035a1c9e7b8d4f26013",
        6_708,
        "7BB0707B42A69119DDB968F04BE5714E2769F6DEEC0A759B69C08CEABB7825CF",
    ),
    (
        "a4e90c7f1b3d5628c0f7a19e4d6b2385",
        13_589,
        "454B208649C0BAA243E91BA10ABB4E248C381DA07BBF34BB38794969A857CD02",
    ),
    (
        "d7b31e904c6a285f1e8d7c403b9a5261",
        13_695,
        "E22CF17848EDD41BA464A29C021D585FF39B0468997E07D1A9797A6C63C006FA",
    ),
    (
        "e6a42f91c7d3508b2f4e6c19a5d87320",
        15_987,
        "4F9C84DC8852ED9067B33D4C10732FBA5551A25D31B7FB5EC5C128C42C886407",
    ),
    (
        "b95f2a7c4d1e6038a6f0c29e5b7d8413",
        20_011,
        "88D8E376E073604FB356AE700884F65A984732DF888EAEB2D0B2CB316554FE89",
    ),
)
RULE180_REJECTED_PLAN_ROOT = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/plans/"
    "rule178-final-diagnostic-redacted-review"
)
RULE180_REJECTED_ACTION_ROOT = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/actions/"
    "rule178-final-diagnostic-redacted-review"
)

RULE181_ACTION_ID = "6f4b2d918ce30a75b1e684f2d9037ac8"
RULE181_ATTEMPT = "attempt-000001"
RULE181_PLAN = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/plans/"
    "rule181-js-reset-envelope-observation/"
    f"{RULE181_ACTION_ID}/{RULE181_ATTEMPT}/action-plan.json"
)
RULE181_ACTION_ROOT = ROOT / (
    "reports/phase3d-rule99-public-official-document-text/actions/"
    "rule181-js-reset-envelope-observation/"
    f"{RULE181_ACTION_ID}/{RULE181_ATTEMPT}"
)
RULE181_PLAN_IDENTITY = (
    53_101,
    "863278EA012A19DE96A6CB4D244881807F7672E4F6F821920E89F7729947EE6E",
)
RULE181_OUTER_SOURCE = rb'''// @exec: {"yield_time_ms": 60000, "max_output_tokens": 8192}
const actionId="6f4b2d918ce30a75b1e684f2d9037ac8";
const attempt="attempt-000001";
const schema="mrie.rule181.reset_envelope_observation.outer_result.v1";
const assurance="TRANSCRIPT_ONLY_RESET_ENVELOPE_OBSERVATION / REDUCED_ASSURANCE / SELF_REPORTED_ORCHESTRATOR_RESPONSE / NOT_PROJECT_LOCAL_DURABLE_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_RULE10_OR_RULE149_SUCCESS / NOT_RULE2_EVIDENCE / NOT_PHASE3_OR_PHASE4_CREDIT / NOT_ACCEPTED";
const disposition="AUTHORITY_CONSUMED / ATTEMPT_EXHAUSTED / NO_RETRY / NO_CALLER / NO_DIAGNOSTIC_REVIEW / NO_RULE2_PHASE3_OR_PHASE4_CREDIT";
const KERNEL_RETURNED_UNPROVED="PROHIBITED__GOVERNANCE_ATTEMPT_CLOSURE_REQUIRES_ROOT_OUTER_RESULT_VALIDATION__UNDERLYING_RESET_KERNEL_AND_CELL_STATE_UNPROVED";
const KERNEL_UNCONFIRMED="PROHIBITED_PENDING_DIRECT_USER_RESOLUTION__UNDERLYING_RESET_KERNEL_AND_CELL_STATE_UNPROVED_NO_CALLER_LAUNCHED";
const limits=Object.freeze({arrayItems:8,canonicalEnvelopeBytes:1024,canonicalOutputBytes:6144,canonicalStructureBytes:1024,contentItems:4,depth:4,keyBytes:64,nodes:32,objectKeys:8,stringCodeUnits:512,totalStringCodeUnits:1024});
function ordered(value){
  if(Array.isArray(value))return value.map(ordered);
  if(value!==null&&typeof value==="object"){
    const result=Object.create(null);
    for(const key of Object.keys(value).sort())result[key]=ordered(value[key]);
    return result;
  }
  return value;
}
function asciiJson(value){
  const raw=JSON.stringify(ordered(value));
  if(typeof raw!=="string")throw new Error("UNSERIALIZABLE");
  let result="";
  for(let index=0;index<raw.length;index+=1){
    const code=raw.charCodeAt(index);
    result+=code>=0x20&&code<=0x7e?raw[index]:"\\u"+code.toString(16).padStart(4,"0");
  }
  return result;
}
function plainRecord(value){
  if(value===null||typeof value!=="object"||Array.isArray(value))return false;
  const prototype=Object.getPrototypeOf(value);
  return prototype===Object.prototype||prototype===null;
}
function safeString(value,state){
  if(value.length>limits.stringCodeUnits)throw new Error("STRING_LIMIT");
  state.totalStringCodeUnits+=value.length;
  if(state.totalStringCodeUnits>limits.totalStringCodeUnits)throw new Error("TOTAL_STRING_LIMIT");
  for(let index=0;index<value.length;index+=1){
    const code=value.charCodeAt(index);
    if(code===0||(code<0x20&&code!==9&&code!==10&&code!==13))throw new Error("CONTROL");
    if(code>=0xd800&&code<=0xdbff){
      if(index+1>=value.length)throw new Error("SURROGATE");
      const low=value.charCodeAt(index+1);
      if(low<0xdc00||low>0xdfff)throw new Error("SURROGATE");
      index+=1;
    }else if(code>=0xdc00&&code<=0xdfff)throw new Error("SURROGATE");
  }
  return value;
}
function safeKey(key,state){
  if(key.length===0||key.length>limits.keyBytes||!/^[A-Za-z0-9_$.:\-]+$/.test(key))throw new Error("KEY");
  if(key==="__proto__"||key==="prototype"||key==="constructor")throw new Error("POLLUTION_KEY");
  safeString(key,state);
  return key;
}
function ownDataKeys(value,maximum,state){
  if(!plainRecord(value))throw new Error("NONPLAIN");
  const own=Reflect.ownKeys(value);
  if(own.length>maximum||own.some((key)=>typeof key!=="string"))throw new Error("OBJECT_KEYS");
  const keys=[...own].sort();
  for(const key of keys){
    safeKey(key,state);
    const descriptor=Object.getOwnPropertyDescriptor(value,key);
    if(descriptor===undefined||!("value" in descriptor)||descriptor.enumerable!==true)throw new Error("OBJECT_DESCRIPTOR");
  }
  return keys;
}
function denseArray(value,maximum){
  if(!Array.isArray(value))throw new Error("ARRAY_TYPE");
  const prototype=Object.getPrototypeOf(value);
  if(prototype!==Array.prototype&&prototype!==null)throw new Error("ARRAY_PROTOTYPE");
  const lengthDescriptor=Object.getOwnPropertyDescriptor(value,"length");
  if(lengthDescriptor===undefined||!("value" in lengthDescriptor)||lengthDescriptor.enumerable!==false)throw new Error("ARRAY_LENGTH_DESCRIPTOR");
  const length=lengthDescriptor.value;
  if(typeof length!=="number"||!Number.isSafeInteger(length)||length<0||length>maximum)throw new Error("ARRAY_LIMIT");
  const own=Reflect.ownKeys(value);
  if(own.some((key)=>typeof key!=="string"||(key!=="length"&&!/^(0|[1-9][0-9]*)$/.test(key))))throw new Error("ARRAY_KEYS");
  const keys=Object.keys(value);
  if(keys.length!==length)throw new Error("ARRAY_HOLE");
  const snapshot=[];
  for(let index=0;index<length;index+=1){
    if(keys[index]!==String(index))throw new Error("ARRAY_ORDER");
    const descriptor=Object.getOwnPropertyDescriptor(value,String(index));
    if(descriptor===undefined||!("value" in descriptor)||descriptor.enumerable!==true)throw new Error("ARRAY_DESCRIPTOR");
    snapshot.push(descriptor.value);
  }
  return Object.freeze(snapshot);
}
function descriptorValue(value,key){
  const descriptor=Object.getOwnPropertyDescriptor(value,key);
  if(descriptor===undefined||!("value" in descriptor))throw new Error("MISSING_DATA_VALUE");
  return descriptor.value;
}
function describe(value,depth,state){
  state.nodes+=1;
  if(state.nodes>limits.nodes||depth>limits.depth)throw new Error("STRUCTURE_LIMIT");
  const result=Object.create(null);
  if(value===null){result.kind="NULL";return result;}
  if(typeof value==="boolean"){result.kind="BOOLEAN";result.valueDisposition="PAYLOAD_NOT_COPIED";return result;}
  if(typeof value==="number"){
    if(!Number.isFinite(value)||Object.is(value,-0))throw new Error("NUMBER");
    result.kind="NUMBER";
    result.valueDisposition="PAYLOAD_NOT_COPIED";
    return result;
  }
  if(typeof value==="string"){
    safeString(value,state);
    result.codeUnitLength=value.length;
    result.kind="STRING";
    result.valueDisposition="PAYLOAD_NOT_COPIED";
    return result;
  }
  if(Array.isArray(value)){
    const snapshot=denseArray(value,limits.arrayItems);
    result.items=[];
    result.kind="ARRAY";
    result.length=snapshot.length;
    for(let index=0;index<snapshot.length;index+=1)result.items.push(describe(snapshot[index],depth+1,state));
    return result;
  }
  if(!plainRecord(value)||state.seen.has(value))throw new Error("NONPLAIN_OR_CYCLE");
  state.seen.add(value);
  const keys=ownDataKeys(value,limits.objectKeys,state);
  result.keys=keys;
  result.kind="OBJECT";
  result.members=[];
  for(const key of keys){
    const member=Object.create(null);
    member.key=key;
    member.value=describe(descriptorValue(value,key),depth+1,state);
    result.members.push(member);
  }
  state.seen.delete(value);
  return result;
}
function captureClosedTextCallToolResult(value){
  const state={totalStringCodeUnits:0};
  try{
    const topLevelKeys=ownDataKeys(value,2,state);
    const topKeyShape=JSON.stringify(topLevelKeys);
    if(topKeyShape!==JSON.stringify(["content"])&&topKeyShape!==JSON.stringify(["content","isError"]))return null;
    const isErrorPresence=topLevelKeys.includes("isError");
    const isErrorValue=isErrorPresence?descriptorValue(value,"isError"):null;
    if(isErrorPresence&&typeof isErrorValue!=="boolean")return null;
    if(isErrorValue===true)return Object.freeze({failedResponse:true,isErrorPresence:true,isErrorValue:true,topLevelKeys});
    const contentValue=descriptorValue(value,"content");
    const contentSnapshot=denseArray(contentValue,limits.contentItems);
    if(contentSnapshot.length<1)return null;
    const content=[];
    const contentItemKeys=[];
    for(let index=0;index<contentSnapshot.length;index+=1){
      const item=contentSnapshot[index];
      const itemKeys=ownDataKeys(item,2,state);
      if(JSON.stringify(itemKeys)!==JSON.stringify(["text","type"]))return null;
      const typeValue=descriptorValue(item,"type");
      const textValue=descriptorValue(item,"text");
      if(typeValue!=="text"||typeof textValue!=="string")return null;
      safeString(typeValue,state);
      safeString(textValue,state);
      const projectedItem=Object.create(null);
      projectedItem.text=textValue;
      projectedItem.type=typeValue;
      content.push(projectedItem);
      contentItemKeys.push(itemKeys);
    }
    const projection=Object.create(null);
    projection.content=content;
    if(isErrorPresence)projection.isError=isErrorValue;
    return Object.freeze({contentItemKeys,failedResponse:false,isErrorPresence,isErrorValue,projection,topLevelKeys});
  }catch{return null;}
}
function fixed(status,code,responseDisposition,kernelReuseDisposition,quarantineDisposition,resetDispatchDisposition="ONE_APPLICATION_LEVEL_CALL_RETURNED",resetToolResponseContactDisposition="RETURNED_RESPONSE_AVAILABLE__INGRESS_UNBOUNDED__POST_RETURN_PROJECTION_NOT_ESTABLISHED",resetToolContactDisposition="CONTACT_CONFIRMED_ONLY_BY_RETURNED_RESULT"){
  return ordered({
    actionId,
    assurance,
    attempt,
    authorityConsumed:true,
    authorityConsumptionBoundary:"FIRST_EXACT_FUNCTIONS_EXEC_DISPATCH_CONTAINING_ACCEPTED_RULE181_OUTER",
    callerLaunchDisposition:"NOT_LAUNCHED",
    code,
    concurrentNodeReplResetOrCallerUseAssumption:"ABSENT_DURING_RULE181_ACTION__NOT_INDEPENDENTLY_ENFORCED",
    contentCardinality:null,
    contentItemKeys:null,
    contentItemTypes:null,
    directDiagnosticContactRequestedByOuterSource:false,
    directNetworkContactRequestedByOuterSource:false,
    directOutsideRootDataContactRequestedByOuterSource:false,
    directProjectFilesystemContactRequestedByOuterSource:false,
    directProjectFilesystemWritesRequestedByOuterSource:0,
    directProtectedDataOrVenvContactRequestedByOuterSource:false,
    directSourceOrProviderContactRequestedByOuterSource:false,
    dispatchRetryDisposition:"ONE_APPLICATION_LEVEL_CALL__TOOL_INTERNAL_RETRY_NOT_INDEPENDENTLY_PROVED",
    disposition,
    durableTerminalAvailability:"NOT_CREATED_BY_EXACT_RULE180_EXCEPTION",
    futureDiagnosticSessionEquivalence:"NOT_ESTABLISHED",
    isErrorPresence:null,
    isErrorType:null,
    isErrorValue:null,
    kernelStateMutationRequested:true,
    kernelReuseDisposition,
    kind:"RULE181_RESET_ENVELOPE_OBSERVATION",
    nodeReplResetInvocationAttempted:true,
    nodeReplResetToolContactDisposition:resetToolContactDisposition,
    observedEnvelopeCanonicalAsciiJson:null,
    observedEnvelopeCanonicalByteCount:null,
    observedStructureCanonicalAsciiJson:null,
    observedStructureCanonicalByteCount:null,
    outerCellTerminationDisposition:"NOT_APPLICABLE_DIRECT_COMPLETION",
    orchestrationHostAndResetToolInternalEffects:"PROCESS_CREATION_TERMINATION_FILESYSTEM_OUTSIDE_ROOT_NETWORK_IPC_LOGGING_CACHE_CONFIGURATION_ENVIRONMENT_CREDENTIAL_EFFECTS_UNPROVED",
    outerSourceProcessLifecycleRequest:"ONLY_JS_RESET_KERNEL_STATE_MUTATION__UNDERLYING_PROCESS_CREATION_OR_TERMINATION_UNPROVED",
    postReturnInspectionWorkBound:"NOT_END_TO_END_BOUNDED__OWN_KEY_MATERIALIZATION_AND_PROXY_TRAPS_MAY_PRECEDE_COUNT_REFUSAL",
    resetCompletionPreemption:false,
    quarantineDisposition,
    resetDispatchDisposition,
    resetInvocationAttemptCount:1,
    resetResponseDisposition:responseDisposition,
    resetToolResponseContactDisposition,
    resetToolResponseIngressBound:"NONE__AUTOMATIC_RETURN_RECEPTION_UNBOUNDED__POST_RETURN_PROJECTION_BOUNDS_ONLY",
    resetToolResponseStructuralDisclosureDisposition:null,
    resetToolResponseTextPayloadCopied:false,
    resetToolResponseTextPayloadDisposition:"NOT_COPIED_UNLESS_EXACT_CLOSED_NONERROR_TEXT_CALLTOOLRESULT__EMPTY_STRING_MAY_STILL_BE_FULLY_INFERRED_FROM_ZERO_LENGTH",
    resetTargetBinding:"CURRENT_TOOL_ROUTE_ONLY_NO_STABLE_SESSION_ID",
    returnedValueInertBridgeAssumption:"INERT_JSON_LIKE_VALUES_AND_NO_PROXY_TRAPS__NOT_INDEPENDENTLY_PROVED",
    retryAllowed:false,
    schema,
    semanticResetDisposition:"UNINTERPRETED_NOT_CLAIMED",
    status,
    topLevelKeys:null,
    transcriptIdentityDisposition:"ROOT_CONTROLLED_EXACT_TRANSCRIPT_READBACK_AND_LATER_MEMORIALIZATION_REQUIRED",
  });
}
function emit(value){
  const output=asciiJson(value);
  if(output.length>limits.canonicalOutputBytes)return false;
  text(output);
  return true;
}
let resetResult;
try{
  resetResult=await tools.mcp__node_repl__js_reset({});
}catch{
  emit(fixed("REFUSED","RESET_DISPATCH_FAILED_OR_RESULT_UNAVAILABLE","UNAVAILABLE_OR_THROWN",KERNEL_UNCONFIRMED,"REQUIRED_PENDING_DIRECT_USER_RESOLUTION","INVOCATION_ATTEMPTED_RESULT_UNAVAILABLE_DISPATCH_UNCONFIRMED","NO_RESPONSE_AVAILABLE_OR_THROWN__CONTACT_UNCONFIRMED","INVOCATION_ATTEMPTED__TOOL_CONTACT_AND_DISPATCH_UNCONFIRMED"));
  exit();
}
let structureJson;
try{
  const state={nodes:0,seen:new WeakSet(),totalStringCodeUnits:0};
  structureJson=asciiJson(describe(resetResult,0,state));
  if(structureJson.length>limits.canonicalStructureBytes)throw new Error("STRUCTURE_OUTPUT_LIMIT");
}catch{
  emit(fixed("REFUSED","RESET_ENVELOPE_CAPTURE_REFUSED","RETURNED_BUT_UNSAFE_OVERSIZE_NONJSON_OR_AMBIGUOUS",KERNEL_UNCONFIRMED,"REQUIRED_PENDING_DIRECT_USER_RESOLUTION"));
  exit();
}
const closed=captureClosedTextCallToolResult(resetResult);
if(closed!==null&&closed.failedResponse===true){
  const failed=fixed("REFUSED","RESET_RESPONSE_FAILED_OR_AMBIGUOUS","POST_RETURN_GENERIC_STRUCTURE_VALIDATION_PASSED__EXPLICIT_ISERROR_TRUE_DISCLOSED__INGRESS_UNBOUNDED",KERNEL_UNCONFIRMED,"REQUIRED_PENDING_DIRECT_USER_RESOLUTION","ONE_APPLICATION_LEVEL_CALL_RETURNED","RETURNED_RESPONSE__BOUNDED_POST_RETURN_STRUCTURE_PROJECTION_ONLY__INGRESS_UNBOUNDED");
  failed.isErrorPresence=closed.isErrorPresence;
  failed.isErrorType="boolean";
  failed.isErrorValue=closed.isErrorValue;
  failed.observedStructureCanonicalAsciiJson=structureJson;
  failed.observedStructureCanonicalByteCount=structureJson.length;
  failed.resetToolResponseStructuralDisclosureDisposition="BOUNDED_UNTRUSTED_KEY_NAMES_KINDS_CARDINALITIES_STRING_LENGTHS_AND_EXACT_ISERROR_TRUE_DISCLOSED__OTHER_BOOLEAN_NUMBER_AND_NONEMPTY_STRING_SCALAR_PAYLOADS_NOT_COPIED__NULL_VALUES_EMPTY_STRINGS_AND_EMPTY_COLLECTION_SHAPES_FULLY_DISCLOSED_BY_KIND_LENGTH_OR_CARDINALITY__CONTEXTUAL_BRANCH_INFERENCES_POSSIBLE";
  failed.topLevelKeys=closed.topLevelKeys;
  if(!emit(failed))emit(fixed("REFUSED","RESET_ENVELOPE_CAPTURE_REFUSED","RETURNED_RESPONSE_INSPECTION_COMPLETED_BUT_OUTER_OUTPUT_EXCEEDED_BOUND__DISCLOSURE_WITHHELD",KERNEL_UNCONFIRMED,"REQUIRED_PENDING_DIRECT_USER_RESOLUTION","ONE_APPLICATION_LEVEL_CALL_RETURNED","RETURNED_RESPONSE__POST_RETURN_INSPECTION_COMPLETED__OUTER_OUTPUT_REFUSED__INGRESS_UNBOUNDED"));
  exit();
}
if(closed!==null){
  let envelopeJson;
  try{
    envelopeJson=asciiJson(closed.projection);
    if(envelopeJson.length>limits.canonicalEnvelopeBytes)throw new Error("ENVELOPE_LIMIT");
  }catch{
    emit(fixed("REFUSED","RESET_ENVELOPE_CAPTURE_REFUSED","RETURNED_CLOSED_PROJECTION_VALIDATED_BUT_CANONICAL_ENVELOPE_REFUSED",KERNEL_UNCONFIRMED,"REQUIRED_PENDING_DIRECT_USER_RESOLUTION","ONE_APPLICATION_LEVEL_CALL_RETURNED","RETURNED_RESPONSE__POST_RETURN_CLOSED_PROJECTION_VALIDATED__CANONICAL_ENVELOPE_REFUSED__INGRESS_UNBOUNDED"));
    exit();
  }
  const observed=fixed("OBSERVED","RESET_ENVELOPE_OBSERVED_CANDIDATE","POST_RETURN_BOUNDED_NONERROR_TEXT_CALLTOOLRESULT_PROJECTION_CAPTURED_UNTRUSTED_UNINTERPRETED__INGRESS_UNBOUNDED",KERNEL_RETURNED_UNPROVED,"TRANSCRIPT_CANDIDATE_RETURNED__NOT_ACCEPTED");
  observed.contentCardinality=closed.projection.content.length;
  observed.contentItemKeys=closed.contentItemKeys;
  observed.contentItemTypes=closed.projection.content.map((item)=>item.type);
  observed.isErrorPresence=closed.isErrorPresence;
  observed.isErrorType=closed.isErrorPresence?"boolean":"ABSENT";
  observed.isErrorValue=closed.isErrorPresence?closed.isErrorValue:null;
  observed.observedEnvelopeCanonicalAsciiJson=envelopeJson;
  observed.observedEnvelopeCanonicalByteCount=envelopeJson.length;
  observed.resetToolResponseTextPayloadCopied=true;
  observed.resetToolResponseTextPayloadDisposition="EXACT_BOUNDED_UNTRUSTED_UNINTERPRETED_JS_RESET_TOOL_RESPONSE_TEXT_PAYLOAD_COPIED__NO_SEMANTIC_OR_CONTROL_PLANE_PROVENANCE";
  observed.resetToolResponseContactDisposition="RETURNED_RESPONSE__BOUNDED_POST_RETURN_CLOSED_PROJECTION_ONLY__INGRESS_UNBOUNDED";
  observed.topLevelKeys=closed.topLevelKeys;
  if(!emit(observed))emit(fixed("REFUSED","RESET_ENVELOPE_CAPTURE_REFUSED","RETURNED_RESPONSE_INSPECTION_COMPLETED_BUT_OUTER_OUTPUT_EXCEEDED_BOUND__DISCLOSURE_WITHHELD",KERNEL_UNCONFIRMED,"REQUIRED_PENDING_DIRECT_USER_RESOLUTION","ONE_APPLICATION_LEVEL_CALL_RETURNED","RETURNED_RESPONSE__POST_RETURN_INSPECTION_COMPLETED__OUTER_OUTPUT_REFUSED__INGRESS_UNBOUNDED"));
}else{
  const withheld=fixed("STRUCTURE_ONLY","RESET_ENVELOPE_STRUCTURE_PROJECTION_OBSERVED_UNTRUSTED_METADATA","POST_RETURN_BOUNDED_GENERIC_STRUCTURE_PROJECTION_CAPTURED__UNTRUSTED_KEYS_TYPES_CARDINALITIES_AND_STRING_LENGTHS_DISCLOSED__BOOLEAN_NUMBER_AND_NONEMPTY_STRING_SCALAR_PAYLOADS_NOT_COPIED__NULL_VALUES_EMPTY_STRINGS_AND_EMPTY_COLLECTION_SHAPES_FULLY_DISCLOSED_BY_KIND_LENGTH_OR_CARDINALITY__CONTEXTUAL_BRANCH_INFERENCE_MAY_DISCLOSE_ISERROR_FALSE__INGRESS_UNBOUNDED",KERNEL_RETURNED_UNPROVED,"TRANSCRIPT_CANDIDATE_RETURNED__NOT_ACCEPTED");
  withheld.observedStructureCanonicalAsciiJson=structureJson;
  withheld.observedStructureCanonicalByteCount=structureJson.length;
  withheld.resetToolResponseContactDisposition="RETURNED_RESPONSE__BOUNDED_POST_RETURN_STRUCTURE_PROJECTION_ONLY__INGRESS_UNBOUNDED";
  withheld.resetToolResponseStructuralDisclosureDisposition="BOUNDED_UNTRUSTED_KEY_NAMES_KINDS_CARDINALITIES_AND_STRING_LENGTHS_DISCLOSED__BOOLEAN_NUMBER_AND_NONEMPTY_STRING_SCALAR_PAYLOADS_NOT_COPIED__NULL_VALUES_EMPTY_STRINGS_AND_EMPTY_COLLECTION_SHAPES_FULLY_DISCLOSED_BY_KIND_LENGTH_OR_CARDINALITY__CONTEXTUAL_BRANCH_INFERENCE_MAY_DISCLOSE_ISERROR_FALSE";
  if(!emit(withheld))emit(fixed("REFUSED","RESET_ENVELOPE_CAPTURE_REFUSED","RETURNED_RESPONSE_INSPECTION_COMPLETED_BUT_OUTER_OUTPUT_EXCEEDED_BOUND__DISCLOSURE_WITHHELD",KERNEL_UNCONFIRMED,"REQUIRED_PENDING_DIRECT_USER_RESOLUTION","ONE_APPLICATION_LEVEL_CALL_RETURNED","RETURNED_RESPONSE__POST_RETURN_INSPECTION_COMPLETED__OUTER_OUTPUT_REFUSED__INGRESS_UNBOUNDED"));
}'''
RULE181_OUTER_SOURCE_IDENTITY = (
    18_029,
    "CCB28CF91C65784FB884F9A07A73E43FF6F518EB3BF084324D5FA497E959F2B6",
)
RULE181_PLAN_EXPECTED = {
    "action_id": RULE181_ACTION_ID,
    "action_kind": "RULE181_JS_RESET_ENVELOPE_OBSERVATION",
    "action_classification": "SUI_GENERIS_DIRECT_USER_AUTHORIZED_RULE180_NON_TIERED_CONTROL_PLANE_OBSERVATION_EXCEPTION__SOLE_ACTION_ID_AND_ATTEMPT__NOT_TIER1_TIER2_OR_TIER3_PRECEDENT_OR_CREDIT",
    "action_or_evidence_root": "NONE__WAIVED_BY_EXACT_RULE180_EXCEPTION__NO_PROJECT_LOCAL_EXECUTION_NAMESPACE_MAY_BE_CREATED",
    "assurance": "TRANSCRIPT_ONLY_RESET_ENVELOPE_OBSERVATION / REDUCED_ASSURANCE / SELF_REPORTED_ORCHESTRATOR_RESPONSE / NOT_PROJECT_LOCAL_DURABLE_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_RULE10_OR_RULE149_SUCCESS / NOT_RULE2_EVIDENCE / NOT_PHASE3_OR_PHASE4_CREDIT / NOT_ACCEPTED",
    "attempt": RULE181_ATTEMPT,
    "authority_basis": "ONLY_EXACT_DIRECT_RULE180_ACCEPTANCE_PLUS_SEPARATE_EXACT_DIRECT_RULE181_EXECUTION_AUTHORITY__RULE149_DELEGATION_ALONE_INSUFFICIENT",
    "authority_consumption_boundary": "FIRST_EXACT_FUNCTIONS_EXEC_DISPATCH_CONTAINING_ACCEPTED_RULE181_OUTER",
    "authority_on_outer_ambiguity": "CONSERVATIVELY_EXHAUSTED_NO_RETRY",
    "caller_dispatch_count": 0,
    "canonical_envelope_byte_ceiling": 1024,
    "canonical_output_byte_ceiling": 6144,
    "canonical_structure_byte_ceiling": 1024,
    "content_item_ceiling": 4,
    "concurrent_node_repl_reset_or_caller_use_assumption": "ABSENT_DURING_RULE181_ACTION__NOT_INDEPENDENTLY_ENFORCED",
    "controller_serial_execution_contract": "NO_PARALLEL_ROOT_SUBAGENT_TOOL_RESET_CALLER_OR_OTHER_ACTIVITY_FROM_FINAL_PREFLIGHT_THROUGH_DIRECT_RESULT_OR_SOLE_WAIT_RETURN__SOLE_FUNCTIONS_EXEC_THEN_ONLY_CONDITIONAL_ONE_FUNCTIONS_WAIT",
    "controller_parallel_activity_count": 0,
    "controller_result_inspection_scope": "ONLY_CLASSIFY_FUNCTIONS_EXEC_DISPATCH_FAILURE_DIRECT_COMPLETION_OR_EXACT_VALID_YIELDED_CELL_ID__FOR_DIRECT_COMPLETION_EXTRACT_ONLY_ONE_EXACT_TEXT_ITEM_AND_APPLY_FROZEN_BOUNDED_VALIDATOR__ONLY_AFTER_VALIDATOR_SUCCESS_RETAIN_THAT_EXACT_CANONICAL_ASCII_TEXT_AT_MOST_6144_BYTES_UNCHANGED_IN_ROOT_CONVERSATION_CONTEXT_FOR_THE_SOLE_LATER_RULE182_TRANSPORT__FOR_YIELD_PASS_ONLY_THE_EXACT_CELL_ID_TO_ONE_TERMINATE_TRUE_WAIT_AND_ACCEPT_NO_YIELDED_OR_WAIT_TEXT_STATUS_OR_COMPLETION_CLAIM__ALL_OTHER_WRAPPER_ERROR_WARNING_TRUNCATION_EXTRA_OR_AMBIGUOUS_MATERIAL_REJECTED_AND_INELIGIBLE_FOR_PROJECT_PERSISTENCE",
    "diagnostic_contact_requested_by_outer_source": False,
    "direct_rule180_acceptance_phrase": "Accept Rule 180 exact sole nonprecedential transcript-only Rule 181 js_reset envelope-observation Rules 10 and 149 plus hard-isolation untrusted-response-material exception governance snapshot.",
    "direct_rule180_acceptance_required": True,
    "direct_rule180_acceptance_executes_rule181": False,
    "direct_rule181_execution_phrase": "Execute Rule 181 exact accepted one-shot transcript-only js_reset envelope-observation ActionId 6f4b2d918ce30a75b1e684f2d9037ac8 attempt-000001.",
    "direct_rule181_execution_required": True,
    "dispatch_retry_disposition": "ONE_APPLICATION_LEVEL_CALL__TOOL_INTERNAL_RETRY_NOT_INDEPENDENTLY_PROVED",
    "disposition": "AUTHORITY_CONSUMED / ATTEMPT_EXHAUSTED / NO_RETRY / NO_CALLER / NO_DIAGNOSTIC_REVIEW / NO_RULE2_PHASE3_OR_PHASE4_CREDIT",
    "durable_terminal_availability": "NOT_CREATED_BY_EXACT_RULE180_EXCEPTION",
    "evidence_use": "CANDIDATE_INPUT_ONLY_TO_LATER_SEPARATELY_FROZEN_REVIEWED_AND_DIRECTLY_ACCEPTED_STATIC_GOVERNANCE_SNAPSHOT",
    "evidence_order": [
        "FREEZE_EXACT_RULE180_AMENDMENT_RULE181_PLAN_AND_OUTER_SOURCE_IDENTITIES",
        "COMPLETE_FRESH_INDEPENDENT_REVIEWS_WITH_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3",
        "COMPLETE_ROOT_CONTROLLED_STATIC_FINAL_READBACK",
        "OBTAIN_EXACT_DIRECT_RULE180_ACCEPTANCE__DO_NOT_EXECUTE",
        "REVERIFY_RULE180_EFFECTIVE_PLAN_SOURCE_NO_DRIFT_ATTEMPT_UNUSED_AND_NO_CONCURRENT_ROUTE_USE_ASSUMPTION",
        "OBTAIN_SEPARATE_EXACT_DIRECT_RULE181_EXECUTION_AUTHORITY",
        "DISPATCH_EXACTLY_ONE_FUNCTIONS_EXEC_WITH_THE_EXACT_ACCEPTED_OUTER_SOURCE__AUTHORITY_AND_ATTEMPT_EXHAUST_HERE",
        "IF_DIRECTLY_COMPLETED_VALIDATE_ONLY_THE_EXACT_ONE_TEXT_CANONICAL_TRANSCRIPT_PROJECTION__ZERO_WAIT",
        "IF_YIELDED_WITH_VALID_CELL_ID_ATTEMPT_EXACTLY_ONE_TERMINATING_FUNCTIONS_WAIT__ACCEPT_NO_YIELDED_OR_WAIT_TEXT",
        "ROOT_CLASSIFIES_EXACT_OUTCOME_AND_PERMANENTLY_CLOSES_GOVERNANCE_ATTEMPT_NO_RETRY",
        "IF_AND_ONLY_IF_DIRECT_TRANSCRIPT_VALIDATION_SUCCEEDED_RETAIN_THE_EXACT_CANONICAL_ASCII_LINE_AT_MOST_6144_BYTES_UNCHANGED_ONLY_IN_ROOT_CONVERSATION_CONTEXT_FOR_THE_SOLE_LATER_RULE182_STATIC_TRANSPORT__BEGIN_EXCLUSIVE_ROOT_STATIC_BRIDGE_WINDOW_WITH_NO_SUBAGENT_FORK_PARALLEL_OR_UNRELATED_ACTIVITY__CONTEXT_LOSS_PROPAGATION_OR_AMBIGUITY_MAKES_IDENTITY_UNAVAILABLE",
        "DURING_THAT_EXCLUSIVE_STATIC_BRIDGE_WINDOW_PRECHECK_ABSENT_NONREPARSE_PATH_AND_PRECOMPARE_PROPOSED_PAYLOAD_TO_ORIGINAL__TRANSCRIBE_THAT_EXACT_LINE_ONCE_BY_CREATE_ONCE_APPLY_PATCH_INTO_THE_EXACT_RULE182_PATH_AND_MARKERS__ROOT_COMPARE_BYTE_FOR_BYTE_TO_ORIGINAL_DIRECT_TEXT__READ_ONLY_EXTRACT_REAPPLY_FROZEN_VALIDATOR_AND_ONLY_THEN_COMPUTE_UTF8_BYTE_COUNT_AND_UPPERCASE_SHA256__ANY_FAILURE_OR_PATH_CONTAINMENT_UNCERTAINTY_MAKES_IDENTITY_UNAVAILABLE_WITH_NO_RETRY_OR_REPAIR_IN_PLACE_CLAIM",
        "FREEZE_REVIEW_ROOT_READBACK_AND_DIRECTLY_ACCEPT_SEPARATE_RULE182_EXACT_TRANSCRIPT_OR_UNAVAILABILITY_MEMORIALIZATION_WITH_NO_RETROACTIVE_CREDIT__RULE182_CANDIDATE_REMAINS_NOT_ACCEPTED_UNTIL_THEN",
        "ONLY_AFTER_RULE182_EFFECTIVE_AND_AFFIRMATIVE_PROOF_THAT_NO_PRIOR_OUTER_CELL_OR_NESTED_RESET_CAN_REMAIN_ACTIVE_MAY_A_FRESH_RULE183_DIAGNOSTIC_REVIEW_PLAN_BE_FROZEN__OTHERWISE_DIRECT_USER_RESOLUTION_REQUIRED",
    ],
    "exception_lifetime": "RULE181_ACTION_EXCEPTION_ONLY__ONLY_THIS_ACTION_ID_AND_ATTEMPT__SELF_EXHAUSTS_AT_FIRST_OUTER_DISPATCH__NEVER_RENEWABLE_REUSABLE_OR_PRECEDENTIAL_BY_INFERENCE__ANY_VALIDATOR_SUCCESS_DERIVED_POST_ACTION_STATIC_BRIDGE_HAS_THE_SEPARATE_NARROW_LIFETIME_EXACTLY_BOUND_BELOW",
    "exception_precedential": False,
    "exception_waivers": [
        "RULE10_EXECUTION_ACTION_AND_EVIDENCE_NAMESPACE_WAIVED__STATIC_CREATE_ONCE_PLAN_PATH_IS_NOT_AN_EXECUTION_NAMESPACE",
        "RULE10_PROJECT_LOCAL_DURABLE_TERMINAL_PUBLISHER_TERMINAL_FILE_FAILURE_CAPTURE_AND_FINAL_TERMINAL_FILE_READBACK_WAIVED__ONE_EXACT_ROOT_DIRECT_COMPLETION_TRANSCRIPT_READBACK_OR_CONTROLLER_BOUNDED_REJECTED_MATERIAL_OR_UNAVAILABILITY_CLASSIFICATION_SUBSTITUTES_FOR_GOVERNANCE_ATTEMPT_CLOSURE_ONLY",
        "RULE10_BOUNDED_EFFECTS_WAIVED_ONLY_FOR_COMPLETE_OUTER_FUNCTIONS_EXEC_AND_CONDITIONAL_SOLE_FUNCTIONS_WAIT_WRAPPER_ERROR_YIELD_OR_RETURN_MATERIAL_INGRESS__AUTOMATIC_RESET_RESPONSE_INGRESS__PREVALIDATION_OWN_KEY_MATERIALIZATION__PROXY_TRAP_ABSENCE_UNPROVED__AND_ENUMERATED_ORCHESTRATION_RESET_TOOL_AND_TERMINATION_INTERNAL_EFFECTS_UNPROVED",
        "RULE10_HARD_DEADLINE_AND_PREEMPTION_WAIVED_ONLY_FOR_COMPLETE_OUTER_FUNCTIONS_EXEC_DISPATCH_AND_CELL_LIFECYCLE__NESTED_RESET__POST_RETURN_RESPONSE_INSPECTION_PROJECTION_CANONICAL_SERIALIZATION_AND_TRANSCRIPT_EMISSION__AND_CONDITIONAL_SOLE_FUNCTIONS_WAIT_TERMINATE_TRUE_REQUEST_AND_RETURN__SIXTY_SECOND_OUTER_YIELD_THRESHOLD_AND_ONE_SECOND_WAIT_YIELD_THRESHOLD_ARE_NOT_DEADLINES__ONE_TERMINATION_REQUEST__OUTER_CELL_AND_NESTED_RESET_CANCELLATION_UNPROVED",
        "RULE10_EVERY_TRANSPORT_FAILURE_TERMINALIZATION_WAIVED__OUTER_LOSS_AND_YIELD_CLOSE_ONLY_BY_ROOT_GOVERNANCE_CLASSIFICATION",
        "RULE149_FRESH_OPERATIONAL_ACTION_AND_EVIDENCE_NAMESPACE_WAIVED__STATIC_CREATE_ONCE_PLAN_PATH_IS_NOT_AN_EXECUTION_NAMESPACE",
        "RULE149_DURABLE_TERMINAL_EVIDENCE_FINAL_READBACK_AND_FAILURE_CAPTURE_WAIVED__ROOT_DIRECT_COMPLETION_TRANSCRIPT_OR_CONTROLLER_BOUNDED_REJECTED_MATERIAL_OR_UNAVAILABILITY_CLASSIFICATION_SUBSTITUTES_FOR_GOVERNANCE_ATTEMPT_CLOSURE_ONLY_ON_EVERY_BRANCH",
        "RULE149_BOUNDED_EFFECTS_DEADLINE_PREEMPTION_AND_EVERY_FAILURE_TERMINALIZATION_WAIVED_ONLY_TO_THE_SAME_COMPLETE_OUTER_FUNCTIONS_EXEC_CONDITIONAL_SOLE_FUNCTIONS_WAIT_NESTED_RESET_POST_RETURN_INSPECTION_AND_INTERNAL_EFFECT_EXTENT_ENUMERATED_IN_THE_RULE10_WAIVERS_ABOVE",
        "RULE149_ONE_SHOT_RESET_CONSUMPTION_BOUNDARY_REPLACED_ONLY_BY_FIRST_EXACT_FUNCTIONS_EXEC_DISPATCH_CONTAINING_ACCEPTED_RULE181_OUTER",
        "RULE10_ELIGIBLE_TIER2_OR_TIER3_ACTION_PREDICATE_WAIVED_ONLY_FOR_THIS_SUI_GENERIS_DIRECTLY_AUTHORIZED_RULE180_NON_TIERED_CONTROL_PLANE_OBSERVATION__NO_RULE149_DELEGATED_AUTHORITY_LABEL_OR_TIER_CREDIT",
        "RULE149_OTHERWISE_ELIGIBLE_TIER2_OR_TIER3_PREDICATE_AND_AMBIGUOUS_TIER_MANDATORY_STOP_WAIVED_ONLY_FOR_THIS_SUI_GENERIS_DIRECTLY_AUTHORIZED_RULE180_ACTION_AFTER_EXACT_RULE180_ACCEPTANCE_AND_SEPARATE_EXACT_RULE181_EXECUTION_AUTHORITY__ALL_OTHER_MANDATORY_STOPS_REMAIN",
        "HARD_ISOLATION_UNTRUSTED_OUTER_ORCHESTRATION_AND_RESET_CONTROL_PLANE_MATERIAL_ADMISSION__AUTOMATIC_UNBOUNDED_OR_UNPROVED_RECEIPT_OF_FUNCTIONS_EXEC_DIRECT_WRAPPER_ERROR_WARNING_YIELD_CELL_ID_OR_RETURN_MATERIAL__CONDITIONAL_FUNCTIONS_WAIT_WRAPPER_ERROR_STATUS_OR_RETURN_MATERIAL__AND_RESET_RESPONSE_MATERIAL__ONLY_AN_EXACT_VALID_YIELDED_CELL_ID_MAY_BE_REUSED_ONCE_AS_THE_SOLE_WAIT_TRANSPORT_IDENTIFIER__ONLY_BOUNDED_CANONICAL_DIRECT_COMPLETION_TEXT_MAY_ENTER_THE_FROZEN_VALIDATOR__ONLY_A_VALIDATOR_ACCEPTED_CANONICAL_ASCII_LINE_AT_MOST_6144_BYTES_MAY_THEN_REMAIN_UNCHANGED_IN_ROOT_CONVERSATION_CONTEXT_AND_LATER_BE_PROJECT_LOCALLY_PERSISTED_ONCE_THROUGH_THE_EXACT_RULE182_MARKER_TRANSPORT__RESET_STRUCTURE_DISCLOSURE_IS_LIMITED_TO_UNTRUSTED_TEXT_EXACT_TYPE_TEXT_OPTIONAL_ISERROR_FALSE_EXPLICIT_ISERROR_TRUE_KEY_NAMES_KINDS_CARDINALITIES_STRING_LENGTHS_NULL_VALUES_EMPTY_STRINGS_AND_EMPTY_COLLECTION_SHAPES__CONTROL_PLANE_PROVENANCE_UNPROVED__NO_PROJECT_LOCAL_RAW_REJECTED_YIELDED_WAIT_WRAPPER_OR_UNVALIDATED_MATERIAL_PERSISTENCE_EXCEPT_EXACT_CREATE_ONCE_POSTWRITE_DRIFT_OR_READBACK_FAILURE_MATERIAL_AT_THE_BOUND_RULE182_PATH_IS_RETAINED_AS_INELIGIBLE_FAILURE_MATERIAL_WITH_IDENTITY_UNAVAILABLE__NO_PATH_RESOLUTION_OPEN_METADATA_QUERY_PROVIDER_SOURCE_NETWORK_FILESYSTEM_DIAGNOSTIC_OR_FOLLOWUP_CONTACT_AUTHORIZED_EXCEPT_EXACT_IN_ROOT_PREWRITE_PATH_ABSENCE_AND_NONREPARSE_CHECKS_ONE_CREATE_ONCE_RULE182_APPLY_PATCH_MARKER_WRITE_AND_READ_ONLY_EXTRACTION_VALIDATION_AND_HASH_READBACK_EXPRESSLY_DEFINED_BY_THIS_PLAN",
        "HARD_ISOLATION_POST_RETURN_IN_MEMORY_INSPECTION_AND_LATER_RULE182_STATIC_BRIDGE_ADMISSION__ROOT_CONTROLLER_MAY_ONLY_CLASSIFY_FUNCTIONS_EXEC_FAILURE_DIRECT_COMPLETION_OR_EXACT_VALID_CELL_ID_YIELD_EXTRACT_ONE_EXACT_DIRECT_TEXT_ITEM_APPLY_THE_FROZEN_BOUNDED_VALIDATOR_RETAIN_ONLY_VALIDATOR_ACCEPTED_TEXT_UNCHANGED_IN_ROOT_CONVERSATION_CONTEXT_FOR_THE_SOLE_LATER_RULE182_TRANSPORT_OR_PASS_THAT_CELL_ID_ONCE_TO_TERMINATE_TRUE_WAIT_WHILE_ACCEPTING_NO_YIELDED_OR_WAIT_TEXT_STATUS_OR_COMPLETION_CLAIM__AFTER_RULE181_CLOSES_THE_DERIVED_STATIC_BRIDGE_MUST_PRECHECK_THE_EXACT_BOUND_PATH_ABSENT_AND_NONREPARSE_REQUIREMENTS_AND_ROOT_COMPARE_THE_PROPOSED_PATCH_PAYLOAD_LINE_BYTE_FOR_BYTE_TO_THE_RETAINED_ORIGINAL_DIRECT_TEXT_BEFORE_DISPATCH__ON_PRECHECK_MISMATCH_NO_WRITE__ONLY_THEN_MAY_ONE_CREATE_ONCE_APPLY_PATCH_TRANSCRIBE_THE_EXACT_START_MARKER_LF_VALIDATED_PAYLOAD_LINE_LF_END_MARKER_LF_BYTES_AT_THE_EXACT_BOUND_PATH__POSTWRITE_ROOT_MUST_COMPARE_EXTRACTED_BYTES_BYTE_FOR_BYTE_TO_THE_ORIGINAL_DIRECT_TEXT_AND_USE_READ_ONLY_IN_ROOT_EXTRACTION_FROZEN_VALIDATOR_REAPPLICATION_UTF8_BYTE_COUNT_AND_UPPERCASE_SHA256__APPLY_PATCH_ORCHESTRATION_FILE_WRITE_READBACK_AND_HASHING_EFFECTS_ARE_NOT_INDEPENDENTLY_ATTESTED__CONTEXT_LOSS_AMBIGUITY_PREWRITE_MISMATCH_EXTRA_MATERIAL_BOM_CR_LF_OR_VALIDATION_FAILURE_BEFORE_DISPATCH_MAKES_IDENTITY_UNAVAILABLE_WITH_NO_WRITE__COPY_DRIFT_EXTRA_MATERIAL_VALIDATION_FAILURE_OR_READBACK_FAILURE_AFTER_DISPATCH_RETAINS_INELIGIBLE_FAILURE_MATERIAL_AT_THE_EXACT_PATH_AND_MAKES_IDENTITY_UNAVAILABLE_WITH_NO_RULE181_RETRY_AND_NO_REPAIR_IN_PLACE_CLAIM__OUTER_SOURCE_MAY_ONLY_PERFORM_THE_EXACT_READ_ONLY_IN_MEMORY_OPERATIONS_IN_THE_ACCEPTED_SOURCE_IDENTITY_INCLUDING_ARRAY_ISARRAY_OBJECT_GETPROTOTYPEOF_REFLECT_OWNKEYS_OBJECT_KEYS_OBJECT_GETOWNPROPERTYDESCRIPTOR_DESCRIPTOR_DATA_VALUE_ARRAY_INDEX_TYPEOF_NUMBER_STRING_REGEX_CHARACTER_AND_WEAKSET_CYCLE_VALIDATION__JSON_STRINGIFY_AND_SORT_ONLY_ON_VALIDATED_KEY_SNAPSHOTS_OR_NEWLY_CONSTRUCTED_SANITIZED_PROJECTIONS__INERT_JSON_LIKE_BRIDGE_ASSUMPTION__PROXY_TRAP_GETTER_DESCRIPTOR_HOST_WEAKSET_AND_ORCHESTRATION_WRAPPER_EFFECTS_UNPROVED__STATIC_BRIDGE_SAME_ACCOUNT_CONCURRENT_MUTATION_ASSUMPTION_ABSENT_FROM_PRECHECK_THROUGH_POSTWRITE_READBACK_NOT_INDEPENDENTLY_ENFORCED__CONCURRENT_MUTATION_PROTECTION_FALSE__NONREPARSE_PRECHECK_NOT_RETAINED_HANDLE_CONTAINMENT__APPLY_PATCH_WORKSPACE_CONTAINMENT_EXPECTED_BUT_NOT_INDEPENDENTLY_ATTESTED__APPLY_PATCH_REPARSE_FOLLOWING_BEHAVIOR_UNPROVED__NO_SUBAGENT_FORK_PARALLEL_OR_UNRELATED_TOOL_ACTIVITY_FROM_VALIDATOR_SUCCESS_THROUGH_BRIDGE_EXHAUSTION__DETECTED_PREWRITE_PATH_REPARSE_IDENTITY_OR_PAYLOAD_DRIFT_REFUSES_WITH_ZERO_WRITE__POSTDISPATCH_DRIFT_OR_CONTAINMENT_UNCERTAINTY_MAPS_TO_INELIGIBLE_FAILURE_MATERIAL_OR_LOCATION_UNPROVED_AND_IDENTITY_UNAVAILABLE__NO_OUTSIDE_ROOT_WRITE_REQUESTED_OR_AUTHORIZED__NO_AUTHORITY_EXPANSION",
    ],
    "exception_unchanged_requirements": "EXCEPT_ONLY_THE_THIRTEEN_ENUMERATED_RULE10_RULE149_AND_HARD_ISOLATION_WAIVERS_ALL_OTHER_RULE8_RULE10_RULE149_IDENTITY_REVIEW_DIRECT_ACCEPTANCE_ONE_ATTEMPT_NO_FALLBACK_TRUTHFUL_LABELING_LATER_REVIEW_AND_MANDATORY_STOP_REQUIREMENTS_REMAIN_EFFECTIVE",
    "functions_exec_invocation_count": 1,
    "functions_exec_invocation_count_scope": "RULE181_OPERATIONAL_ACTION_ONLY__THE_LATER_RULE182_STATIC_APPLY_PATCH_TRANSCRIPTION_AND_READ_ONLY_IDENTITY_READBACK_ARE_SEPARATE_POST_ACTION_GOVERNANCE_PREPARATION_AND_DO_NOT_CREATE_A_SECOND_RULE181_FUNCTIONS_EXEC_OR_RESET_CONTACT",
    "functions_exec_direct_result_recognition": "EXPLICIT_SCRIPT_COMPLETED_RESULT_NOT_CELL_ID__OTHERWISE_ONLY_EXACT_VALID_RETURNED_CELL_ID_IS_YIELD",
    "functions_exec_max_output_tokens": 8192,
    "functions_exec_yield_time_ms": 60000,
    "functions_wait_after_yield_count": "ZERO_IF_INITIAL_EXEC_COMPLETES__EXACTLY_ONE_IF_INITIAL_EXEC_YIELDS_VALID_CELL_ID",
    "functions_wait_after_yield_count_ceiling": 1,
    "functions_wait_after_yield_cell_id": "EXACT_VALID_CELL_ID_RETURNED_BY_THE_SOLE_FUNCTIONS_EXEC_ONLY",
    "functions_wait_after_yield_max_tokens": 1024,
    "functions_wait_after_yield_terminate": True,
    "functions_wait_after_yield_yield_time_ms": 1000,
    "functions_wait_resume_or_second_call_count": 0,
    "future_diagnostic_session_equivalence": "NOT_ESTABLISHED",
    "generic_array_item_ceiling": 8,
    "generic_depth_ceiling": 4,
    "generic_key_byte_ceiling": 64,
    "generic_node_ceiling": 32,
    "generic_object_key_ceiling": 8,
    "generic_string_code_unit_ceiling": 512,
    "generic_total_string_code_unit_ceiling": 1024,
    "import_count": 0,
    "kernel_reuse_returned_response": "PROHIBITED__GOVERNANCE_ATTEMPT_CLOSED__UNDERLYING_RESET_KERNEL_AND_CELL_STATE_UNPROVED__FRESH_RESET_AND_NEW_AUTHORITY_REQUIRED",
    "kernel_reuse_unconfirmed": "PROHIBITED_PENDING_DIRECT_USER_RESOLUTION__UNDERLYING_RESET_KERNEL_AND_CELL_STATE_UNPROVED_NO_CALLER_LAUNCHED",
    "kernel_state_mutation_requested": True,
    "mode": "TRANSCRIPT_ONLY_JS_RESET_ENVELOPE_OBSERVATION",
    "network_contact_requested_by_outer_source": False,
    "node_repl_reset_invocation_attempt_count_ceiling": 1,
    "node_repl_reset_invocation_static_call_site_count": 1,
    "node_repl_reset_tool_contact_confirmation": "RESULT_DEPENDENT__CONFIRMED_ONLY_BY_RETURN__UNCONFIRMED_ON_THROW_OR_OUTER_LOSS",
    "node_repl_reset_tool_contact_requested": True,
    "observation_schema": "mrie.rule181.reset_envelope_observation.outer_result.v1",
    "outcome_codes": [
        "OUTER_CELL_YIELDED__TERMINATION_UNCONFIRMED__TRANSCRIPT_UNAVAILABLE",
        "OUTER_DIRECT_COMPLETION_NONCONFORMING_TRANSCRIPT",
        "OUTER_FUNCTIONS_EXEC_DISPATCH_OR_RESULT_UNAVAILABLE",
        "RESET_DISPATCH_FAILED_OR_RESULT_UNAVAILABLE",
        "RESET_ENVELOPE_CAPTURE_REFUSED",
        "RESET_ENVELOPE_OBSERVED_CANDIDATE",
        "RESET_ENVELOPE_STRUCTURE_PROJECTION_OBSERVED_UNTRUSTED_METADATA",
        "RESET_RESPONSE_FAILED_OR_AMBIGUOUS",
    ],
    "outcome_code_ownership": {
        "controller_only": [
            "OUTER_CELL_YIELDED__TERMINATION_UNCONFIRMED__TRANSCRIPT_UNAVAILABLE",
            "OUTER_DIRECT_COMPLETION_NONCONFORMING_TRANSCRIPT",
            "OUTER_FUNCTIONS_EXEC_DISPATCH_OR_RESULT_UNAVAILABLE",
        ],
        "source_emitted": [
            "RESET_DISPATCH_FAILED_OR_RESULT_UNAVAILABLE",
            "RESET_ENVELOPE_CAPTURE_REFUSED",
            "RESET_ENVELOPE_OBSERVED_CANDIDATE",
            "RESET_ENVELOPE_STRUCTURE_PROJECTION_OBSERVED_UNTRUSTED_METADATA",
            "RESET_RESPONSE_FAILED_OR_AMBIGUOUS",
        ],
    },
    "outer_cell_yield_policy": "EXACTLY_ONE_TERMINATING_WAIT_ONLY_FOR_EXACT_RETURNED_VALID_CELL_ID__NO_SECOND_WAIT_RESUME_OR_REUSE__NO_TRANSCRIPT_ACCEPTED_FROM_YIELDED_CELL_OR_WAIT",
    "outer_orchestration_assurance": "UNAUTHENTICATED_FUNCTIONS_EXEC_ORCHESTRATION / NOT_ACCEPTED_SUPERVISOR / NOT_INDEPENDENT_EVIDENCE_SOURCE",
    "outer_orchestration_material_ingress_bound": "NONE_INDEPENDENTLY_PROVED__FUNCTIONS_EXEC_MAX_OUTPUT_TOKENS_8192_AND_FUNCTIONS_WAIT_MAX_TOKENS_1024_ARE_REQUESTED_OUTPUT_CAPS_NOT_END_TO_END_WRAPPER_ERROR_OR_CONTROL_PLANE_INGRESS_PROOF",
    "outer_orchestration_material_policy": "AUTOMATIC_UNTRUSTED_FUNCTIONS_EXEC_AND_CONDITIONAL_WAIT_WRAPPER_ERROR_WARNING_YIELD_CELL_ID_STATUS_OR_RETURN_MATERIAL__ONLY_EXACT_DIRECT_COMPLETION_SINGLE_TEXT_CAN_BE_VALIDATED__ONLY_VALIDATOR_ACCEPTED_CANONICAL_ASCII_TEXT_AT_MOST_6144_BYTES_IS_ELIGIBLE_FOR_UNCHANGED_ROOT_CONVERSATION_RETENTION_AND_THE_SOLE_LATER_RULE182_MARKER_TRANSCRIPTION__ONLY_EXACT_VALID_YIELDED_CELL_ID_CAN_BE_USED_ONCE_AS_WAIT_TRANSPORT_IDENTIFIER__ALL_REJECTED_YIELDED_AND_WAIT_MATERIAL_INELIGIBLE_AS_TRANSCRIPT_EVIDENCE_AND_NOT_PROJECT_LOCALLY_PERSISTED",
    "outer_source_byte_count": RULE181_OUTER_SOURCE_IDENTITY[0],
    "outer_source_container_path": "tests/test_phase3d_rule99_public_official_document_text.py",
    "outer_source_extraction_contract": "EXACT_BYTES_AFTER_RULE181_OUTER_SOURCE_EQUALS_RB_TRIPLE_QUOTE_THROUGH_BYTE_BEFORE_CLOSING_TRIPLE_QUOTE__UTF8_NO_BOM_NO_TERMINAL_LF__NO_PREFIX_SUFFIX_OR_TRANSFORMATION",
    "outer_source_has_terminal_lf": False,
    "outer_source_sha256": RULE181_OUTER_SOURCE_IDENTITY[1],
    "outer_yield_threshold_is_deadline": False,
    "outside_root_data_contact_requested_by_outer_source": False,
    "phase3_or_phase4_credit": False,
    "plan_path": "reports/phase3d-rule99-public-official-document-text/plans/rule181-js-reset-envelope-observation/6f4b2d918ce30a75b1e684f2d9037ac8/attempt-000001/action-plan.json",
    "plan_schema": "mrie.rule181.reset_envelope_observation.plan.v1",
    "post_return_inspection_work_bound": "NOT_END_TO_END_BOUNDED__OWN_KEY_MATERIALIZATION_AND_PROXY_TRAPS_MAY_PRECEDE_COUNT_REFUSAL__ONLY_EMITTED_DISCLOSURE_IS_BOUNDED",
    "post_action_static_bridge_lifetime": "CREATED_IF_AND_ONLY_IF_THE_DIRECT_COMPLETION_TEXT_PASSES_THE_EXACT_FROZEN_VALIDATOR__RETAINS_ONLY_THAT_EXACT_CANONICAL_ASCII_LINE_AT_MOST_6144_BYTES_UNCHANGED_IN_ROOT_CONVERSATION_CONTEXT__SURVIVES_RULE181_CLOSE_SOLELY_FOR_ONE_LATER_CREATE_ONCE_RULE182_TRANSCRIPTION_ATTEMPT__WRITE_AUTHORITY_EXHAUSTS_AT_FIRST_APPLY_PATCH_DISPATCH_OR_ANY_CONTEXT_LOSS_AMBIGUITY_PREWRITE_MISMATCH_OR_INELIGIBILITY__AFTER_DISPATCH_ONLY_MANDATORY_READ_ONLY_EXTRACTION_COMPARISON_VALIDATION_HASHING_AND_FAILURE_CLASSIFICATION_SURVIVE__NEVER_RENEWABLE_REUSABLE_OR_PRECEDENTIAL__DOES_NOT_REVIVE_RULE181_AUTHORITY",
    "post_action_static_bridge_seriality": "FROM_VALIDATOR_SUCCESS_THROUGH_BRIDGE_EXHAUSTION_AND_IDENTITY_OR_FAILURE_CLASSIFICATION_ROOT_MUST_CREATE_OR_TRIGGER_NO_SUBAGENT_FORK_PARALLEL_ACTIVITY_RESET_CALLER_DIAGNOSTIC_OR_UNRELATED_TOOL_ACTIVITY__ONLY_EXACT_ROOT_CONVERSATION_RETENTION_BOUND_PRECHECKS_ONE_APPLY_PATCH_DISPATCH_AND_MANDATORY_READ_ONLY_EXTRACTION_COMPARISON_VALIDATION_HASHING_AND_CLASSIFICATION_ARE_ELIGIBLE__ANY_CONTEXT_PROPAGATION_CONTEXT_LOSS_CONCURRENT_ACTIVITY_OR_AMBIGUITY_EXHAUSTS_THE_BRIDGE_AND_MAKES_IDENTITY_UNAVAILABLE",
    "preflight": {
        "action_attempt_state": "SUPPORTED_UNUSED_BY_ROOT_CONTROLLED_ORCHESTRATION_HISTORY__NOT_INDEPENDENTLY_OR_DURABLY_PROVED__ANY_AMBIGUITY_REFUSES_BEFORE_DISPATCH",
        "concurrent_node_repl_reset_or_caller_use": "ASSUMED_ABSENT_DURING_RULE181_ACTION__NOT_INDEPENDENTLY_ENFORCED",
        "controller_seriality": "SOLE_ROOT_FUNCTIONS_EXEC_THEN_ONLY_CONDITIONAL_ONE_WAIT__NO_PARALLEL_TOOL_OR_SUBAGENT_ACTIVITY",
        "diagnostic_contact": "PROHIBITED",
        "execution_authority": "SEPARATE_EXACT_DIRECT_RULE181_EXECUTION_PHRASE_REQUIRED",
        "outside_root_path_or_data_contact": "PROHIBITED_EXCEPT_SOLE_AUTOMATIC_UNTRUSTED_OUTER_ORCHESTRATION_AND_RESET_CONTROL_PLANE_MATERIAL_ADMISSION__NO_PATH_RESOLUTION_OPEN_METADATA_QUERY_PROVIDER_SOURCE_NETWORK_FILESYSTEM_DIAGNOSTIC_OR_FOLLOWUP_CONTACT",
        "plan_state": "EXACT_CREATE_ONCE_PLAN_IDENTITY_REVERIFIED_NO_DRIFT",
        "project_local_execution_write": "PROHIBITED",
        "project_or_source_data_contact": "EXACT_READ_ONLY_IN_ROOT_GOVERNANCE_PLAN_AND_OUTER_SOURCE_IDENTITY_REVERIFICATION_REQUIRED__NO_MARKET_SOURCE_PROVIDER_DIAGNOSTIC_PROTECTED_DATA_OR_VENV_CONTACT",
        "prohibited_action_root_state": "EXACT_RULE181_ACTION_ROOT_ABSENT_BEFORE_EXECUTION_AND_MUST_REMAIN_ABSENT__ANY_PRESENCE_OR_CREATION_REFUSES",
        "protected_data_or_venv_contact": "PROHIBITED",
        "provider_or_network_contact": "PROHIBITED",
        "rule182_memorialization_path_state": "EXACT_BOUND_FUTURE_RULE182_MEMORIALIZATION_PATH_ABSENT_BEFORE_RULE181_AND_MUST_REMAIN_ABSENT_THROUGH_RULE181_CLOSE__ANY_PREEXISTING_OR_CONCURRENT_CREATION_MAKES_THE_LATER_STATIC_BRIDGE_INELIGIBLE",
        "review_state": "RULE180_FRESH_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3_AND_ROOT_READBACK_COMPLETE",
        "rule180_state": "EXACT_GOVERNANCE_SNAPSHOT_DIRECTLY_ACCEPTED_AND_EFFECTIVE",
        "source_state": "EXACT_OUTER_SOURCE_IDENTITY_REVERIFIED_NO_DRIFT",
        "timing": "COMPLETE_AFTER_RULE180_ACCEPTANCE_AND_BEFORE_PRESENTING_RULE181_EXECUTION_PHRASE",
    },
    "process_creation_or_termination_effect": "JS_RESET_KERNEL_STATE_MUTATION_REQUESTED__ON_YIELD_FUNCTIONS_WAIT_TERMINATE_TRUE_REQUESTS_OUTER_CELL_TERMINATION__ACTUAL_PROCESS_OR_CELL_TERMINATION_AND_NESTED_RESET_CANCELLATION_UNPROVED",
    "project_filesystem_contact_requested_by_outer_source": False,
    "project_filesystem_writes_requested_by_outer_source": 0,
    "protected_data_or_venv_contact_requested_by_outer_source": False,
    "reset_arguments": {},
    "reset_completion_preemption": False,
    "reset_dispatch_confirmation": "RESULT_DEPENDENT__UNCONFIRMED_ON_THROW_OR_OUTER_LOSS",
    "reset_invocation_attempt_count": "ZERO_OR_ONE__UNPROVED_IF_OUTER_RESULT_UNAVAILABLE__ONE_ONLY_IN_VALID_SOURCE_TRANSCRIPT",
    "reset_method": "tools.mcp__node_repl__js_reset",
    "reset_result_exact_projection_policy": "ONLY_EXACT_TOP_LEVEL_CONTENT_OPTIONAL_ISERROR_AND_EXACT_TEXT_TYPE_CONTENT_ITEMS",
    "reset_result_generic_projection_policy": "EMITTED_STRUCTURE_PROJECTION_BOUNDED__UNTRUSTED_KEY_NAMES_KINDS_CARDINALITIES_AND_STRING_LENGTHS_DISCLOSED__BOOLEAN_NUMBER_AND_NONEMPTY_STRING_SCALAR_PAYLOADS_NOT_COPIED__NULL_VALUES_EMPTY_STRINGS_AND_EMPTY_COLLECTION_SHAPES_FULLY_DISCLOSED__CONTEXTUAL_BRANCH_INFERENCE_MAY_DISCLOSE_ISERROR_FALSE__PREVALIDATION_WORK_UNBOUNDED",
    "reset_target_binding": "CURRENT_TOOL_ROUTE_ONLY_NO_STABLE_SESSION_ID",
    "reset_tool_and_orchestration_internal_effects": "PROCESS_CREATION_TERMINATION_FILESYSTEM_OUTSIDE_ROOT_NETWORK_IPC_LOGGING_CACHE_CONFIGURATION_ENVIRONMENT_CREDENTIAL_EFFECTS_UNPROVED",
    "reset_tool_response_ingress_bound": "NONE__AUTOMATIC_RETURN_RECEPTION_UNBOUNDED__POST_RETURN_PROJECTION_BOUNDS_ONLY",
    "returned_value_inert_bridge_assumption": "INERT_JSON_LIKE_VALUES_AND_NO_PROXY_TRAPS__NOT_INDEPENDENTLY_PROVED",
    "rejected_material_identity_policy": "RAW_REJECTED_YIELDED_WAIT_WRAPPER_OR_UNVALIDATED_MATERIAL_MUST_NOT_BE_PROJECT_LOCALLY_PERSISTED__BYTE_COUNT_AND_SHA256_ONLY_IF_EXACT_BOUNDED_IDENTITY_METADATA_IS_AUTOMATICALLY_AVAILABLE_WITHOUT_RAW_COPY_NEW_TOOL_CONTACT_OR_SEMANTIC_INSPECTION__OTHERWISE_RULE182_RECORDS_IDENTITY_UNAVAILABLE_AND_REASON__NO_RULE181_RETRY",
    "retry_allowed": False,
    "rule2_credit": False,
    "rule149_delegated_authority_used": False,
    "rule182_required_scope": "SOLE_EXACT_VALIDATED_TRANSCRIPT_OR_BOUNDED_REJECTED_MATERIAL_CLASSIFICATION_OR_UNAVAILABILITY_MEMORIALIZATION__OUTER_PLAN_SOURCE_IDENTITIES__COMPLETION_MODE__EXACT_ROOT_CONVERSATION_TO_MARKER_TRANSCRIPTION_DISPOSITION__EXCLUSIVE_ROOT_STATIC_BRIDGE_SERIALITY__BYTE_FOR_BYTE_PREWRITE_AND_POSTWRITE_ROOT_COMPARISON__MARKER_EXTRACTION_AND_FROZEN_VALIDATOR_REAPPLICATION__CANONICAL_UTF8_BYTE_COUNT_AND_UPPERCASE_SHA256_IF_ELIGIBLE__ROOT_CONTROLLED_TRANSCRIPTION_NOT_INDEPENDENT_ORIGIN_BINDING_LABEL__REJECTED_MATERIAL_COUNT_SHA256_AND_REASON_ONLY_IF_AVAILABLE_WITHOUT_PROJECT_LOCAL_RAW_PERSISTENCE__CONTEXT_LOSS_PROPAGATION_AMBIGUITY_COPY_DRIFT_EXTRA_MATERIAL_PATH_REPARSE_OR_CONTAINMENT_UNCERTAINTY_OR_VALIDATION_FAILURE_RECORDED_AS_IDENTITY_UNAVAILABLE_WITH_NO_RETRY_OR_REPAIR_IN_PLACE_CLAIM__APPLY_PATCH_ORCHESTRATION_IN_ROOT_WRITE_READBACK_HASHING_CONCURRENCY_AND_CONTAINMENT_ASSURANCE__ASSURANCE_WAIVERS_AND_OUTCOME__FRESH_REVIEWS_ROOT_READBACK_DIRECT_ACCEPTANCE__RULE182_STATIC_CANDIDATE_NOT_ACCEPTED_UNTIL_THEN__NO_RETROACTIVE_RULE10_RULE149_RULE2_PHASE_CREDIT",
    "rule183_diagnostic_review_plan_earliest_gate": "ONLY_AFTER_RULE182_DIRECTLY_ACCEPTED_AND_EFFECTIVE_AND_RULE182_AFFIRMATIVELY_ESTABLISHES_NO_PRIOR_OUTER_CELL_OR_NESTED_RESET_CAN_REMAIN_ACTIVE__OTHERWISE_DIRECT_USER_RESOLUTION_REQUIRED__NEW_ACTION_ID_RESET_PLAN_REVIEW_AND_DIRECT_AUTHORITY_REQUIRED",
    "semantic_reset_disposition": "UNINTERPRETED_NOT_CLAIMED",
    "source_or_provider_contact_requested_by_outer_source": False,
    "target_session_authentication": "NOT_INDEPENDENTLY_AUTHENTICATED",
    "tier1_authority_inferred": False,
    "termination_does_not_prove_reset_cancellation": True,
    "wait_result_validation": "NO_YIELDED_OR_WAIT_RESULT_TEXT_STATUS_OR_COMPLETION_CLAIM_ACCEPTED__EVERY_VALID_CELL_ID_YIELD_MAPS_TO_TERMINATION_UNCONFIRMED_AFTER_THE_SOLE_TERMINATE_TRUE_WAIT_REGARDLESS_OF_WAIT_RETURN__NESTED_RESET_CANCELLATION_ALWAYS_UNPROVED",
    "source_transcript_validation_contract": {
        "controller_validator": "ROOT_APPLIES_THIS_EXACT_DECLARATIVE_CLOSED_VALIDATOR_TO_THE_DIRECT_TOOL_RETURN_WITHOUT_PROJECT_RUNTIME_EXECUTION_OR_PROJECT_WRITE__ANY_VALIDATION_AMBIGUITY_REFUSES",
        "focused_reference_validator": "_validate_rule181_direct_transcript_candidate",
        "algorithm": [
            "REQUIRE_DIRECT_FUNCTIONS_EXEC_COMPLETION_NOT_CELL_ID_AND_EXACTLY_ONE_OUTER_TEXT_ITEM_WITH_NO_EXTRA_WARNING_TRUNCATION_OR_AMBIGUITY",
            "REQUIRE_ASCII_BYTES_NO_BOM_NO_CR_NO_LF_BYTE_COUNT_AT_MOST_6144_AND_NO_TERMINAL_LF",
            "PARSE_JSON_WITH_DUPLICATE_KEYS_REJECTED_AT_EVERY_DEPTH_AND_REQUIRE_EXACT_CANONICAL_ASCII_SORTED_KEY_COMPACT_ROUND_TRIP",
            "REQUIRE_EXACT_TOP_LEVEL_KEY_SET_TYPES_INVARIANT_VALUES_ACTION_ID_ATTEMPT_SCHEMA_ASSURANCE_AND_OUTER_AUTHORITY_BOUNDARY",
            "REQUIRE_EXACTLY_ONE_FROZEN_SOURCE_CODE_AND_ITS_EXACT_VARIANT_INVARIANTS__REJECT_CONTROLLER_ONLY_OR_UNKNOWN_CODE",
            "FOR_OBSERVED_ENVELOPE_PARSE_NESTED_CANONICAL_ASCII_JSON_REJECT_DUPLICATES_VERIFY_COUNT_1024_BYTE_CEILING_CLOSED_CONTENT_OPTIONAL_ISERROR_SHAPE_AND_ALL_TOP_LEVEL_CROSSBINDINGS",
            "FOR_OBSERVED_STRUCTURE_PARSE_NESTED_CANONICAL_ASCII_JSON_REJECT_DUPLICATES_VERIFY_COUNT_1024_BYTE_CEILING_RECURSIVE_FROZEN_STRUCTURE_GRAMMAR_AND_ALL_TOP_LEVEL_CROSSBINDINGS",
            "REJECT_EVERY_UNKNOWN_MISSING_WRONG_TYPED_NONCANONICAL_MISMATCHED_OR_UNPROVED_FIELD_AS_OUTER_DIRECT_COMPLETION_NONCONFORMING_TRANSCRIPT",
        ],
        "exact_top_level_keys_sorted": [
            "actionId",
            "assurance",
            "attempt",
            "authorityConsumed",
            "authorityConsumptionBoundary",
            "callerLaunchDisposition",
            "code",
            "concurrentNodeReplResetOrCallerUseAssumption",
            "contentCardinality",
            "contentItemKeys",
            "contentItemTypes",
            "directDiagnosticContactRequestedByOuterSource",
            "directNetworkContactRequestedByOuterSource",
            "directOutsideRootDataContactRequestedByOuterSource",
            "directProjectFilesystemContactRequestedByOuterSource",
            "directProjectFilesystemWritesRequestedByOuterSource",
            "directProtectedDataOrVenvContactRequestedByOuterSource",
            "directSourceOrProviderContactRequestedByOuterSource",
            "dispatchRetryDisposition",
            "disposition",
            "durableTerminalAvailability",
            "futureDiagnosticSessionEquivalence",
            "isErrorPresence",
            "isErrorType",
            "isErrorValue",
            "kernelReuseDisposition",
            "kernelStateMutationRequested",
            "kind",
            "nodeReplResetInvocationAttempted",
            "nodeReplResetToolContactDisposition",
            "observedEnvelopeCanonicalAsciiJson",
            "observedEnvelopeCanonicalByteCount",
            "observedStructureCanonicalAsciiJson",
            "observedStructureCanonicalByteCount",
            "orchestrationHostAndResetToolInternalEffects",
            "outerCellTerminationDisposition",
            "outerSourceProcessLifecycleRequest",
            "postReturnInspectionWorkBound",
            "quarantineDisposition",
            "resetCompletionPreemption",
            "resetDispatchDisposition",
            "resetInvocationAttemptCount",
            "resetResponseDisposition",
            "resetTargetBinding",
            "resetToolResponseContactDisposition",
            "resetToolResponseIngressBound",
            "resetToolResponseStructuralDisclosureDisposition",
            "resetToolResponseTextPayloadCopied",
            "resetToolResponseTextPayloadDisposition",
            "retryAllowed",
            "returnedValueInertBridgeAssumption",
            "schema",
            "semanticResetDisposition",
            "status",
            "topLevelKeys",
            "transcriptIdentityDisposition",
        ],
        "exact_invariant_values": {
            "actionId": "6f4b2d918ce30a75b1e684f2d9037ac8",
            "assurance": "TRANSCRIPT_ONLY_RESET_ENVELOPE_OBSERVATION / REDUCED_ASSURANCE / SELF_REPORTED_ORCHESTRATOR_RESPONSE / NOT_PROJECT_LOCAL_DURABLE_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_RULE10_OR_RULE149_SUCCESS / NOT_RULE2_EVIDENCE / NOT_PHASE3_OR_PHASE4_CREDIT / NOT_ACCEPTED",
            "attempt": "attempt-000001",
            "authorityConsumed": True,
            "authorityConsumptionBoundary": "FIRST_EXACT_FUNCTIONS_EXEC_DISPATCH_CONTAINING_ACCEPTED_RULE181_OUTER",
            "callerLaunchDisposition": "NOT_LAUNCHED",
            "concurrentNodeReplResetOrCallerUseAssumption": "ABSENT_DURING_RULE181_ACTION__NOT_INDEPENDENTLY_ENFORCED",
            "directDiagnosticContactRequestedByOuterSource": False,
            "directNetworkContactRequestedByOuterSource": False,
            "directOutsideRootDataContactRequestedByOuterSource": False,
            "directProjectFilesystemContactRequestedByOuterSource": False,
            "directProjectFilesystemWritesRequestedByOuterSource": 0,
            "directProtectedDataOrVenvContactRequestedByOuterSource": False,
            "directSourceOrProviderContactRequestedByOuterSource": False,
            "dispatchRetryDisposition": "ONE_APPLICATION_LEVEL_CALL__TOOL_INTERNAL_RETRY_NOT_INDEPENDENTLY_PROVED",
            "disposition": "AUTHORITY_CONSUMED / ATTEMPT_EXHAUSTED / NO_RETRY / NO_CALLER / NO_DIAGNOSTIC_REVIEW / NO_RULE2_PHASE3_OR_PHASE4_CREDIT",
            "durableTerminalAvailability": "NOT_CREATED_BY_EXACT_RULE180_EXCEPTION",
            "futureDiagnosticSessionEquivalence": "NOT_ESTABLISHED",
            "kernelStateMutationRequested": True,
            "kind": "RULE181_RESET_ENVELOPE_OBSERVATION",
            "nodeReplResetInvocationAttempted": True,
            "orchestrationHostAndResetToolInternalEffects": "PROCESS_CREATION_TERMINATION_FILESYSTEM_OUTSIDE_ROOT_NETWORK_IPC_LOGGING_CACHE_CONFIGURATION_ENVIRONMENT_CREDENTIAL_EFFECTS_UNPROVED",
            "outerCellTerminationDisposition": "NOT_APPLICABLE_DIRECT_COMPLETION",
            "outerSourceProcessLifecycleRequest": "ONLY_JS_RESET_KERNEL_STATE_MUTATION__UNDERLYING_PROCESS_CREATION_OR_TERMINATION_UNPROVED",
            "postReturnInspectionWorkBound": "NOT_END_TO_END_BOUNDED__OWN_KEY_MATERIALIZATION_AND_PROXY_TRAPS_MAY_PRECEDE_COUNT_REFUSAL",
            "resetCompletionPreemption": False,
            "resetInvocationAttemptCount": 1,
            "resetTargetBinding": "CURRENT_TOOL_ROUTE_ONLY_NO_STABLE_SESSION_ID",
            "resetToolResponseIngressBound": "NONE__AUTOMATIC_RETURN_RECEPTION_UNBOUNDED__POST_RETURN_PROJECTION_BOUNDS_ONLY",
            "returnedValueInertBridgeAssumption": "INERT_JSON_LIKE_VALUES_AND_NO_PROXY_TRAPS__NOT_INDEPENDENTLY_PROVED",
            "retryAllowed": False,
            "schema": "mrie.rule181.reset_envelope_observation.outer_result.v1",
            "semanticResetDisposition": "UNINTERPRETED_NOT_CLAIMED",
            "transcriptIdentityDisposition": "ROOT_CONTROLLED_EXACT_TRANSCRIPT_READBACK_AND_LATER_MEMORIALIZATION_REQUIRED",
        },
        "field_type_contract": {
            "always_boolean": ["authorityConsumed", "directDiagnosticContactRequestedByOuterSource", "directNetworkContactRequestedByOuterSource", "directOutsideRootDataContactRequestedByOuterSource", "directProjectFilesystemContactRequestedByOuterSource", "directProtectedDataOrVenvContactRequestedByOuterSource", "directSourceOrProviderContactRequestedByOuterSource", "kernelStateMutationRequested", "nodeReplResetInvocationAttempted", "resetCompletionPreemption", "resetToolResponseTextPayloadCopied", "retryAllowed"],
            "always_integer_not_boolean": ["directProjectFilesystemWritesRequestedByOuterSource", "resetInvocationAttemptCount"],
            "always_string": ["actionId", "assurance", "attempt", "authorityConsumptionBoundary", "callerLaunchDisposition", "code", "concurrentNodeReplResetOrCallerUseAssumption", "dispatchRetryDisposition", "disposition", "durableTerminalAvailability", "futureDiagnosticSessionEquivalence", "kernelReuseDisposition", "kind", "nodeReplResetToolContactDisposition", "orchestrationHostAndResetToolInternalEffects", "outerCellTerminationDisposition", "outerSourceProcessLifecycleRequest", "postReturnInspectionWorkBound", "quarantineDisposition", "resetDispatchDisposition", "resetResponseDisposition", "resetTargetBinding", "resetToolResponseContactDisposition", "resetToolResponseIngressBound", "resetToolResponseTextPayloadDisposition", "returnedValueInertBridgeAssumption", "schema", "semanticResetDisposition", "status", "transcriptIdentityDisposition"],
            "nullable_array": ["contentItemKeys", "contentItemTypes", "topLevelKeys"],
            "nullable_boolean": ["isErrorPresence", "isErrorValue"],
            "nullable_integer_not_boolean": ["contentCardinality", "observedEnvelopeCanonicalByteCount", "observedStructureCanonicalByteCount"],
            "nullable_string": ["isErrorType", "observedEnvelopeCanonicalAsciiJson", "observedStructureCanonicalAsciiJson", "resetToolResponseStructuralDisclosureDisposition"],
        },
        "common_null_observation_fields": [
            "contentCardinality",
            "contentItemKeys",
            "contentItemTypes",
            "isErrorPresence",
            "isErrorType",
            "isErrorValue",
            "observedEnvelopeCanonicalAsciiJson",
            "observedEnvelopeCanonicalByteCount",
            "observedStructureCanonicalAsciiJson",
            "observedStructureCanonicalByteCount",
            "resetToolResponseStructuralDisclosureDisposition",
            "topLevelKeys",
        ],
        "code_specific_invariants": {
            "RESET_DISPATCH_FAILED_OR_RESULT_UNAVAILABLE": {
                "exact": {"kernelReuseDisposition": "PROHIBITED_PENDING_DIRECT_USER_RESOLUTION__UNDERLYING_RESET_KERNEL_AND_CELL_STATE_UNPROVED_NO_CALLER_LAUNCHED", "nodeReplResetToolContactDisposition": "INVOCATION_ATTEMPTED__TOOL_CONTACT_AND_DISPATCH_UNCONFIRMED", "quarantineDisposition": "REQUIRED_PENDING_DIRECT_USER_RESOLUTION", "resetDispatchDisposition": "INVOCATION_ATTEMPTED_RESULT_UNAVAILABLE_DISPATCH_UNCONFIRMED", "resetResponseDisposition": "UNAVAILABLE_OR_THROWN", "resetToolResponseContactDisposition": "NO_RESPONSE_AVAILABLE_OR_THROWN__CONTACT_UNCONFIRMED", "resetToolResponseStructuralDisclosureDisposition": None, "resetToolResponseTextPayloadCopied": False, "resetToolResponseTextPayloadDisposition": "NOT_COPIED_UNLESS_EXACT_CLOSED_NONERROR_TEXT_CALLTOOLRESULT__EMPTY_STRING_MAY_STILL_BE_FULLY_INFERRED_FROM_ZERO_LENGTH", "status": "REFUSED"},
                "observation_fields": "ALL_COMMON_NULL",
            },
            "RESET_ENVELOPE_CAPTURE_REFUSED": {
                "allowed_response_and_contact_pairs": [
                    ["RETURNED_BUT_UNSAFE_OVERSIZE_NONJSON_OR_AMBIGUOUS", "RETURNED_RESPONSE_AVAILABLE__INGRESS_UNBOUNDED__POST_RETURN_PROJECTION_NOT_ESTABLISHED"],
                    ["RETURNED_RESPONSE_INSPECTION_COMPLETED_BUT_OUTER_OUTPUT_EXCEEDED_BOUND__DISCLOSURE_WITHHELD", "RETURNED_RESPONSE__POST_RETURN_INSPECTION_COMPLETED__OUTER_OUTPUT_REFUSED__INGRESS_UNBOUNDED"],
                    ["RETURNED_CLOSED_PROJECTION_VALIDATED_BUT_CANONICAL_ENVELOPE_REFUSED", "RETURNED_RESPONSE__POST_RETURN_CLOSED_PROJECTION_VALIDATED__CANONICAL_ENVELOPE_REFUSED__INGRESS_UNBOUNDED"],
                ],
                "exact": {"kernelReuseDisposition": "PROHIBITED_PENDING_DIRECT_USER_RESOLUTION__UNDERLYING_RESET_KERNEL_AND_CELL_STATE_UNPROVED_NO_CALLER_LAUNCHED", "nodeReplResetToolContactDisposition": "CONTACT_CONFIRMED_ONLY_BY_RETURNED_RESULT", "quarantineDisposition": "REQUIRED_PENDING_DIRECT_USER_RESOLUTION", "resetDispatchDisposition": "ONE_APPLICATION_LEVEL_CALL_RETURNED", "resetToolResponseStructuralDisclosureDisposition": None, "resetToolResponseTextPayloadCopied": False, "resetToolResponseTextPayloadDisposition": "NOT_COPIED_UNLESS_EXACT_CLOSED_NONERROR_TEXT_CALLTOOLRESULT__EMPTY_STRING_MAY_STILL_BE_FULLY_INFERRED_FROM_ZERO_LENGTH", "status": "REFUSED"},
                "observation_fields": "ALL_COMMON_NULL",
            },
            "RESET_RESPONSE_FAILED_OR_AMBIGUOUS": {
                "exact": {"contentCardinality": None, "contentItemKeys": None, "contentItemTypes": None, "isErrorPresence": True, "isErrorType": "boolean", "isErrorValue": True, "kernelReuseDisposition": "PROHIBITED_PENDING_DIRECT_USER_RESOLUTION__UNDERLYING_RESET_KERNEL_AND_CELL_STATE_UNPROVED_NO_CALLER_LAUNCHED", "nodeReplResetToolContactDisposition": "CONTACT_CONFIRMED_ONLY_BY_RETURNED_RESULT", "observedEnvelopeCanonicalAsciiJson": None, "observedEnvelopeCanonicalByteCount": None, "quarantineDisposition": "REQUIRED_PENDING_DIRECT_USER_RESOLUTION", "resetDispatchDisposition": "ONE_APPLICATION_LEVEL_CALL_RETURNED", "resetResponseDisposition": "POST_RETURN_GENERIC_STRUCTURE_VALIDATION_PASSED__EXPLICIT_ISERROR_TRUE_DISCLOSED__INGRESS_UNBOUNDED", "resetToolResponseContactDisposition": "RETURNED_RESPONSE__BOUNDED_POST_RETURN_STRUCTURE_PROJECTION_ONLY__INGRESS_UNBOUNDED", "resetToolResponseStructuralDisclosureDisposition": "BOUNDED_UNTRUSTED_KEY_NAMES_KINDS_CARDINALITIES_STRING_LENGTHS_AND_EXACT_ISERROR_TRUE_DISCLOSED__OTHER_BOOLEAN_NUMBER_AND_NONEMPTY_STRING_SCALAR_PAYLOADS_NOT_COPIED__NULL_VALUES_EMPTY_STRINGS_AND_EMPTY_COLLECTION_SHAPES_FULLY_DISCLOSED_BY_KIND_LENGTH_OR_CARDINALITY__CONTEXTUAL_BRANCH_INFERENCES_POSSIBLE", "resetToolResponseTextPayloadCopied": False, "resetToolResponseTextPayloadDisposition": "NOT_COPIED_UNLESS_EXACT_CLOSED_NONERROR_TEXT_CALLTOOLRESULT__EMPTY_STRING_MAY_STILL_BE_FULLY_INFERRED_FROM_ZERO_LENGTH", "status": "REFUSED"},
                "structure_fields": "REQUIRED_CANONICAL_GENERIC_STRUCTURE_WITH_COUNT_MATCH_AND_TOP_LEVEL_KEYS_CONTENT_ISERROR",
            },
            "RESET_ENVELOPE_OBSERVED_CANDIDATE": {
                "exact": {"kernelReuseDisposition": "PROHIBITED__GOVERNANCE_ATTEMPT_CLOSURE_REQUIRES_ROOT_OUTER_RESULT_VALIDATION__UNDERLYING_RESET_KERNEL_AND_CELL_STATE_UNPROVED", "nodeReplResetToolContactDisposition": "CONTACT_CONFIRMED_ONLY_BY_RETURNED_RESULT", "observedStructureCanonicalAsciiJson": None, "observedStructureCanonicalByteCount": None, "quarantineDisposition": "TRANSCRIPT_CANDIDATE_RETURNED__NOT_ACCEPTED", "resetDispatchDisposition": "ONE_APPLICATION_LEVEL_CALL_RETURNED", "resetResponseDisposition": "POST_RETURN_BOUNDED_NONERROR_TEXT_CALLTOOLRESULT_PROJECTION_CAPTURED_UNTRUSTED_UNINTERPRETED__INGRESS_UNBOUNDED", "resetToolResponseContactDisposition": "RETURNED_RESPONSE__BOUNDED_POST_RETURN_CLOSED_PROJECTION_ONLY__INGRESS_UNBOUNDED", "resetToolResponseStructuralDisclosureDisposition": None, "resetToolResponseTextPayloadCopied": True, "resetToolResponseTextPayloadDisposition": "EXACT_BOUNDED_UNTRUSTED_UNINTERPRETED_JS_RESET_TOOL_RESPONSE_TEXT_PAYLOAD_COPIED__NO_SEMANTIC_OR_CONTROL_PLANE_PROVENANCE", "status": "OBSERVED"},
                "envelope_fields": "REQUIRED_CANONICAL_CLOSED_TEXT_CALLTOOLRESULT_WITH_COUNT_MATCH_CONTENT_1_TO_4_AND_ALL_CONTENT_ISERROR_TOPLEVEL_CROSSBINDINGS",
            },
            "RESET_ENVELOPE_STRUCTURE_PROJECTION_OBSERVED_UNTRUSTED_METADATA": {
                "exact": {"contentCardinality": None, "contentItemKeys": None, "contentItemTypes": None, "isErrorPresence": None, "isErrorType": None, "isErrorValue": None, "kernelReuseDisposition": "PROHIBITED__GOVERNANCE_ATTEMPT_CLOSURE_REQUIRES_ROOT_OUTER_RESULT_VALIDATION__UNDERLYING_RESET_KERNEL_AND_CELL_STATE_UNPROVED", "nodeReplResetToolContactDisposition": "CONTACT_CONFIRMED_ONLY_BY_RETURNED_RESULT", "observedEnvelopeCanonicalAsciiJson": None, "observedEnvelopeCanonicalByteCount": None, "quarantineDisposition": "TRANSCRIPT_CANDIDATE_RETURNED__NOT_ACCEPTED", "resetDispatchDisposition": "ONE_APPLICATION_LEVEL_CALL_RETURNED", "resetResponseDisposition": "POST_RETURN_BOUNDED_GENERIC_STRUCTURE_PROJECTION_CAPTURED__UNTRUSTED_KEYS_TYPES_CARDINALITIES_AND_STRING_LENGTHS_DISCLOSED__BOOLEAN_NUMBER_AND_NONEMPTY_STRING_SCALAR_PAYLOADS_NOT_COPIED__NULL_VALUES_EMPTY_STRINGS_AND_EMPTY_COLLECTION_SHAPES_FULLY_DISCLOSED_BY_KIND_LENGTH_OR_CARDINALITY__CONTEXTUAL_BRANCH_INFERENCE_MAY_DISCLOSE_ISERROR_FALSE__INGRESS_UNBOUNDED", "resetToolResponseContactDisposition": "RETURNED_RESPONSE__BOUNDED_POST_RETURN_STRUCTURE_PROJECTION_ONLY__INGRESS_UNBOUNDED", "resetToolResponseStructuralDisclosureDisposition": "BOUNDED_UNTRUSTED_KEY_NAMES_KINDS_CARDINALITIES_AND_STRING_LENGTHS_DISCLOSED__BOOLEAN_NUMBER_AND_NONEMPTY_STRING_SCALAR_PAYLOADS_NOT_COPIED__NULL_VALUES_EMPTY_STRINGS_AND_EMPTY_COLLECTION_SHAPES_FULLY_DISCLOSED_BY_KIND_LENGTH_OR_CARDINALITY__CONTEXTUAL_BRANCH_INFERENCE_MAY_DISCLOSE_ISERROR_FALSE", "resetToolResponseTextPayloadCopied": False, "resetToolResponseTextPayloadDisposition": "NOT_COPIED_UNLESS_EXACT_CLOSED_NONERROR_TEXT_CALLTOOLRESULT__EMPTY_STRING_MAY_STILL_BE_FULLY_INFERRED_FROM_ZERO_LENGTH", "status": "STRUCTURE_ONLY", "topLevelKeys": None},
                "structure_fields": "REQUIRED_CANONICAL_GENERIC_STRUCTURE_WITH_COUNT_MATCH_AND_FROZEN_RECURSIVE_GRAMMAR",
            },
        },
        "nested_envelope_validation": "ASCII_CANONICAL_JSON_NO_DUPLICATES_AT_MOST_1024_BYTES__EXACT_KEYS_CONTENT_OPTIONAL_ISERROR__CONTENT_DENSE_ARRAY_1_TO_4__ITEM_EXACT_KEYS_TEXT_TYPE__TYPE_EXACT_TEXT__TEXT_STRING_SAFE_UTF16_CODE_UNITS_MAX_512_EACH_TOTAL_SOURCE_STRING_LIMIT_1024__ISERROR_ABSENT_OR_FALSE__ALL_METADATA_AND_COUNTS_CROSSBOUND",
        "nested_structure_validation": "ASCII_CANONICAL_JSON_NO_DUPLICATES_AT_MOST_1024_BYTES__RECURSIVE_DEPTH_MAX_4_NODES_MAX_32__NULL_BOOLEAN_NUMBER_STRING_ARRAY_OBJECT_EXACT_KIND_SPECIFIC_KEYS__FINITE_NUMBER_SHAPE_ONLY_NO_VALUE__STRING_LENGTH_ONLY_MAX_512__ARRAY_ITEMS_MAX_8_AND_LENGTH_MATCH__OBJECT_SORTED_SAFE_KEYS_MAX_8_MEMBERS_MATCH__DISCLOSED_STRING_LENGTH_AND_KEY_TOTAL_MAX_1024__NO_UNKNOWN_KEYS",
    },
    "outcome_matrix": [
        {
            "authority": "CONSERVATIVELY_CONSUMED_AT_OUTER_DISPATCH",
            "cell_and_kernel_reuse": "PROHIBITED_PENDING_DIRECT_USER_RESOLUTION__STATE_UNPROVED",
            "code": "OUTER_FUNCTIONS_EXEC_DISPATCH_OR_RESULT_UNAVAILABLE",
            "evidence_eligibility": "RULE182_FAILURE_OR_UNAVAILABILITY_MEMORIALIZATION_INPUT_ONLY",
            "reset_contact_and_dispatch": "UNPROVED",
            "retry": False,
            "status": "GOVERNANCE_ATTEMPT_CLOSED__UNDERLYING_RESET_KERNEL_AND_CELL_STATE_UNPROVED",
            "transcript": "UNAVAILABLE",
            "trigger": "FUNCTIONS_EXEC_DISPATCH_THROW_ERROR_LOSS_NO_COMPLETE_RESULT_OR_NO_VALID_CELL_ID",
            "wait": "PROHIBITED_WITHOUT_VALID_YIELDED_CELL_ID",
        },
        {
            "authority": "CONSUMED_AT_OUTER_DISPATCH",
            "cell_and_kernel_reuse": "PROHIBITED__STATE_UNPROVED",
            "code": "OUTER_DIRECT_COMPLETION_NONCONFORMING_TRANSCRIPT",
            "evidence_eligibility": "RULE182_REJECTED_TRANSCRIPT_FAILURE_MATERIAL_INPUT_ONLY",
            "reset_contact_and_dispatch": "UNPROVED",
            "retry": False,
            "status": "GOVERNANCE_ATTEMPT_CLOSED__DIRECT_RESULT_REJECTED",
            "transcript": "INELIGIBLE_MALFORMED_EXTRA_TRUNCATED_UNKNOWN_OR_AMBIGUOUS",
            "trigger": "DIRECT_COMPLETION_WITH_NONEXACT_TRANSCRIPT",
            "wait": "PROHIBITED",
        },
        {
            "authority": "CONSUMED_AT_OUTER_DISPATCH",
            "cell_and_kernel_reuse": "PROHIBITED_PENDING_DIRECT_USER_RESOLUTION__CELL_RESET_AND_KERNEL_STATE_UNPROVED",
            "code": "OUTER_CELL_YIELDED__TERMINATION_UNCONFIRMED__TRANSCRIPT_UNAVAILABLE",
            "evidence_eligibility": "RULE182_UNRESOLVED_CELL_STATUS_INPUT_ONLY__NO_TRANSCRIPT_EVIDENCE",
            "reset_contact_and_dispatch": "UNPROVED",
            "retry": False,
            "status": "GOVERNANCE_ATTEMPT_CLOSED__UNDERLYING_RESET_KERNEL_AND_CELL_STATE_UNPROVED",
            "transcript": "PERMANENTLY_UNAVAILABLE_BY_CONTRACT",
            "trigger": "ANY_VALID_CELL_ID_YIELD_AFTER_THE_SOLE_TERMINATE_TRUE_WAIT_REGARDLESS_OF_WAIT_RETURN",
            "wait": "EXACTLY_ONE_TERMINATE_TRUE_MAX_TOKENS_1024_YIELD_TIME_MS_1000__NO_YIELDED_OR_WAIT_TEXT_STATUS_OR_COMPLETION_CLAIM_ACCEPTED__NO_SECOND_WAIT_TERMINATION_RESUME_OR_REUSE",
        },
        {
            "authority": "CONSUMED_AT_OUTER_DISPATCH",
            "cell_and_kernel_reuse": "PROHIBITED__UNDERLYING_STATE_UNPROVED",
            "code": "RESET_DISPATCH_FAILED_OR_RESULT_UNAVAILABLE",
            "evidence_eligibility": "RULE182_TRANSCRIPT_CANDIDATE_INPUT_ONLY",
            "reset_contact_and_dispatch": "INVOCATION_ATTEMPT_SELF_REPORTED__CONTACT_AND_DISPATCH_UNCONFIRMED",
            "retry": False,
            "status": "TRANSCRIPT_CANDIDATE_RETURNED__NOT_ACCEPTED",
            "transcript": "ELIGIBLE_ONLY_AFTER_EXACT_DIRECT_COMPLETION_VALIDATION",
            "trigger": "EXACT_VALID_SOURCE_TRANSCRIPT_WITH_MATCHING_CODE",
            "wait": "PROHIBITED",
        },
        {
            "authority": "CONSUMED_AT_OUTER_DISPATCH",
            "cell_and_kernel_reuse": "PROHIBITED__UNDERLYING_STATE_UNPROVED",
            "code": "RESET_ENVELOPE_CAPTURE_REFUSED",
            "evidence_eligibility": "RULE182_TRANSCRIPT_CANDIDATE_INPUT_ONLY",
            "reset_contact_and_dispatch": "ONE_APPLICATION_LEVEL_CALL_RETURNED__SEMANTIC_RESET_UNCLAIMED",
            "retry": False,
            "status": "TRANSCRIPT_CANDIDATE_RETURNED__NOT_ACCEPTED",
            "transcript": "ELIGIBLE_ONLY_AFTER_EXACT_DIRECT_COMPLETION_VALIDATION",
            "trigger": "EXACT_VALID_SOURCE_TRANSCRIPT_WITH_MATCHING_CODE",
            "wait": "PROHIBITED",
        },
        {
            "authority": "CONSUMED_AT_OUTER_DISPATCH",
            "cell_and_kernel_reuse": "PROHIBITED__UNDERLYING_STATE_UNPROVED",
            "code": "RESET_RESPONSE_FAILED_OR_AMBIGUOUS",
            "evidence_eligibility": "RULE182_TRANSCRIPT_CANDIDATE_INPUT_ONLY",
            "reset_contact_and_dispatch": "ONE_APPLICATION_LEVEL_CALL_RETURNED__SEMANTIC_RESET_UNCLAIMED",
            "retry": False,
            "status": "TRANSCRIPT_CANDIDATE_RETURNED__NOT_ACCEPTED",
            "transcript": "ELIGIBLE_ONLY_AFTER_EXACT_DIRECT_COMPLETION_VALIDATION",
            "trigger": "EXACT_VALID_SOURCE_TRANSCRIPT_WITH_MATCHING_CODE",
            "wait": "PROHIBITED",
        },
        {
            "authority": "CONSUMED_AT_OUTER_DISPATCH",
            "cell_and_kernel_reuse": "PROHIBITED__UNDERLYING_STATE_UNPROVED",
            "code": "RESET_ENVELOPE_OBSERVED_CANDIDATE",
            "evidence_eligibility": "RULE182_UNTRUSTED_TEXT_TRANSCRIPT_CANDIDATE_INPUT_ONLY",
            "reset_contact_and_dispatch": "ONE_APPLICATION_LEVEL_CALL_RETURNED__SEMANTIC_RESET_UNCLAIMED",
            "retry": False,
            "status": "TRANSCRIPT_CANDIDATE_RETURNED__NOT_ACCEPTED",
            "transcript": "ELIGIBLE_ONLY_AFTER_EXACT_DIRECT_COMPLETION_VALIDATION",
            "trigger": "EXACT_VALID_SOURCE_TRANSCRIPT_WITH_MATCHING_CODE",
            "wait": "PROHIBITED",
        },
        {
            "authority": "CONSUMED_AT_OUTER_DISPATCH",
            "cell_and_kernel_reuse": "PROHIBITED__UNDERLYING_STATE_UNPROVED",
            "code": "RESET_ENVELOPE_STRUCTURE_PROJECTION_OBSERVED_UNTRUSTED_METADATA",
            "evidence_eligibility": "RULE182_UNTRUSTED_STRUCTURE_TRANSCRIPT_CANDIDATE_INPUT_ONLY",
            "reset_contact_and_dispatch": "ONE_APPLICATION_LEVEL_CALL_RETURNED__SEMANTIC_RESET_UNCLAIMED",
            "retry": False,
            "status": "TRANSCRIPT_CANDIDATE_RETURNED__NOT_ACCEPTED",
            "transcript": "ELIGIBLE_ONLY_AFTER_EXACT_DIRECT_COMPLETION_VALIDATION",
            "trigger": "EXACT_VALID_SOURCE_TRANSCRIPT_WITH_MATCHING_CODE",
            "wait": "PROHIBITED",
        },
    ],
    "transcript_contract": {
        "canonical_identity": "LATER_RULE182_UTF8_BYTE_COUNT_AND_UPPERCASE_SHA256_OF_EXACT_MARKER_EXTRACTED_BYTE_FOR_BYTE_COMPARED_AND_REVALIDATED_OUTER_EMITTED_CANONICAL_ASCII_JSON_TEXT_WITH_NO_BOM_CR_LF_OR_TERMINAL_LF",
        "direct_completion_required_shape": "FUNCTIONS_EXEC_DIRECTLY_COMPLETED_NOT_CELL_ID__EXACTLY_ONE_TEXT_CONTENT_ITEM_APPENDED_BY_OUTER_TEXT_CALL__NO_EXTRA_TEXT_WARNING_TRUNCATION_OR_AMBIGUITY",
        "functions_exec_ui_or_wrapper_material": "EXCLUDED_FROM_CANONICAL_TRANSCRIPT_PROJECTION",
        "malformed_extra_truncated_or_unknown_output": "OUTER_DIRECT_COMPLETION_NONCONFORMING_TRANSCRIPT__AUTHORITY_CONSUMED__NO_RETRY",
        "post_return_projection_bounds": "CANONICAL_ENVELOPE_1024_BYTES__GENERIC_STRUCTURE_1024_BYTES__OUTER_CANONICAL_ASCII_JSON_6144_BYTES",
        "reset_tool_response_ingress_bound": "NONE",
        "source_emitted_code_requirement": "EXACTLY_ONE_OF_THE_FIVE_FROZEN_SOURCE_CODES__CONTROLLER_ONLY_CODE_FROM_SOURCE_IS_REFUSAL",
        "untrusted_exact_text_disclosure": "BOUNDED_UNTRUSTED_UNINTERPRETED_JS_RESET_TOOL_RESPONSE_TEXT__NO_SEMANTIC_OR_CONTROL_PLANE_PROVENANCE",
        "untrusted_generic_structure_disclosure": "BOUNDED_KEY_NAMES_KINDS_CARDINALITIES_AND_STRING_LENGTHS__BOOLEAN_NUMBER_AND_NONEMPTY_STRING_SCALAR_PAYLOADS_NOT_COPIED__NULL_VALUES_EMPTY_STRINGS_AND_EMPTY_COLLECTION_SHAPES_FULLY_DISCLOSED_BY_KIND_LENGTH_OR_CARDINALITY__CONTEXTUAL_BRANCH_INFERENCE_MAY_DISCLOSE_ISERROR_FALSE__PROVENANCE_UNPROVED",
        "yielded_or_wait_output": "PERMANENTLY_INELIGIBLE_EVEN_IF_TEXT_LATER_APPEARS",
    },
    "transcript_identity_disposition": "ROOT_CONTROLLED_VALIDATED_TRANSCRIPT_CONVERSATION_RETENTION__SOLE_LATER_RULE182_MARKER_TRANSCRIPTION_REVALIDATION_AND_IDENTITY_READBACK_REQUIRED__NOT_INDEPENDENT_ORIGIN_BINDING",
    "transcript_readback_requirement": "EXACT_OUTER_EMITTED_CANONICAL_ASCII_TEXT_FROM_DIRECTLY_COMPLETED_FUNCTIONS_EXEC_ONLY__NO_RULE181_DURABLE_PROJECT_TERMINAL__LATER_EXACT_RULE182_MARKER_EXTRACTED_LINE_MUST_BE_ROOT_COMPARED_BYTE_FOR_BYTE_TO_ORIGINAL_DIRECT_TEXT_REVALIDATED_AND_READ_ONLY_HASHED",
    "validated_transcript_conversation_retention": "ONLY_AFTER_FROZEN_VALIDATOR_SUCCESS__RETAIN_EXACT_CANONICAL_ASCII_TEXT_AT_MOST_6144_BYTES_UNCHANGED_ONLY_IN_ROOT_CONVERSATION_CONTROL_PLANE_CONTEXT_UNTIL_SOLE_LATER_RULE182_STATIC_PREPARATION__ONLY_THAT_VALIDATED_TEXT_IS_ELIGIBLE_FOR_LATER_PROJECT_PERSISTENCE__CONTEXT_LOSS_OR_AMBIGUITY_MAKES_IDENTITY_UNAVAILABLE",
    "validated_transcript_identity_assurance": "ROOT_CONTROLLED_TRANSCRIPTION / FROZEN_VALIDATOR_REAPPLIED_TO_EXACT_MARKER_EXTRACTED_BYTES / UTF8_BYTE_COUNT_AND_UPPERCASE_SHA256_FROM_EXACT_IN_ROOT_BYTES / NOT_INDEPENDENT_ORIGIN_BINDING / APPLY_PATCH_ORCHESTRATION_READBACK_AND_HASHING_NOT_INDEPENDENTLY_ATTESTED",
    "validated_transcript_later_transport": "AFTER_RULE181_GOVERNANCE_ATTEMPT_CLOSES__SOLE_ELIGIBLE_TRANSPORT_IS_ONE_ROOT_CONTROLLED_BYTE_FOR_BYTE_APPLY_PATCH_TRANSCRIPTION_FROM_RETAINED_ROOT_CONVERSATION_CONTEXT_INTO_EXACT_RULE182_PATH_AND_MARKERS__NOT_A_SECOND_RULE181_FUNCTIONS_EXEC_OR_RESET_CONTACT__NO_SEMANTIC_EDIT_ESCAPING_REENCODING_NORMALIZATION_PREFIX_SUFFIX_OR_TRANSFORMATION",
    "validated_transcript_rule182_marker_contract": "EXACT_STANDALONE_START_LINE_<!-- RULE182_RULE181_VALIDATED_TRANSCRIPT_START -->__THEN_EXACTLY_ONE_ASCII_JSON_LINE_AT_MOST_6144_BYTES_WITH_NO_BOM_CR_OR_LF_IN_EXTRACTED_BYTES__THEN_EXACT_STANDALONE_END_LINE_<!-- RULE182_RULE181_VALIDATED_TRANSCRIPT_END -->__EXTRA_OR_DUPLICATE_MARKER_OR_CONTENT_REFUSES",
    "validated_transcript_rule182_path": "docs/manifests/rule182_rule181_js_reset_envelope_observation_memorialization.md",
    "validated_transcript_rule182_filesystem_assurance": {
        "apply_patch_filesystem_containment": "PLATFORM_WORKSPACE_CONTAINMENT_EXPECTED_BUT_NOT_INDEPENDENTLY_ATTESTED",
        "apply_patch_reparse_following_behavior": "NOT_INDEPENDENTLY_PROVED",
        "drift_disposition": "PATH_REPARSE_OR_IDENTITY_DRIFT_DETECTED_BEFORE_DISPATCH_REFUSES_WITH_ZERO_WRITE__ANY_UNDETECTED_OR_POSTDISPATCH_DRIFT_OR_CONTAINMENT_UNCERTAINTY_MAPS_TO_RETAINED_INELIGIBLE_FAILURE_MATERIAL_OR_LOCATION_UNPROVED_AND_IDENTITY_UNAVAILABLE__NO_OUTSIDE_ROOT_WRITE_IS_REQUESTED_OR_AUTHORIZED",
        "nonreparse_precheck_retained_handle_containment": False,
        "same_account_concurrent_mutation_assumption": "ABSENT_DURING_PRECHECK_THROUGH_POSTWRITE_READBACK__NOT_INDEPENDENTLY_ENFORCED",
        "same_account_concurrent_mutation_protection": False,
    },
    "validated_transcript_rule182_identity_readback_contract": "READ_EXACT_BOUND_FILE_BYTES_ONLY__REQUIRE_UTF8_WITHOUT_BOM_AND_ASCII_ONLY__REQUIRE_EXACT_UNIQUE_START_MARKER_LF_ONE_PAYLOAD_LINE_LF_END_MARKER_LF_FILE_GRAMMAR_AND_NO_CR__EXTRACT_ONLY_PAYLOAD_BYTES_EXCLUDING_DELIMITER_LF__REQUIRE_PAYLOAD_BYTE_COUNT_AT_MOST_6144_AND_NO_BOM_CR_OR_LF__ROOT_COMPARE_EXTRACTED_BYTES_BYTE_FOR_BYTE_TO_RETAINED_ORIGINAL_DIRECT_TEXT__REAPPLY_EXACT_FROZEN_DECLARATIVE_VALIDATOR__ONLY_AFTER_ALL_CHECKS_COMPUTE_EXTRACTED_UTF8_BYTE_COUNT_AND_UPPERCASE_SHA256__NO_SEMANTIC_INTERPRETATION_BEYOND_FROZEN_VALIDATOR__ANY_AMBIGUITY_OR_FAILURE_MAKES_IDENTITY_UNAVAILABLE",
    "validated_transcript_rule182_persistence": "EXACT_DESTINATION_MUST_BE_ABSENT_AND_EXACT_IN_ROOT_PATH_AND_ANCESTORS_NONREPARSE_BEFORE_WRITE__PRECHECK_IS_NOT_RETAINED_HANDLE_CONTAINMENT_AND_SAME_ACCOUNT_CONCURRENT_MUTATION_IS_ASSUMED_ABSENT_WITHOUT_PROTECTION_FROM_PRECHECK_THROUGH_POSTWRITE_READBACK__ONE_CREATE_ONCE_APPLY_PATCH_ADD_FILE_TRANSCRIPTION_ONLY__APPLY_PATCH_WORKSPACE_CONTAINMENT_EXPECTED_BUT_NOT_INDEPENDENTLY_ATTESTED_AND_REPARSE_FOLLOWING_BEHAVIOR_UNPROVED__FINAL_FILE_BYTES_EXACT_START_MARKER_LF_VALIDATED_PAYLOAD_LINE_LF_END_MARKER_LF__ROOT_MUST_PRECOMPARE_PROPOSED_PAYLOAD_LINE_BYTE_FOR_BYTE_TO_RETAINED_ORIGINAL_BEFORE_DISPATCH__ROOT_MUST_POSTWRITE_COMPARE_EXTRACTED_BYTES_BYTE_FOR_BYTE_TO_ORIGINAL_DIRECT_TEXT_AND_READ_ONLY_REAPPLY_FROZEN_VALIDATOR_BEFORE_IDENTITY_COMPUTATION__PREWRITE_CONTEXT_LOSS_AMBIGUITY_MISMATCH_OR_DETECTED_PATH_REPARSE_OR_IDENTITY_FAILURE_REFUSES_WITH_ZERO_WRITE__POSTWRITE_COPY_DRIFT_EXTRA_MATERIAL_BOM_CR_LF_PATH_REPARSE_IDENTITY_OR_CONTAINMENT_UNCERTAINTY_VALIDATION_OR_READBACK_FAILURE_RETAINS_INELIGIBLE_FAILURE_MATERIAL_IF_LOCATION_PROVED_OTHERWISE_LOCATION_UNPROVED_AND_MAKES_IDENTITY_UNAVAILABLE__NO_OUTSIDE_ROOT_WRITE_REQUESTED_OR_AUTHORIZED__NO_RULE181_RETRY_AND_NO_REPAIR_IN_PLACE_CLAIM__RULE182_STATIC_CANDIDATE_REMAINS_NOT_ACCEPTED_UNTIL_FRESH_REVIEWS_ROOT_READBACK_AND_DIRECT_ACCEPTANCE",
    "validated_transcript_rule182_pretranscription_snapshot": {
        "destination_path": "docs/manifests/rule182_rule181_js_reset_envelope_observation_memorialization.md",
        "end_marker_line": "<!-- RULE182_RULE181_VALIDATED_TRANSCRIPT_END -->",
        "final_file_byte_grammar": "START_MARKER_ASCII_BYTES__LF__EXACT_VALIDATED_TRANSCRIPT_ASCII_BYTES_WITH_NO_BOM_CR_OR_LF__LF__END_MARKER_ASCII_BYTES__LF",
        "freeze_and_review_gate": "THIS_EXACT_SUBCONTRACT_IS_FROZEN_WITH_THE_RULE181_PLAN_AND_MUST_RECEIVE_RULE180_FRESH_INDEPENDENT_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3_ROOT_FINAL_READBACK_AND_EXACT_DIRECT_ACCEPTANCE_BEFORE_RULE181__NO_TARGET_MARKER_OR_GRAMMAR_MAY_BE_INFERRED_OR_CHANGED_LATER",
        "payload_line": "EXACT_RETAINED_VALIDATOR_ACCEPTED_DIRECT_COMPLETION_CANONICAL_ASCII_TEXT_BYTE_FOR_BYTE__MAXIMUM_6144_BYTES",
        "prewrite_comparison": "ROOT_MUST_COMPARE_THE_PROPOSED_APPLY_PATCH_PAYLOAD_LINE_BYTE_FOR_BYTE_TO_THE_RETAINED_ORIGINAL_DIRECT_TEXT_BEFORE_DISPATCH__MISMATCH_OR_UNCERTAINTY_REFUSES_WITH_ZERO_WRITE",
        "start_marker_line": "<!-- RULE182_RULE181_VALIDATED_TRANSCRIPT_START -->",
    },
    "validated_transcript_rule182_postwrite_failure_material": "EXACT_BOUND_PATH_IF_LOCATION_PROVED_OTHERWISE_LOCATION_UNPROVED__INELIGIBLE_RULE182_TRANSCRIPTION_FAILURE_MATERIAL__IDENTITY_UNAVAILABLE__NO_SEMANTIC_USE__NO_REPAIR_OVERWRITE_DELETE_OR_SECOND_TRANSCRIPTION_ATTEMPT__PATH_REPARSE_IDENTITY_OR_CONTAINMENT_DRIFT_AND_UNCERTAINTY_INCLUDED__LATER_RULE182_MUST_RECORD_THE_FAILURE",
    "yielded_cell_result_disposition": "TRANSCRIPT_UNAVAILABLE / GOVERNANCE_ATTEMPT_CLOSED / UNDERLYING_RESET_KERNEL_AND_CELL_STATE_UNPROVED / NO_RETRY",
}

RULE180_SCOPE = set(DOCS_WITH_SYNCHRONIZED_BLOCK) | {
    "docs/timeline/PROJECT_TIMELINE.md",
    "AGENTS.md",
    "docs/OPERATING_MODEL.md",
    "docs/adr/0011-content-hash-evidence-invariant-and-tiered-authority.md",
    "tests/test_phase3d_rule99_public_official_document_text.py",
    str(RULE181_PLAN.relative_to(ROOT)).replace("\\", "/"),
}
RULE180_EXCLUDED_UNINSPECTED_PATH = "old stock app builds/BREAKOUT (live).lnk"
for rejected_action_id, _, _ in RULE180_REJECTED_PLANS:
    RULE180_SCOPE.add(
        str(
            (
                RULE180_REJECTED_PLAN_ROOT
                / rejected_action_id
                / "attempt-000001"
                / "action-plan.json"
            ).relative_to(ROOT)
        ).replace("\\", "/")
    )


def _remove_rule180_amendment(raw: bytes) -> bytes:
    assert raw.count(RULE180_AMENDMENT_START) == 1
    assert raw.count(RULE180_AMENDMENT_END) == 1
    start = raw.index(RULE180_AMENDMENT_START)
    end = raw.index(RULE180_AMENDMENT_END, start) + len(RULE180_AMENDMENT_END)
    assert raw[end : end + 1] == b"\n"
    if raw[end + 1 : end + 2] == b"\n":
        end += 1
    return raw[:start] + raw[end + 1 :]


def _rule180_reconstructed_rule179_governance(relative: str) -> bytes:
    current = _bytes(relative)
    assert (
        len(current),
        hashlib.sha256(current).hexdigest().upper(),
    ) == RULE180_CURRENT_GOVERNANCE_IDENTITIES[relative]
    reconstructed = _remove_rule180_amendment(current)
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == CURRENT_GOVERNANCE_IDENTITIES[relative]
    return reconstructed


def _rule180_reconstructed_rule179_document(relative: str) -> bytes:
    current = _bytes(relative)
    assert (
        len(current),
        hashlib.sha256(current).hexdigest().upper(),
    ) == RULE180_CURRENT_DOCUMENT_IDENTITIES[relative]
    reconstructed = _remove_synchronized_status_block(current, 180)
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE179_CURRENT_DOCUMENT_IDENTITIES[relative]
    return reconstructed


def _rule180_reconstructed_rule179_timeline() -> bytes:
    relative = "docs/timeline/PROJECT_TIMELINE.md"
    current = _bytes(relative)
    assert (
        len(current),
        hashlib.sha256(current).hexdigest().upper(),
    ) == RULE180_CURRENT_DOCUMENT_IDENTITIES[relative]
    prefix_bytes, prefix_sha256 = RULE180_TIMELINE_PREFIX_IDENTITY
    reconstructed = current[:prefix_bytes]
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == (prefix_bytes, prefix_sha256)
    return reconstructed


def _rule180_reconstructed_rule179_focused_test() -> bytes:
    raw = _rule209_reconstructed_rule180_focused_test()
    replacements = (
        (RULE180_DOCSTRING_CURRENT, RULE180_DOCSTRING_PREDECESSOR),
        (RULE180_LATER_RULES_CURRENT, RULE180_LATER_RULES_PREDECESSOR),
        (
            RULE180_RULE179_HELPER_DOCUMENT_CURRENT,
            RULE180_RULE179_HELPER_DOCUMENT_PREDECESSOR,
        ),
        (
            RULE180_RULE179_HELPER_TIMELINE_CURRENT,
            RULE180_RULE179_HELPER_TIMELINE_PREDECESSOR,
        ),
        (
            RULE180_RULE179_HELPER_FOCUSED_TEST_CURRENT,
            RULE180_RULE179_HELPER_FOCUSED_TEST_PREDECESSOR,
        ),
        (
            RULE180_RULE179_SNAPSHOT_DOCUMENT_CURRENT,
            RULE180_RULE179_SNAPSHOT_DOCUMENT_PREDECESSOR,
        ),
        (
            RULE180_RULE179_SNAPSHOT_TIMELINE_CURRENT,
            RULE180_RULE179_SNAPSHOT_TIMELINE_PREDECESSOR,
        ),
        (RULE180_LIVE_GOVERNANCE_CURRENT, RULE180_LIVE_GOVERNANCE_PREDECESSOR),
        (
            RULE180_RULE177_GOVERNANCE_CURRENT,
            RULE180_RULE177_GOVERNANCE_PREDECESSOR,
        ),
        (
            RULE180_RULE179_GOVERNANCE_CURRENT,
            RULE180_RULE179_GOVERNANCE_PREDECESSOR,
        ),
    )
    for current, predecessor in replacements:
        assert raw.count(current) == 1
        raw = raw.replace(current, predecessor, 1)
    assert raw.count(RULE180_TEST_UPDATE_MARKER) == 1
    reconstructed = raw[: raw.index(RULE180_TEST_UPDATE_MARKER)]
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE180_ACCEPTED_RULE179_FOCUSED_TEST_IDENTITY
    return reconstructed


def _canonical_json_bytes(value: object) -> bytes:
    return (
        json.dumps(value, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
        + "\n"
    ).encode("ascii")


def _rule181_no_duplicate_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("DUPLICATE_KEY")
        result[key] = value
    return result


def _rule181_load_canonical_nested(value: object, maximum: int) -> object:
    if not isinstance(value, str):
        raise ValueError("NESTED_NOT_STRING")
    raw = value.encode("ascii")
    if len(raw) > maximum or b"\r" in raw or b"\n" in raw:
        raise ValueError("NESTED_BOUND_OR_LINE")
    try:
        parsed = json.loads(value, object_pairs_hook=_rule181_no_duplicate_object)
        canonical = _canonical_json_bytes(parsed)[:-1]
    except RecursionError as error:
        raise ValueError("NESTED_RECURSION") from error
    if canonical != raw:
        raise ValueError("NESTED_NONCANONICAL")
    return parsed


def _rule181_safe_string_code_units(value: str) -> int:
    units = 0
    index = 0
    while index < len(value):
        code = ord(value[index])
        if code == 0 or (code < 0x20 and code not in (9, 10, 13)):
            raise ValueError("UNSAFE_STRING_CONTROL")
        if 0xD800 <= code <= 0xDBFF:
            if index + 1 >= len(value) or not 0xDC00 <= ord(value[index + 1]) <= 0xDFFF:
                raise ValueError("UNPAIRED_SURROGATE")
            units += 2
            index += 2
            continue
        if 0xDC00 <= code <= 0xDFFF:
            raise ValueError("UNPAIRED_SURROGATE")
        units += 2 if code > 0xFFFF else 1
        index += 1
    return units


def _rule181_validate_structure(value: object, depth: int, state: dict[str, int]) -> None:
    state["nodes"] += 1
    if state["nodes"] > 32 or depth > 4 or not isinstance(value, dict):
        raise ValueError("STRUCTURE_NODE_OR_DEPTH")
    kind = value.get("kind")
    if not isinstance(kind, str):
        raise ValueError("STRUCTURE_KIND_TYPE")
    if kind == "NULL":
        if set(value) != {"kind"}:
            raise ValueError("NULL_SHAPE")
        return
    if kind in {"BOOLEAN", "NUMBER"}:
        if value != {"kind": kind, "valueDisposition": "PAYLOAD_NOT_COPIED"}:
            raise ValueError("PRIMITIVE_SHAPE")
        return
    if kind == "STRING":
        if set(value) != {"codeUnitLength", "kind", "valueDisposition"}:
            raise ValueError("STRING_SHAPE")
        length = value["codeUnitLength"]
        if type(length) is not int or not 0 <= length <= 512:
            raise ValueError("STRING_LENGTH")
        if value["valueDisposition"] != "PAYLOAD_NOT_COPIED":
            raise ValueError("STRING_DISPOSITION")
        state["string_units"] += length
        if state["string_units"] > 1024:
            raise ValueError("TOTAL_STRING_LENGTH")
        return
    if kind == "ARRAY":
        if set(value) != {"items", "kind", "length"}:
            raise ValueError("ARRAY_SHAPE")
        items = value["items"]
        length = value["length"]
        if not isinstance(items, list) or type(length) is not int:
            raise ValueError("ARRAY_TYPES")
        if length != len(items) or length > 8:
            raise ValueError("ARRAY_BOUND")
        for item in items:
            _rule181_validate_structure(item, depth + 1, state)
        return
    if kind == "OBJECT":
        if set(value) != {"keys", "kind", "members"}:
            raise ValueError("OBJECT_SHAPE")
        keys = value["keys"]
        members = value["members"]
        if not isinstance(keys, list) or not isinstance(members, list):
            raise ValueError("OBJECT_TYPES")
        if len(keys) > 8 or len(keys) != len(members):
            raise ValueError("OBJECT_BOUND")
        if any(not isinstance(key, str) for key in keys):
            raise ValueError("OBJECT_KEY_TYPE")
        if keys != sorted(keys):
            raise ValueError("OBJECT_ORDER")
        if len(set(keys)) != len(keys):
            raise ValueError("OBJECT_DUPLICATE_KEY")
        for index, key in enumerate(keys):
            if not re.fullmatch(r"[A-Za-z0-9_$.:\-]+", key):
                raise ValueError("OBJECT_KEY")
            if not 1 <= len(key) <= 64 or key in {"__proto__", "prototype", "constructor"}:
                raise ValueError("OBJECT_KEY_BOUND")
            state["string_units"] += _rule181_safe_string_code_units(key)
            member = members[index]
            if not isinstance(member, dict) or set(member) != {"key", "value"}:
                raise ValueError("OBJECT_MEMBER_SHAPE")
            if member["key"] != key:
                raise ValueError("OBJECT_MEMBER_KEY")
            _rule181_validate_structure(member["value"], depth + 1, state)
        if state["string_units"] > 1024:
            raise ValueError("TOTAL_KEY_LENGTH")
        return
    raise ValueError("UNKNOWN_STRUCTURE_KIND")


def _validate_rule181_direct_transcript_candidate(raw: bytes) -> dict[str, object]:
    contract = RULE181_PLAN_EXPECTED["source_transcript_validation_contract"]
    if not raw or len(raw) > 6144 or raw.startswith(b"\xef\xbb\xbf"):
        raise ValueError("TRANSCRIPT_BOUND_OR_BOM")
    if any(value > 0x7F for value in raw) or b"\r" in raw or b"\n" in raw:
        raise ValueError("TRANSCRIPT_NOT_SINGLE_LINE_ASCII")
    try:
        parsed = json.loads(
            raw.decode("ascii"), object_pairs_hook=_rule181_no_duplicate_object
        )
        canonical = _canonical_json_bytes(parsed)[:-1]
    except RecursionError as error:
        raise ValueError("TRANSCRIPT_RECURSION") from error
    if not isinstance(parsed, dict) or canonical != raw:
        raise ValueError("TRANSCRIPT_NOT_CANONICAL_OBJECT")
    if sorted(parsed) != contract["exact_top_level_keys_sorted"]:
        raise ValueError("TRANSCRIPT_KEY_SET")
    for key, expected in contract["exact_invariant_values"].items():
        if parsed[key] != expected or type(parsed[key]) is not type(expected):
            raise ValueError(f"INVARIANT_{key}")
    types = contract["field_type_contract"]
    for key in types["always_boolean"]:
        if type(parsed[key]) is not bool:
            raise ValueError(f"BOOLEAN_{key}")
    for key in types["always_integer_not_boolean"]:
        if type(parsed[key]) is not int:
            raise ValueError(f"INTEGER_{key}")
    for key in types["always_string"]:
        if not isinstance(parsed[key], str):
            raise ValueError(f"STRING_{key}")
    for key in types["nullable_array"]:
        if parsed[key] is not None and not isinstance(parsed[key], list):
            raise ValueError(f"NULLABLE_ARRAY_{key}")
    for key in types["nullable_boolean"]:
        if parsed[key] is not None and type(parsed[key]) is not bool:
            raise ValueError(f"NULLABLE_BOOLEAN_{key}")
    for key in types["nullable_integer_not_boolean"]:
        if parsed[key] is not None and type(parsed[key]) is not int:
            raise ValueError(f"NULLABLE_INTEGER_{key}")
    for key in types["nullable_string"]:
        if parsed[key] is not None and not isinstance(parsed[key], str):
            raise ValueError(f"NULLABLE_STRING_{key}")
    code = parsed["code"]
    specific_by_code = contract["code_specific_invariants"]
    if code not in specific_by_code:
        raise ValueError("UNKNOWN_OR_CONTROLLER_CODE")
    specific = specific_by_code[code]
    for key, expected in specific["exact"].items():
        if parsed[key] != expected or type(parsed[key]) is not type(expected):
            raise ValueError(f"CODE_INVARIANT_{key}")
    if specific.get("observation_fields") == "ALL_COMMON_NULL":
        for key in contract["common_null_observation_fields"]:
            if parsed[key] is not None:
                raise ValueError(f"EXPECTED_NULL_{key}")
    allowed_pairs = specific.get("allowed_response_and_contact_pairs")
    if allowed_pairs is not None:
        actual_pair = [
            parsed["resetResponseDisposition"],
            parsed["resetToolResponseContactDisposition"],
        ]
        if actual_pair not in allowed_pairs:
            raise ValueError("CAPTURE_REFUSAL_VARIANT")
    if "envelope_fields" in specific:
        envelope_text = parsed["observedEnvelopeCanonicalAsciiJson"]
        envelope = _rule181_load_canonical_nested(envelope_text, 1024)
        if not isinstance(envelope, dict):
            raise ValueError("ENVELOPE_OBJECT")
        if parsed["observedEnvelopeCanonicalByteCount"] != len(envelope_text.encode("ascii")):
            raise ValueError("ENVELOPE_COUNT")
        if sorted(envelope) not in (["content"], ["content", "isError"]):
            raise ValueError("ENVELOPE_KEYS")
        content = envelope.get("content")
        if not isinstance(content, list) or not 1 <= len(content) <= 4:
            raise ValueError("ENVELOPE_CONTENT")
        total_units = 7 + (7 if "isError" in envelope else 0)
        for item in content:
            if not isinstance(item, dict) or sorted(item) != ["text", "type"]:
                raise ValueError("ENVELOPE_ITEM")
            if item["type"] != "text" or not isinstance(item["text"], str):
                raise ValueError("ENVELOPE_ITEM_VALUE")
            text_units = _rule181_safe_string_code_units(item["text"])
            if text_units > 512:
                raise ValueError("ENVELOPE_TEXT_BOUND")
            total_units += 12 + text_units
        if total_units > 1024:
            raise ValueError("ENVELOPE_TOTAL_STRING_BOUND")
        is_error_presence = "isError" in envelope
        if is_error_presence and envelope["isError"] is not False:
            raise ValueError("ENVELOPE_ISERROR")
        if parsed["contentCardinality"] != len(content):
            raise ValueError("CONTENT_CARDINALITY")
        if parsed["contentItemKeys"] != [["text", "type"] for _ in content]:
            raise ValueError("CONTENT_ITEM_KEYS")
        if parsed["contentItemTypes"] != ["text" for _ in content]:
            raise ValueError("CONTENT_ITEM_TYPES")
        if parsed["topLevelKeys"] != sorted(envelope):
            raise ValueError("ENVELOPE_TOP_LEVEL_KEYS")
        if parsed["isErrorPresence"] is not is_error_presence:
            raise ValueError("ISERROR_PRESENCE")
        if parsed["isErrorType"] != ("boolean" if is_error_presence else "ABSENT"):
            raise ValueError("ISERROR_TYPE")
        if parsed["isErrorValue"] is not (False if is_error_presence else None):
            raise ValueError("ISERROR_VALUE")
    if "structure_fields" in specific:
        structure_text = parsed["observedStructureCanonicalAsciiJson"]
        structure = _rule181_load_canonical_nested(structure_text, 1024)
        if parsed["observedStructureCanonicalByteCount"] != len(structure_text.encode("ascii")):
            raise ValueError("STRUCTURE_COUNT")
        state = {"nodes": 0, "string_units": 0}
        _rule181_validate_structure(structure, 0, state)
        if code == "RESET_RESPONSE_FAILED_OR_AMBIGUOUS":
            if parsed["topLevelKeys"] != ["content", "isError"]:
                raise ValueError("FAILED_TOP_LEVEL_KEYS")
            if not isinstance(structure, dict) or structure.get("kind") != "OBJECT":
                raise ValueError("FAILED_STRUCTURE_ROOT")
            if structure.get("keys") != ["content", "isError"]:
                raise ValueError("FAILED_STRUCTURE_KEYS")
            if structure.get("members", [None, None])[1] != {
                "key": "isError",
                "value": {"kind": "BOOLEAN", "valueDisposition": "PAYLOAD_NOT_COPIED"},
            }:
                raise ValueError("FAILED_STRUCTURE_ISERROR_MEMBER")
    return parsed


def test_rule180_snapshot_reconstructs_all_rule179_preimages_exactly() -> None:
    amendments: list[bytes] = []
    for relative in CURRENT_GOVERNANCE_IDENTITIES:
        current = _bytes(relative)
        assert (
            len(current),
            hashlib.sha256(current).hexdigest().upper(),
        ) == RULE180_CURRENT_GOVERNANCE_IDENTITIES[relative]
        start = current.index(RULE180_AMENDMENT_START)
        end = current.index(RULE180_AMENDMENT_END, start) + len(RULE180_AMENDMENT_END)
        amendments.append(current[start:end] + b"\n")
        assert _rule180_reconstructed_rule179_governance(relative) == _bytes(relative)[:start] + _bytes(relative)[end + 2 :]

    assert len(amendments) == 3
    assert all(amendment == amendments[0] for amendment in amendments[1:])
    assert (
        len(amendments[0]),
        hashlib.sha256(amendments[0]).hexdigest().upper(),
    ) == RULE180_AMENDMENT_IDENTITY

    blocks: list[bytes] = []
    for relative in DOCS_WITH_SYNCHRONIZED_BLOCK:
        current = _bytes(relative)
        assert (
            len(current),
            hashlib.sha256(current).hexdigest().upper(),
        ) == RULE180_CURRENT_DOCUMENT_IDENTITIES[relative]
        blocks.append(_status_block_with_trailing_lf(current, 180))
        assert _rule180_reconstructed_rule179_document(relative) == _remove_synchronized_status_block(current, 180)

    timeline_relative = "docs/timeline/PROJECT_TIMELINE.md"
    timeline = _bytes(timeline_relative)
    prefix_bytes, prefix_sha256 = RULE180_TIMELINE_PREFIX_IDENTITY
    assert (
        len(timeline[:prefix_bytes]),
        hashlib.sha256(timeline[:prefix_bytes]).hexdigest().upper(),
    ) == (prefix_bytes, prefix_sha256)
    assert timeline[prefix_bytes : prefix_bytes + 1] == b"\n"
    timeline_block = timeline[prefix_bytes + 1 :]
    blocks.append(timeline_block)
    assert timeline_block == _status_block_with_trailing_lf(timeline, 180)

    assert len(blocks) == 7
    assert all(block == blocks[0] for block in blocks[1:])
    assert (
        len(blocks[0]),
        hashlib.sha256(blocks[0]).hexdigest().upper(),
    ) == RULE180_BLOCK_IDENTITY
    rule209_predecessor = _rule209_reconstructed_rule180_focused_test()
    assert _rule180_reconstructed_rule179_focused_test() == rule209_predecessor[
        : rule209_predecessor.index(RULE180_TEST_UPDATE_MARKER)
    ]


def test_rule180_rejected_candidates_remain_immutable_and_unexecuted() -> None:
    for action_id, byte_count, sha256 in RULE180_REJECTED_PLANS:
        plan = (
            RULE180_REJECTED_PLAN_ROOT
            / action_id
            / "attempt-000001"
            / "action-plan.json"
        )
        assert _identity(str(plan.relative_to(ROOT))) == (byte_count, sha256)
        assert not (RULE180_REJECTED_ACTION_ROOT / action_id).exists()


def test_rule180_rule181_plan_and_outer_source_are_exact() -> None:
    assert _identity(str(RULE181_PLAN.relative_to(ROOT))) == RULE181_PLAN_IDENTITY
    plan_bytes = RULE181_PLAN.read_bytes()
    assert plan_bytes.endswith(b"\n")
    assert b"\r" not in plan_bytes
    assert all(value <= 127 for value in plan_bytes)
    plan = json.loads(plan_bytes)
    assert plan_bytes == _canonical_json_bytes(plan)
    assert plan == RULE181_PLAN_EXPECTED
    assert plan["action_id"] == RULE181_ACTION_ID
    assert plan["attempt"] == RULE181_ATTEMPT
    assert plan["plan_path"] == str(RULE181_PLAN.relative_to(ROOT)).replace("\\", "/")
    assert plan["action_or_evidence_root"].startswith("NONE__WAIVED")
    assert not RULE181_ACTION_ROOT.exists()
    assert plan["outer_source_byte_count"] == RULE181_OUTER_SOURCE_IDENTITY[0]
    assert plan["outer_source_sha256"] == RULE181_OUTER_SOURCE_IDENTITY[1]
    assert plan["authority_consumption_boundary"] == "FIRST_EXACT_FUNCTIONS_EXEC_DISPATCH_CONTAINING_ACCEPTED_RULE181_OUTER"
    assert plan["reset_method"] == "tools.mcp__node_repl__js_reset"
    assert plan["reset_arguments"] == {}
    assert plan["reset_invocation_attempt_count"] == "ZERO_OR_ONE__UNPROVED_IF_OUTER_RESULT_UNAVAILABLE__ONE_ONLY_IN_VALID_SOURCE_TRANSCRIPT"
    for false_request in (
        "diagnostic_contact_requested_by_outer_source",
        "network_contact_requested_by_outer_source",
        "outside_root_data_contact_requested_by_outer_source",
        "project_filesystem_contact_requested_by_outer_source",
        "protected_data_or_venv_contact_requested_by_outer_source",
        "source_or_provider_contact_requested_by_outer_source",
    ):
        assert plan[false_request] is False
    for zero_count in (
        "caller_dispatch_count",
        "import_count",
        "project_filesystem_writes_requested_by_outer_source",
    ):
        assert plan[zero_count] == 0
    assert plan["durable_terminal_availability"] == "NOT_CREATED_BY_EXACT_RULE180_EXCEPTION"
    assert plan["transcript_identity_disposition"] == "ROOT_CONTROLLED_VALIDATED_TRANSCRIPT_CONVERSATION_RETENTION__SOLE_LATER_RULE182_MARKER_TRANSCRIPTION_REVALIDATION_AND_IDENTITY_READBACK_REQUIRED__NOT_INDEPENDENT_ORIGIN_BINDING"
    bridge = plan["validated_transcript_rule182_pretranscription_snapshot"]
    assert bridge["destination_path"] == plan["validated_transcript_rule182_path"]
    assert "BYTE_FOR_BYTE" in bridge["prewrite_comparison"]
    assert "ZERO_WRITE" in bridge["prewrite_comparison"]
    assert "ABSENT" in plan["validated_transcript_rule182_persistence"]
    assert "CREATE_ONCE" in plan["validated_transcript_rule182_persistence"]
    filesystem_assurance = plan["validated_transcript_rule182_filesystem_assurance"]
    assert filesystem_assurance["same_account_concurrent_mutation_protection"] is False
    assert filesystem_assurance["nonreparse_precheck_retained_handle_containment"] is False
    assert "NOT_INDEPENDENTLY_PROVED" in filesystem_assurance[
        "apply_patch_reparse_following_behavior"
    ]
    assert "NO_SUBAGENT_FORK_PARALLEL_OR_UNRELATED_TOOL_ACTIVITY" in plan[
        "post_action_static_bridge_seriality"
    ]
    assert not (ROOT / plan["validated_transcript_rule182_path"]).exists()
    assert plan["direct_rule180_acceptance_required"] is True
    assert plan["direct_rule180_acceptance_executes_rule181"] is False
    assert plan["direct_rule181_execution_required"] is True
    assert plan["functions_exec_invocation_count"] == 1
    assert plan["functions_wait_after_yield_count"] == "ZERO_IF_INITIAL_EXEC_COMPLETES__EXACTLY_ONE_IF_INITIAL_EXEC_YIELDS_VALID_CELL_ID"
    assert plan["exception_precedential"] is False
    assert plan["exception_waivers"] == RULE181_PLAN_EXPECTED["exception_waivers"]
    assert len(plan["exception_waivers"]) == 13
    assert len(plan["outcome_matrix"]) == 8
    assert plan["controller_parallel_activity_count"] == 0
    assert "NO_PARALLEL_ROOT_SUBAGENT_TOOL" in plan["controller_serial_execution_contract"]
    assert plan["action_classification"].startswith(
        "SUI_GENERIS_DIRECT_USER_AUTHORIZED_RULE180_NON_TIERED"
    )
    assert plan["rule149_delegated_authority_used"] is False
    assert plan["tier1_authority_inferred"] is False
    assert "EXACT_RULE181_ACTION_ROOT_ABSENT" in plan["preflight"][
        "prohibited_action_root_state"
    ]
    assert "NO_PRIOR_OUTER_CELL_OR_NESTED_RESET_CAN_REMAIN_ACTIVE" in plan[
        "rule183_diagnostic_review_plan_earliest_gate"
    ]
    validator = plan["source_transcript_validation_contract"]
    assert validator["exact_top_level_keys_sorted"] == sorted(validator["exact_top_level_keys_sorted"])
    assert len(validator["exact_top_level_keys_sorted"]) == 56
    assert set(validator["code_specific_invariants"]) == set(plan["outcome_code_ownership"]["source_emitted"])
    assert len(validator["algorithm"]) == 8
    fixed_body = RULE181_OUTER_SOURCE.split(b"  return ordered({", 1)[1].split(b"  });", 1)[0]
    source_fixed_keys = sorted(
        match.group(1).decode("ascii")
        for match in re.finditer(rb"^    ([A-Za-z][A-Za-z0-9]*)(?=[:,])", fixed_body, re.MULTILINE)
    )
    assert source_fixed_keys == validator["exact_top_level_keys_sorted"]
    def nested_text(value: object) -> str:
        return _canonical_json_bytes(value)[:-1].decode("ascii")

    def transcript_record(
        code: str,
        *,
        capture_pair: list[str] | None = None,
        envelope_is_error: bool | None = None,
        envelope_content_count: int = 1,
    ) -> dict[str, object]:
        record: dict[str, object] = {
            key: None for key in validator["exact_top_level_keys_sorted"]
        }
        record.update(validator["exact_invariant_values"])
        record["code"] = code
        specific = validator["code_specific_invariants"][code]
        record.update(specific["exact"])
        if capture_pair is not None:
            record["resetResponseDisposition"] = capture_pair[0]
            record["resetToolResponseContactDisposition"] = capture_pair[1]
        if code == "RESET_RESPONSE_FAILED_OR_AMBIGUOUS":
            structure = {
                "keys": ["content", "isError"],
                "kind": "OBJECT",
                "members": [
                    {
                        "key": "content",
                        "value": {"items": [], "kind": "ARRAY", "length": 0},
                    },
                    {
                        "key": "isError",
                        "value": {
                            "kind": "BOOLEAN",
                            "valueDisposition": "PAYLOAD_NOT_COPIED",
                        },
                    },
                ],
            }
            structure_text = nested_text(structure)
            record["observedStructureCanonicalAsciiJson"] = structure_text
            record["observedStructureCanonicalByteCount"] = len(
                structure_text.encode("ascii")
            )
            record["topLevelKeys"] = ["content", "isError"]
        elif code == "RESET_ENVELOPE_OBSERVED_CANDIDATE":
            envelope: dict[str, object] = {
                "content": [
                    {"text": f"text-{index}", "type": "text"}
                    for index in range(envelope_content_count)
                ]
            }
            if envelope_is_error is not None:
                envelope["isError"] = envelope_is_error
            envelope_text = nested_text(envelope)
            record["contentCardinality"] = envelope_content_count
            record["contentItemKeys"] = [
                ["text", "type"] for _ in range(envelope_content_count)
            ]
            record["contentItemTypes"] = [
                "text" for _ in range(envelope_content_count)
            ]
            record["isErrorPresence"] = envelope_is_error is not None
            record["isErrorType"] = (
                "boolean" if envelope_is_error is not None else "ABSENT"
            )
            record["isErrorValue"] = envelope_is_error
            record["observedEnvelopeCanonicalAsciiJson"] = envelope_text
            record["observedEnvelopeCanonicalByteCount"] = len(
                envelope_text.encode("ascii")
            )
            record["topLevelKeys"] = sorted(envelope)
        elif code == "RESET_ENVELOPE_STRUCTURE_PROJECTION_OBSERVED_UNTRUSTED_METADATA":
            structure = {
                "keys": ["array", "boolean", "empty", "null", "number", "object"],
                "kind": "OBJECT",
                "members": [
                    {
                        "key": "array",
                        "value": {
                            "items": [
                                {
                                    "codeUnitLength": 1,
                                    "kind": "STRING",
                                    "valueDisposition": "PAYLOAD_NOT_COPIED",
                                }
                            ],
                            "kind": "ARRAY",
                            "length": 1,
                        },
                    },
                    {
                        "key": "boolean",
                        "value": {
                            "kind": "BOOLEAN",
                            "valueDisposition": "PAYLOAD_NOT_COPIED",
                        },
                    },
                    {
                        "key": "empty",
                        "value": {
                            "codeUnitLength": 0,
                            "kind": "STRING",
                            "valueDisposition": "PAYLOAD_NOT_COPIED",
                        },
                    },
                    {"key": "null", "value": {"kind": "NULL"}},
                    {
                        "key": "number",
                        "value": {
                            "kind": "NUMBER",
                            "valueDisposition": "PAYLOAD_NOT_COPIED",
                        },
                    },
                    {
                        "key": "object",
                        "value": {"keys": [], "kind": "OBJECT", "members": []},
                    },
                ],
            }
            structure_text = nested_text(structure)
            record["observedStructureCanonicalAsciiJson"] = structure_text
            record["observedStructureCanonicalByteCount"] = len(
                structure_text.encode("ascii")
            )
        return record

    def accepted_raw(record: dict[str, object]) -> bytes:
        raw = _canonical_json_bytes(record)[:-1]
        assert _validate_rule181_direct_transcript_candidate(raw) == record
        return raw

    def rejected_raw(raw: bytes) -> None:
        try:
            _validate_rule181_direct_transcript_candidate(raw)
        except ValueError:
            return
        raise AssertionError("nonconforming Rule 181 transcript was accepted")

    dispatch_record = transcript_record("RESET_DISPATCH_FAILED_OR_RESULT_UNAVAILABLE")
    dispatch_raw = accepted_raw(dispatch_record)
    capture_specific = validator["code_specific_invariants"][
        "RESET_ENVELOPE_CAPTURE_REFUSED"
    ]
    for capture_pair in capture_specific["allowed_response_and_contact_pairs"]:
        accepted_raw(
            transcript_record(
                "RESET_ENVELOPE_CAPTURE_REFUSED", capture_pair=capture_pair
            )
        )
    failed_record = transcript_record("RESET_RESPONSE_FAILED_OR_AMBIGUOUS")
    accepted_raw(failed_record)
    observed_absent = transcript_record("RESET_ENVELOPE_OBSERVED_CANDIDATE")
    accepted_raw(observed_absent)
    observed_false = transcript_record(
        "RESET_ENVELOPE_OBSERVED_CANDIDATE",
        envelope_is_error=False,
        envelope_content_count=4,
    )
    accepted_raw(observed_false)
    generic_record = transcript_record(
        "RESET_ENVELOPE_STRUCTURE_PROJECTION_OBSERVED_UNTRUSTED_METADATA"
    )
    accepted_raw(generic_record)

    controller_record = dict(dispatch_record)
    controller_record["code"] = "OUTER_DIRECT_COMPLETION_NONCONFORMING_TRANSCRIPT"
    rejected_raw(_canonical_json_bytes(controller_record)[:-1])
    unknown_code_record = dict(dispatch_record)
    unknown_code_record["code"] = "UNKNOWN"
    rejected_raw(_canonical_json_bytes(unknown_code_record)[:-1])
    unknown_key_record = dict(dispatch_record)
    unknown_key_record["unknown"] = None
    rejected_raw(_canonical_json_bytes(unknown_key_record)[:-1])
    missing_key_record = dict(dispatch_record)
    missing_key_record.pop("status")
    rejected_raw(_canonical_json_bytes(missing_key_record)[:-1])
    duplicate_raw = dispatch_raw.replace(
        b'{"actionId":', b'{"actionId":"duplicate","actionId":', 1
    )
    rejected_raw(duplicate_raw)
    wrong_type_record = dict(dispatch_record)
    wrong_type_record["authorityConsumed"] = 1
    rejected_raw(_canonical_json_bytes(wrong_type_record)[:-1])
    wrong_action_record = dict(dispatch_record)
    wrong_action_record["actionId"] = "0" * 32
    rejected_raw(_canonical_json_bytes(wrong_action_record)[:-1])
    rejected_raw(dispatch_raw.replace(b":", b": ", 1))
    rejected_raw(b"\xef\xbb\xbf" + dispatch_raw)
    rejected_raw(dispatch_raw + b"\n")
    rejected_raw((b"[" * 1_500) + b"0" + (b"]" * 1_500))

    failed_count_record = dict(failed_record)
    failed_count_record["observedStructureCanonicalByteCount"] = int(
        failed_count_record["observedStructureCanonicalByteCount"]
    ) + 1
    rejected_raw(_canonical_json_bytes(failed_count_record)[:-1])
    failed_cross_record = dict(failed_record)
    failed_cross_record["topLevelKeys"] = ["isError", "content"]
    rejected_raw(_canonical_json_bytes(failed_cross_record)[:-1])
    failed_member_record = dict(failed_record)
    failed_structure = json.loads(
        str(failed_member_record["observedStructureCanonicalAsciiJson"])
    )
    failed_structure["members"][1]["value"] = {"kind": "NULL"}
    failed_member_text = nested_text(failed_structure)
    failed_member_record["observedStructureCanonicalAsciiJson"] = failed_member_text
    failed_member_record["observedStructureCanonicalByteCount"] = len(
        failed_member_text.encode("ascii")
    )
    rejected_raw(_canonical_json_bytes(failed_member_record)[:-1])

    envelope_noncanonical = dict(observed_absent)
    envelope_noncanonical["observedEnvelopeCanonicalAsciiJson"] = (
        str(envelope_noncanonical["observedEnvelopeCanonicalAsciiJson"]) + " "
    )
    envelope_noncanonical["observedEnvelopeCanonicalByteCount"] = len(
        str(envelope_noncanonical["observedEnvelopeCanonicalAsciiJson"]).encode("ascii")
    )
    rejected_raw(_canonical_json_bytes(envelope_noncanonical)[:-1])
    envelope_true = transcript_record(
        "RESET_ENVELOPE_OBSERVED_CANDIDATE", envelope_is_error=False
    )
    envelope_true_value = json.loads(
        str(envelope_true["observedEnvelopeCanonicalAsciiJson"])
    )
    envelope_true_value["isError"] = True
    envelope_true_text = nested_text(envelope_true_value)
    envelope_true["isErrorValue"] = True
    envelope_true["observedEnvelopeCanonicalAsciiJson"] = envelope_true_text
    envelope_true["observedEnvelopeCanonicalByteCount"] = len(
        envelope_true_text.encode("ascii")
    )
    rejected_raw(_canonical_json_bytes(envelope_true)[:-1])
    for invalid_count in (0, 5):
        invalid_envelope = transcript_record(
            "RESET_ENVELOPE_OBSERVED_CANDIDATE",
            envelope_content_count=invalid_count,
        )
        rejected_raw(_canonical_json_bytes(invalid_envelope)[:-1])
    envelope_item_record = dict(observed_absent)
    envelope_item_value = json.loads(
        str(envelope_item_record["observedEnvelopeCanonicalAsciiJson"])
    )
    envelope_item_value["content"][0]["extra"] = None
    envelope_item_text = nested_text(envelope_item_value)
    envelope_item_record["contentItemKeys"] = [["extra", "text", "type"]]
    envelope_item_record["observedEnvelopeCanonicalAsciiJson"] = envelope_item_text
    envelope_item_record["observedEnvelopeCanonicalByteCount"] = len(
        envelope_item_text.encode("ascii")
    )
    rejected_raw(_canonical_json_bytes(envelope_item_record)[:-1])
    envelope_control_record = dict(observed_absent)
    envelope_control_value = json.loads(
        str(envelope_control_record["observedEnvelopeCanonicalAsciiJson"])
    )
    envelope_control_value["content"][0]["text"] = "\x00"
    envelope_control_text = nested_text(envelope_control_value)
    envelope_control_record["observedEnvelopeCanonicalAsciiJson"] = envelope_control_text
    envelope_control_record["observedEnvelopeCanonicalByteCount"] = len(
        envelope_control_text.encode("ascii")
    )
    rejected_raw(_canonical_json_bytes(envelope_control_record)[:-1])
    envelope_long_record = dict(observed_absent)
    envelope_long_value = json.loads(
        str(envelope_long_record["observedEnvelopeCanonicalAsciiJson"])
    )
    envelope_long_value["content"][0]["text"] = "a" * 513
    envelope_long_text = nested_text(envelope_long_value)
    envelope_long_record["observedEnvelopeCanonicalAsciiJson"] = envelope_long_text
    envelope_long_record["observedEnvelopeCanonicalByteCount"] = len(
        envelope_long_text.encode("ascii")
    )
    rejected_raw(_canonical_json_bytes(envelope_long_record)[:-1])
    envelope_count_record = dict(observed_absent)
    envelope_count_record["observedEnvelopeCanonicalByteCount"] = int(
        envelope_count_record["observedEnvelopeCanonicalByteCount"]
    ) + 1
    rejected_raw(_canonical_json_bytes(envelope_count_record)[:-1])
    envelope_cross_record = dict(observed_absent)
    envelope_cross_record["contentItemTypes"] = ["image"]
    rejected_raw(_canonical_json_bytes(envelope_cross_record)[:-1])

    def rejected_structure(structure: object) -> None:
        record = dict(generic_record)
        structure_text = nested_text(structure)
        record["observedStructureCanonicalAsciiJson"] = structure_text
        record["observedStructureCanonicalByteCount"] = len(
            structure_text.encode("ascii")
        )
        rejected_raw(_canonical_json_bytes(record)[:-1])

    rejected_structure({"kind": "UNKNOWN"})
    rejected_structure({"kind": []})
    too_deep: object = {"kind": "NULL"}
    for _ in range(5):
        too_deep = {"items": [too_deep], "kind": "ARRAY", "length": 1}
    rejected_structure(too_deep)
    rejected_structure(
        {
            "items": [{"kind": "NULL"} for _ in range(9)],
            "kind": "ARRAY",
            "length": 9,
        }
    )
    many_keys = [f"k{index}" for index in range(9)]
    rejected_structure(
        {
            "keys": many_keys,
            "kind": "OBJECT",
            "members": [
                {"key": key, "value": {"kind": "NULL"}} for key in many_keys
            ],
        }
    )
    rejected_structure(
        {"codeUnitLength": 513, "kind": "STRING", "valueDisposition": "PAYLOAD_NOT_COPIED"}
    )
    rejected_structure(
        {
            "items": [
                {
                    "items": [{"kind": "NULL"} for _ in range(3)],
                    "kind": "ARRAY",
                    "length": 3,
                }
                for _ in range(8)
            ],
            "kind": "ARRAY",
            "length": 8,
        }
    )
    rejected_structure(
        {
            "items": [
                {
                    "codeUnitLength": 400,
                    "kind": "STRING",
                    "valueDisposition": "PAYLOAD_NOT_COPIED",
                }
                for _ in range(3)
            ],
            "kind": "ARRAY",
            "length": 3,
        }
    )
    rejected_structure(
        {
            "keys": ["a", 1],
            "kind": "OBJECT",
            "members": [
                {"key": "a", "value": {"kind": "NULL"}},
                {"key": 1, "value": {"kind": "NULL"}},
            ],
        }
    )
    rejected_structure(
        {
            "keys": ["a", "a"],
            "kind": "OBJECT",
            "members": [
                {"key": "a", "value": {"kind": "NULL"}},
                {"key": "a", "value": {"kind": "NULL"}},
            ],
        }
    )
    duplicate_nested_record = dict(generic_record)
    duplicate_nested_record["observedStructureCanonicalAsciiJson"] = (
        '{"kind":"NULL","kind":"NULL"}'
    )
    duplicate_nested_record["observedStructureCanonicalByteCount"] = len(
        str(duplicate_nested_record["observedStructureCanonicalAsciiJson"]).encode(
            "ascii"
        )
    )
    rejected_raw(_canonical_json_bytes(duplicate_nested_record)[:-1])
    assert plan["rule2_credit"] is False
    assert plan["phase3_or_phase4_credit"] is False
    assert plan["retry_allowed"] is False
    assert plan["outer_source_has_terminal_lf"] is False
    assert len(RULE181_OUTER_SOURCE) == RULE181_OUTER_SOURCE_IDENTITY[0]
    assert hashlib.sha256(RULE181_OUTER_SOURCE).hexdigest().upper() == RULE181_OUTER_SOURCE_IDENTITY[1]


def test_rule180_rule181_outer_is_one_reset_unbounded_ingress_bounded_disclosure_only() -> None:
    source = RULE181_OUTER_SOURCE
    assert source.count(b"tools.mcp__node_repl__js_reset({})") == 1
    for forbidden in (
        b"mcp__node_repl__js(",
        b"import(",
        b"node:fs",
        b"node:path",
        b"node:crypto",
        b"shell_command",
        b"apply_patch",
        b"raw-child-stderr.bin",
        b"data/",
        b".venv",
    ):
        assert forbidden not in source
    for required in (
        b"FIRST_EXACT_FUNCTIONS_EXEC_DISPATCH_CONTAINING_ACCEPTED_RULE181_OUTER",
        b"RESET_DISPATCH_FAILED_OR_RESULT_UNAVAILABLE",
        b"RESET_RESPONSE_FAILED_OR_AMBIGUOUS",
        b"RESET_ENVELOPE_CAPTURE_REFUSED",
        b"RESET_ENVELOPE_OBSERVED_CANDIDATE",
        b"RESET_ENVELOPE_STRUCTURE_PROJECTION_OBSERVED_UNTRUSTED_METADATA",
        b"NOT_CREATED_BY_EXACT_RULE180_EXCEPTION",
        b"ROOT_CONTROLLED_VALIDATED_TRANSCRIPT_CONVERSATION_RETENTION__SOLE_LATER_RULE182_MARKER_TRANSCRIPTION_REVALIDATION_AND_IDENTITY_READBACK_REQUIRED__NOT_INDEPENDENT_ORIGIN_BINDING",
        b"GOVERNANCE_ATTEMPT_CLOSURE_REQUIRES_ROOT_OUTER_RESULT_VALIDATION",
        b"PROHIBITED_PENDING_DIRECT_USER_RESOLUTION__UNDERLYING_RESET_KERNEL_AND_CELL_STATE_UNPROVED_NO_CALLER_LAUNCHED",
        b"UNINTERPRETED_NOT_CLAIMED",
        b"CURRENT_TOOL_ROUTE_ONLY_NO_STABLE_SESSION_ID",
        b"UNAUTHENTICATED_FUNCTIONS_EXEC_ORCHESTRATION",
        b"UNPROVED",
        b"max_output_tokens\": 8192",
    ):
        assert required in source or required in _canonical_json_bytes(json.loads(RULE181_PLAN.read_bytes()))
    assert source.count(b"text(") == 1
    assert source.count(b"exit()") == 4
    assert b"observedEnvelopeCanonicalAsciiJson" in source
    assert b"observedStructureCanonicalAsciiJson" in source
    assert b"contentItemKeys" in source
    assert b"topLevelKeys" in source
    assert b"isErrorPresence" in source
    assert b"isErrorType" in source
    assert b"isErrorValue" in source
    assert b"Object.create(null)" in source
    assert b"prototype!==Array.prototype&&prototype!==null" in source
    assert b"for(const item of contentValue)" not in source
    assert b"valueDisposition=\"PAYLOAD_NOT_COPIED\"" in source


def test_rule180_scope_evidence_order_and_pending_lifecycle_are_exact() -> None:
    assert len(RULE180_SCOPE) == 17
    assert RULE180_EXCLUDED_UNINSPECTED_PATH not in RULE180_SCOPE
    block = _status_block_with_trailing_lf(_bytes("docs/CURRENT_PHASE.md"), 180)
    block_text = block.decode("utf-8")
    for required in (
        "Rule 179 is ACCEPTED / EFFECTIVE / COMPLETE / CLOSED",
        "c91e8a7b4f2d6035a1c9e7b8d4f26013",
        "a4e90c7f1b3d5628c0f7a19e4d6b2385",
        "d7b31e904c6a285f1e8d7c403b9a5261",
        "e6a42f91c7d3508b2f4e6c19a5d87320",
        "b95f2a7c4d1e6038a6f0c29e5b7d8413",
        RULE181_ACTION_ID,
        "FIRST_EXACT_FUNCTIONS_EXEC_DISPATCH_CONTAINING_ACCEPTED_RULE181_OUTER",
        "exactly seventeen paths and no eighteenth",
        "exactly 44 Git-visible dirty leaves",
        "17 tracked and 27 untracked",
        RULE180_EXCLUDED_UNINSPECTED_PATH,
        "preserved, unopened, unresolved, and excluded from Rule 180",
        "NOT_INSPECTED / NOT_RESOLVED / DATA_INSUFFICIENT",
        "PRESERVED is a no-touch policy, not a byte-for-byte preservation claim",
        "RULE180_CURRENT_REPOSITORY_BOUNDARY_DIRECTLY_ACCEPTED_44_DIRTY_LEAVES_17_TRACKED_27_UNTRACKED",
        "PENDING_THREE_FRESH_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3_REVIEWS",
        "PENDING_ROOT_CONTROLLED_FINAL_READBACK",
        "PENDING_DIRECT_USER_ACCEPTANCE",
        "NO_RESET_DISPATCH_CALLER_DIAGNOSTIC_READ_SOURCE_PROVIDER_CONTACT_RULE2_TIER1_PHASE3_CLOSURE_OR_PHASE4_AUTHORITY",
    ):
        assert required in block_text
    for forbidden in (
        "RULE180_THREE_FRESH_REVIEWS_APPROVE_ZERO_P1_ZERO_P2_ZERO_P3",
        "RULE180_FINAL_READBACK_CONFIRMED",
        "RULE180_DIRECT_USER_ACCEPTANCE_EFFECTIVE",
        "Rule 180 is ACCEPTED / EFFECTIVE / COMPLETE / CLOSED",
        "RULE181_EXECUTED",
    ):
        assert forbidden not in block_text
    assert "FIRST_EXACT_NODE_REPL_RESET_DISPATCH" not in block_text
    assert RULE178_DIAGNOSTIC.lstat().st_size == RULE178_DIAGNOSTIC_TERMINAL_IDENTITY[0]
    assert RULE178_DIAGNOSTIC.lstat().st_nlink == 1


def test_rule180_untouched_implementation_boundaries_remain_exact() -> None:
    assert _identity(str(RULE177_PLAN.relative_to(ROOT))) == RULE177_PLAN_IDENTITY
    for relative in RULE174_ACCEPTED_SOURCE_IDENTITIES:
        assert _identity(relative) == FROZEN_IDENTITIES[relative]
    assert _identity(
        "tests/fixtures/phase3d_rule99_public_official_document_text_inert_response.v1.json"
    ) == (
        352,
        "D5779BBD8DCF043D05F7B99BAD23503E435FF1738DAB91466AACE8D207DC80D1",
    )


# RULE209_FOCUSED_TEST_UPDATE_START
RULE209_TEST_UPDATE_MARKER = b"\n\n# RULE209_FOCUSED_TEST_UPDATE_START\n"
RULE209_ACCEPTED_RULE180_FOCUSED_TEST_IDENTITY = (
    499_014,
    "FE521176096F3258A5293F7680BFEE067D725F32241975A2C251CCB19C67F0AC",
)


def _rule209_reconstructed_rule180_focused_test() -> bytes:
    raw = _rule212_reconstructed_rule209_focused_test()
    assert raw.count(RULE209_TEST_UPDATE_MARKER) == 1
    raw = raw[: raw.index(RULE209_TEST_UPDATE_MARKER)]

    source_helper_start = raw.index(b"# RULE209_SOURCE_PREDECESSOR_HELPER_START")
    source_helper_end = raw.index(
        b"# RULE209_SOURCE_PREDECESSOR_HELPER_END", source_helper_start
    ) + len(b"# RULE209_SOURCE_PREDECESSOR_HELPER_END\n")
    assert raw[source_helper_start - 3 : source_helper_start] == b"\n\n\n"
    assert raw[source_helper_end : source_helper_end + 2] == b"\n\n"
    raw = raw[: source_helper_start - 2] + raw[source_helper_end:]

    def replace_exact(current: bytes, predecessor: bytes, count: int = 1) -> None:
        nonlocal raw
        assert raw.count(current) == count, current
        raw = raw.replace(current, predecessor, count)

    replace_exact(
        b"# Current live identities.  Historical Rule 174 source identities remain\n"
        b"# separate so accepted plans, terminals, and predecessor reconstruction never\n"
        b"# reinterpret the permanent Rule 208 v4/17-name correction as historical fact.\n"
        b"RULE174_ACCEPTED_SOURCE_IDENTITIES = {\n"
        b'    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (\n'
        b"        102_263,\n"
        b'        "39901F9781610037355BC0AC210110ACC00B3496779456D07A15EEF884971604",\n'
        b"    ),\n"
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        150_288,\n"
        b'        "B74DD905032B44B347056D2A1D8148377C2F3CCECD3BDEC062CFAF0BEF603F12",\n'
        b"    ),\n"
        b"}\n\n"
        b"FROZEN_IDENTITIES = {\n",
        b"# Refresh the two source identities after the final source correction and pin\n"
        b"# repair.  Keeping them together makes stale handoff values conspicuous.\n"
        b"FROZEN_IDENTITIES = {\n",
    )
    replace_exact(
        b'    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (\n'
        b"        102_147,\n"
        b'        "4C97C91F174C16A4A6804DE1686E4DD324023FA46733DE2E53FAE3D2F7F69F93",\n'
        b"    ),\n",
        b'    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (\n'
        b"        102_263,\n"
        b'        "39901F9781610037355BC0AC210110ACC00B3496779456D07A15EEF884971604",\n'
        b"    ),\n",
    )
    replace_exact(
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        149_944,\n"
        b'        "DA31BD4170E826557E1D7D8A767E4B30818C2D57DE43B8C032E4C588CC8202D8",\n'
        b"    ),\n",
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        150_288,\n"
        b'        "B74DD905032B44B347056D2A1D8148377C2F3CCECD3BDEC062CFAF0BEF603F12",\n'
        b"    ),\n",
    )

    replace_exact(
        b'ENTRY_OUTCOME_SCHEMA = "mrie.rule99.public_official_document_text.entry_outcome.v4"',
        b'ENTRY_OUTCOME_SCHEMA = "mrie.rule99.public_official_document_text.entry_outcome.v3"',
    )
    replace_exact(
        b"EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER = (\n"
        b'    "MRIE_RULE99_STAGEA_ACTION_ID",\n',
        b"EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER = (\n"
        b'    "HOMEDRIVE",\n'
        b'    "HOMEPATH",\n'
        b'    "MRIE_RULE99_STAGEA_ACTION_ID",\n',
    )
    replace_exact(
        b'    "TMP",\n'
        b")\n"
        b"EXPECTED_STAGE_A_ENVIRONMENT_NAMES = set(EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER)\n"
        b"LITERAL_EMPTY_STAGE_A_ENVIRONMENT_NAMES: tuple[str, ...] = ()\n"
        b"REMOVED_STAGE_A_ENVIRONMENT_NAMES = (\n"
        b'    "HOMEDRIVE",\n'
        b'    "HOMEPATH",\n'
        b'    "USERDOMAIN",\n'
        b'    "USERNAME",\n'
        b'    "USERPROFILE",\n'
        b")\n",
        b'    "TMP",\n'
        b'    "USERDOMAIN",\n'
        b'    "USERNAME",\n'
        b'    "USERPROFILE",\n'
        b")\n"
        b"EXPECTED_STAGE_A_ENVIRONMENT_NAMES = set(EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER)\n"
        b"LITERAL_EMPTY_STAGE_A_ENVIRONMENT_NAMES = (\n"
        b'    "HOMEDRIVE",\n'
        b'    "HOMEPATH",\n'
        b'    "USERDOMAIN",\n'
        b'    "USERNAME",\n'
        b'    "USERPROFILE",\n'
        b")\n",
    )

    replace_exact(
        b'    expected_names = {\n        "MRIE_RULE99_STAGEA_ACTION_ID",\n',
        b'    expected_names = {\n        "HOMEDRIVE",\n        "HOMEPATH",\n'
        b'        "MRIE_RULE99_STAGEA_ACTION_ID",\n',
    )
    replace_exact(
        b'        "TMP",\n    }\n'
        b"    environment_keys = _ps_hashtable_keys(environment, \"$Expected = [ordered]@{\")\n",
        b'        "TMP",\n        "USERDOMAIN",\n        "USERNAME",\n'
        b'        "USERPROFILE",\n    }\n'
        b"    environment_keys = _ps_hashtable_keys(environment, \"$Expected = [ordered]@{\")\n",
    )
    replace_exact(
        b"    assert len(environment_keys) == len(expected_names) == 17\n",
        b"    assert len(environment_keys) == len(expected_names) == 22\n",
    )
    replace_exact(
        b"    assert LITERAL_EMPTY_STAGE_A_ENVIRONMENT_NAMES == ()\n"
        b"    for removed_name in REMOVED_STAGE_A_ENVIRONMENT_NAMES:\n"
        b"        assert removed_name not in EXPECTED_STAGE_A_ENVIRONMENT_NAMES\n"
        b'        assert f"{removed_name} =" not in environment\n',
        b"    for name in LITERAL_EMPTY_STAGE_A_ENVIRONMENT_NAMES:\n"
        b'        assert f"{name} = \'\'" in environment\n',
    )

    replace_exact(
        b"def test_entry_environment_v4_diagnostic_is_bounded_name_only_and_early_bound() -> None:",
        b"def test_entry_environment_v3_diagnostic_is_bounded_name_only_and_early_bound() -> None:",
    )
    replace_exact(
        b"def test_transport_v4_environment_diagnostic_polarity_preserves_original_refusal() -> None:",
        b"def test_transport_v3_environment_diagnostic_polarity_preserves_original_refusal() -> None:",
    )

    function_start = raw.index(
        b"def test_transport_v3_environment_diagnostic_polarity_preserves_original_refusal() -> None:"
    )
    function_end = raw.index(
        b"\n\ndef test_entry_handler_client_request_and_header_readbacks_are_exact()",
        function_start,
    )
    function_text = raw[function_start:function_end].decode("utf-8")
    numeric_counts = {value: 0 for value in (15, 16, 17, 18, 19)}
    numeric_map = {15: 20, 16: 21, 17: 22, 18: 23, 19: 24}

    def restore_count(match: re.Match[str]) -> str:
        value = int(match.group(0))
        numeric_counts[value] += 1
        return str(numeric_map[value])

    function_text = re.sub(
        r"(?<![A-Za-z0-9_])(?:15|16|17|18|19)(?![A-Za-z0-9_])",
        restore_count,
        function_text,
    )
    assert numeric_counts == {15: 1, 16: 5, 17: 35, 18: 12, 19: 2}

    def replace_function(current: str, predecessor: str, count: int = 1) -> None:
        nonlocal function_text
        assert function_text.count(current) == count, current
        function_text = function_text.replace(current, predecessor, count)

    replace_function(
        '''        *(
            tuple_record(
                "KEYSET_DRIFT",
                "UNKNOWN_ENVIRONMENT_NAME",
                23,
                surplus=(name,),
            )
            for name in REMOVED_STAGE_A_ENVIRONMENT_NAMES
        ),''',
        '        *(tuple_record("KEYSET_DRIFT", "MISSING_ENVIRONMENT_NAME", 21, missing=(name,)) for name in LITERAL_EMPTY_STAGE_A_ENVIRONMENT_NAMES),',
    )
    replace_function(
        '        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 22, surplus=("HOMEDRIVE",)),',
        '        tuple_record("VALUE_DRIFT", "ENVIRONMENT_BINDING_EMPTY", 22, value_drift=("HOMEDRIVE",)),',
    )
    replace_function(
        '''        tuple_record(
            "KEYSET_DRIFT",
            "UNKNOWN_ENVIRONMENT_NAME",
            23,
            surplus=("USERPROFILE",),
            value_drift=("MRIE_RULE99_STAGEA_ENTRY_SHA256",),
        ),''',
        '''        tuple_record(
            "VALUE_DRIFT",
            "ENVIRONMENT_BINDING_EMPTY",
            22,
            value_drift=("MRIE_RULE99_STAGEA_ENTRY_SHA256", "USERPROFILE"),
        ),''',
    )
    replace_function(
        '        tuple_record("KEYSET_DRIFT", "UNKNOWN_ENVIRONMENT_NAME", 23, surplus=("HOMEDRIVE",), value_drift=("TEMP",)),',
        '        tuple_record("VALUE_DRIFT", "TEMP_TMP_MISMATCH", 22, value_drift=("HOMEDRIVE",)),',
    )
    replace_function('        ("PATH", "TEMP"),', '        ("HOMEDRIVE", "TEMP"),')
    replace_function(
        '        ("MRIE_RULE99_STAGEA_ENTRY_SHA256", "SYSTEMROOT"),',
        '        ("MRIE_RULE99_STAGEA_ENTRY_SHA256", "USERPROFILE"),',
    )
    replace_function(
        '                    "PATH": "NONEMPTY_DRIFT_PATH",',
        '                    "HOMEDRIVE": "NONEMPTY_DRIFT_HOMEDRIVE",',
        2,
    )
    replace_function(
        '                ("PATH", "TEMP", "TMP"),',
        '                ("HOMEDRIVE", "TEMP", "TMP"),',
    )
    replace_function(
        '        value_drift=("PATH",),',
        '        value_drift=("HOMEDRIVE",),',
        2,
    )
    raw = (
        raw[:function_start]
        + function_text.encode("utf-8")
        + raw[function_end:]
    )

    replace_exact(b"EXACT_17_MEMBER_MATCH", b"EXACT_22_MEMBER_MATCH", 16)
    replace_exact(
        b"$ExpectedEnvironmentNameCount = 17L",
        b"$ExpectedEnvironmentNameCount = 22L",
        4,
    )

    replace_exact(
        b"def test_entry_emergency_publisher_is_self_contained_and_emits_exact_v4_tuples() -> None:",
        b"def test_entry_emergency_publisher_is_self_contained_and_emits_exact_v3_tuples() -> None:",
    )
    replace_exact(
        b"E2BBADB4DB5962C5061C194D72C98EC34EBC39E078E056E9E6E12F93D048DD3A",
        b"D56E5648A0413D7AABE143B5B5BD6BAE4CEBB7666D4D35CD27F906DB1AAC3EA1",
    )
    replace_exact(b',"expected_name_count":17', b',"expected_name_count":22')
    replace_exact(
        b',"schema":"mrie.rule99.public_official_document_text.entry_outcome.v4"',
        b',"schema":"mrie.rule99.public_official_document_text.entry_outcome.v3"',
    )
    replace_exact(
        b'            "expected_name_count": 17,',
        b'            "expected_name_count": 22,',
    )
    replace_exact(
        b"B6FDD4B622D8906128ACC3E8081EB3A7EAB3BA952B0B3517ADC9C7D4789C0314",
        b"49097A74B986877925924442231459B3278A7EBF77C0AF4235926404F263EF48",
    )
    replace_exact(
        b'    assert "mrie.rule99.public_official_document_text.entry_outcome.v3" not in source\n',
        b"",
    )
    replace_exact(
        b'    assert "mrie.rule99.public_official_document_text.entry_outcome.v3" not in transport\n',
        b"",
    )

    replace_exact(
        b"    assert len(pair_names) == 17\n"
        b"    assert len(set(name.upper() for name in pair_names)) == 17\n",
        b"    assert len(pair_names) == 22\n"
        b"    assert len(set(name.upper() for name in pair_names)) == 22\n",
    )
    replace_exact(
        b"    assert LITERAL_EMPTY_STAGE_A_ENVIRONMENT_NAMES == ()\n"
        b"    for removed_name in REMOVED_STAGE_A_ENVIRONMENT_NAMES:\n"
        b'        assert f\'Object.freeze(["{removed_name}",\' not in environment_preflight\n',
        b"    for name in LITERAL_EMPTY_STAGE_A_ENVIRONMENT_NAMES:\n"
        b'        assert environment_preflight.count(f\'Object.freeze(["{name}", ""])\') == 1\n',
    )
    replace_exact(
        b'        "Object.keys(environment).length !== 17",',
        b'        "Object.keys(environment).length !== 22",',
    )

    replace_exact(
        b"    entry_source = _rule209_reconstructed_rule174_source(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"\n'
        b'    ).decode("utf-8")\n',
        b"    entry_source = _text(ENTRY)\n",
    )
    replace_exact(
        b"    transport_source = _rule209_reconstructed_rule174_source(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"\n'
        b'    ).decode("utf-8")\n'
        b"    current_entry_identity = RULE174_ACCEPTED_SOURCE_IDENTITIES[\n",
        b"    transport_source = _text(TRANSPORT)\n"
        b"    current_entry_identity = FROZEN_IDENTITIES[\n",
    )
    replace_exact(b"EXPECTED_ENTRYPOINT_BYTES = 102_263", b"EXPECTED_ENTRYPOINT_BYTES = 101_055", 2)
    replace_exact(
        b"    assert terminal[\"entry_sha256\"] == RULE174_ACCEPTED_SOURCE_IDENTITIES[\n",
        b"    assert terminal[\"entry_sha256\"] == FROZEN_IDENTITIES[\n",
    )
    replace_exact(
        b"    assert terminal[\"transport_sha256\"] == RULE174_ACCEPTED_SOURCE_IDENTITIES[\n",
        b"    assert terminal[\"transport_sha256\"] == FROZEN_IDENTITIES[\n",
    )

    replace_exact(
        b"    for relative, plan_identity in (\n"
        b"        (\n"
        b'            "scripts/phase3d_rule99_public_official_document_text_entry.ps1",\n'
        b"            (current[\"entry_byte_count\"], current[\"entry_sha256\"]),\n"
        b"        ),\n"
        b"        (\n"
        b'            "scripts/phase3d_rule99_public_official_document_text_transport.mjs",\n'
        b"            (current[\"transport_byte_count\"], current[\"transport_sha256\"]),\n"
        b"        ),\n"
        b"    ):\n"
        b"        historical = _rule209_reconstructed_rule174_source(relative)\n"
        b"        assert (\n"
        b"            len(historical),\n"
        b"            hashlib.sha256(historical).hexdigest().upper(),\n"
        b"        ) == plan_identity\n",
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"\n'
        b"    ) == (current[\"entry_byte_count\"], current[\"entry_sha256\"])\n"
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"\n'
        b"    ) == (current[\"transport_byte_count\"], current[\"transport_sha256\"])\n",
    )

    boundary_current = (
        b"    for relative in RULE174_ACCEPTED_SOURCE_IDENTITIES:\n"
        b"        assert _identity(relative) == FROZEN_IDENTITIES[relative]\n"
    )
    boundary_predecessor = (
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"\n'
        b"    ) == (\n"
        b"        102_263,\n"
        b'        "39901F9781610037355BC0AC210110ACC00B3496779456D07A15EEF884971604",\n'
        b"    )\n"
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"\n'
        b"    ) == (\n"
        b"        150_288,\n"
        b'        "B74DD905032B44B347056D2A1D8148377C2F3CCECD3BDEC062CFAF0BEF603F12",\n'
        b"    )\n"
    )
    replace_exact(boundary_current, boundary_predecessor, 3)

    replace_exact(
        b"    raw = _rule209_reconstructed_rule180_focused_test()\n",
        b'    raw = _bytes("tests/test_phase3d_rule99_public_official_document_text.py")\n',
        3,
    )
    replace_exact(
        b"    rule209_predecessor = _rule209_reconstructed_rule180_focused_test()\n"
        b"    assert _rule180_reconstructed_rule179_focused_test() == rule209_predecessor[\n"
        b"        : rule209_predecessor.index(RULE180_TEST_UPDATE_MARKER)\n"
        b"    ]\n",
        b"    assert _rule180_reconstructed_rule179_focused_test() == _bytes(\n"
        b'        "tests/test_phase3d_rule99_public_official_document_text.py"\n'
        b'    )[: _bytes("tests/test_phase3d_rule99_public_official_document_text.py").index(RULE180_TEST_UPDATE_MARKER)]\n',
    )

    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE209_ACCEPTED_RULE180_FOCUSED_TEST_IDENTITY
    return raw


def test_rule209_focused_test_update_reconstructs_exact_rule180_preimage() -> None:
    reconstructed = _rule209_reconstructed_rule180_focused_test()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE209_ACCEPTED_RULE180_FOCUSED_TEST_IDENTITY


# RULE212_FOCUSED_TEST_UPDATE_START
RULE212_TEST_UPDATE_MARKER = b"\n# RULE212_FOCUSED_TEST_UPDATE_START\n"
RULE212_ACCEPTED_RULE209_FOCUSED_TEST_IDENTITY = (
    520_419,
    "C94566EE6AAB42AAD5ACE21DC513BEA95FF2F779612599178ADCB92CE050AE31",
)
RULE212_ENVIRONMENT_ASSERTION_REGION_IDENTITY = (
    3_135,
    "15B3B368FE7B8A59CDEB34C2DE3AB6C0EA4A4F15FC418FD9C39608CCEFD5AB6E",
)


def _rule212_reconstructed_rule209_focused_test() -> bytes:
    raw = _rule215_reconstructed_rule212_focused_test()
    assert raw.count(RULE212_TEST_UPDATE_MARKER) == 1
    marker_index = raw.index(RULE212_TEST_UPDATE_MARKER)
    assert raw[marker_index - 2 : marker_index] == b"\n\n"
    raw = raw[: marker_index - 1]

    helper_start = raw.index(b"# RULE212_TRANSPORT_PREDECESSOR_HELPER_START")
    helper_end = raw.index(
        b"# RULE212_TRANSPORT_PREDECESSOR_HELPER_END", helper_start
    ) + len(b"# RULE212_TRANSPORT_PREDECESSOR_HELPER_END")
    assert raw[helper_start - 3 : helper_start] == b"\n\n\n"
    assert raw[helper_end : helper_end + 3] == b"\n\n\n"
    raw = raw[:helper_start] + raw[helper_end + 3 :]

    def replace_exact(current: bytes, predecessor: bytes, count: int = 1) -> None:
        nonlocal raw
        assert raw.count(current) == count, current
        raw = raw.replace(current, predecessor, count)

    replace_exact(
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        147_740,\n"
        b'        "F62A3FEE2D7049860DB1B4A09861314C026C09F2F5204695C06C118F9D1DFD30",\n'
        b"    ),\n",
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        149_944,\n"
        b'        "DA31BD4170E826557E1D7D8A767E4B30818C2D57DE43B8C032E4C588CC8202D8",\n'
        b"    ),\n",
    )
    replace_exact(
        b"    raw = (\n"
        b"        _rule212_reconstructed_rule209_transport()\n"
        b'        if relative.endswith("_transport.mjs")\n'
        b"        else _bytes(relative)\n"
        b"    )\n",
        b"    raw = _bytes(relative)\n",
    )
    replace_exact(
        b"    raw = _rule212_reconstructed_rule209_focused_test()\n",
        b'    raw = _bytes("tests/test_phase3d_rule99_public_official_document_text.py")\n',
    )

    region_start = raw.index(b"    property_names = tuple(\n")
    region_end = raw.index(b"\n\n    argument_marker =", region_start)
    current_region = raw[region_start:region_end]
    assert (
        len(current_region),
        hashlib.sha256(current_region).hexdigest().upper(),
    ) == RULE212_ENVIRONMENT_ASSERTION_REGION_IDENTITY
    predecessor_region = br'''    pair_names = tuple(
        re.findall(r'Object\.freeze\(\["([A-Za-z][A-Za-z0-9_]*)",', environment_preflight)
    )
    assert len(pair_names) == 17
    assert len(set(name.upper() for name in pair_names)) == 17
    assert tuple(name.upper() for name in pair_names) == EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER
    assert {name.upper() for name in pair_names} == EXPECTED_STAGE_A_ENVIRONMENT_NAMES
    assert LITERAL_EMPTY_STAGE_A_ENVIRONMENT_NAMES == ()
    for removed_name in REMOVED_STAGE_A_ENVIRONMENT_NAMES:
        assert f'Object.freeze(["{removed_name}",' not in environment_preflight
    for token in (
        'Object.freeze(["MRIE_RULE99_STAGEA_ACTION_ID", actionId])',
        'Object.freeze(["MRIE_RULE99_STAGEA_ATTEMPT", attempt])',
        'Object.freeze(["MRIE_RULE99_STAGEA_ENTRY_PATH", ENTRYPOINT])',
        'Object.freeze(["MRIE_RULE99_STAGEA_ENTRY_SHA256", entry.sha256])',
        'Object.freeze(["MRIE_RULE99_STAGEA_MODE", mode])',
        'Object.freeze(["MRIE_RULE99_STAGEA_PLAN_PATH", expectedPlanPath])',
        'Object.freeze(["MRIE_RULE99_STAGEA_PLAN_SHA256", planSha256])',
        'Object.freeze(["MRIE_RULE99_STAGEA_TRANSPORT_PATH", EXPECTED_TRANSPORT_SOURCE])',
        'Object.freeze(["MRIE_RULE99_STAGEA_TRANSPORT_SHA256", transport.sha256])',
        'Object.freeze(["Path", ""])',
        'Object.freeze(["PATHEXT", ""])',
        'Object.freeze(["PSExecutionPolicyPreference", "Bypass"])',
        'Object.freeze(["PSModulePath", ""])',
        'Object.freeze(["SystemDrive", "C:"])',
        'Object.freeze(["SystemRoot", "C:\\\\Windows"])',
        'Object.freeze(["TEMP", paths.tempRoot])',
        'Object.freeze(["TMP", paths.tempRoot])',
        "const childEnvironmentPairs = Object.freeze([",
        "childEnvironmentPairs.length !== EXPECTED_ENVIRONMENT_NAMES.length",
        "for (let index = 0; index < childEnvironmentPairs.length; index += 1)",
        "normalizedName !== EXPECTED_ENVIRONMENT_NAMES[index]",
        "observedEnvironmentNames.has(normalizedName)",
        "const childEnvironment = Object.create(null)",
        "for (const [name, value] of childEnvironmentPairs)",
        "Object.defineProperty(childEnvironment, name, {",
        "const environment = Object.freeze(childEnvironment)",
        "Object.getPrototypeOf(environment) !== null",
        "Object.keys(environment).length !== 17",
        "Object.hasOwn(environment, name)",
        'environment[name] !== ""',
    ):
        assert token in environment_preflight
    _ordered(
        environment_preflight,
        "const childEnvironmentPairs = Object.freeze([",
        "for (let index = 0; index < childEnvironmentPairs.length; index += 1)",
        "const childEnvironment = Object.create(null)",
        "for (const [name, value] of childEnvironmentPairs)",
        "const environment = Object.freeze(childEnvironment)",
        "Object.hasOwn(environment, name)",
    )
    for forbidden in (
        "process.env",
        "...",
        "Object.assign",
        "Object.fromEntries",
        "delete ",
        "??",
        '|| ""',
    ):
        assert forbidden not in environment_preflight
    assert environment_preflight.index("const environment = Object.freeze(childEnvironment)") < runner.index(
        "const argumentsVector = Object.freeze(["
    )'''
    raw = raw[:region_start] + predecessor_region + raw[region_end:]

    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE212_ACCEPTED_RULE209_FOCUSED_TEST_IDENTITY
    return raw


def test_rule212_focused_test_update_reconstructs_exact_rule209_preimage() -> None:
    reconstructed = _rule212_reconstructed_rule209_focused_test()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE212_ACCEPTED_RULE209_FOCUSED_TEST_IDENTITY


# RULE215_PERMANENT_CORRECTION_UPDATE_START
RULE215_TEST_UPDATE_MARKER = b"\n# RULE215_PERMANENT_CORRECTION_UPDATE_START\n"
RULE215_RULE212_ENTRY_IDENTITY = (
    102_147,
    "4C97C91F174C16A4A6804DE1686E4DD324023FA46733DE2E53FAE3D2F7F69F93",
)
RULE215_RULE212_TRANSPORT_IDENTITY = (
    147_740,
    "F62A3FEE2D7049860DB1B4A09861314C026C09F2F5204695C06C118F9D1DFD30",
)
RULE215_RULE212_FOCUSED_TEST_IDENTITY = (
    531_291,
    "2E8F352F9D84D0938CB0F81B43D8B23934C5CC2878456DBC1100F010A0A8E599",
)
RULE215_ENTRY_IDENTITY = (
    101_838,
    "0CAC97D2A3CC1F1EF1FEC1FDB1FE8932777BE1B66917B9F5DEB2C17B80F3B59E",
)
RULE215_TRANSPORT_IDENTITY = (
    149_944,
    "1181F48BB627AA23E3E8E7CEC158383A94CE1DD93F01B805DBA56B05F766D238",
)
RULE215_ENTRY_NORMAL_CURRENT = b"""    if ($null -eq $Stopwatch) {
        $script:Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()
    }
"""
RULE215_ENTRY_NORMAL_PREDECESSOR = b"""    $StopwatchVariable = Get-Variable -Name Stopwatch -Scope Script -ErrorAction SilentlyContinue
    if ($null -eq $StopwatchVariable -or $null -eq $StopwatchVariable.Value) {
        $script:Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()
    }
"""
RULE215_ENTRY_CATCH_CURRENT = b"""        if ($null -ne $Stopwatch) {
            $Stopwatch.Stop()
        }
"""
RULE215_ENTRY_CATCH_PREDECESSOR = b"""        $StopwatchVariable = Get-Variable -Name Stopwatch -Scope Script -ErrorAction SilentlyContinue
        if ($null -ne $StopwatchVariable -and $null -ne $StopwatchVariable.Value) {
            $StopwatchVariable.Value.Stop()
        }
"""
RULE215_TRANSPORT_RULE212_ENVIRONMENT = br'''  const environment = Object.freeze({
    MRIE_RULE99_STAGEA_ACTION_ID: actionId,
    MRIE_RULE99_STAGEA_ATTEMPT: attempt,
    MRIE_RULE99_STAGEA_ENTRY_PATH: ENTRYPOINT,
    MRIE_RULE99_STAGEA_ENTRY_SHA256: entry.sha256,
    MRIE_RULE99_STAGEA_MODE: mode,
    MRIE_RULE99_STAGEA_PLAN_PATH: expectedPlanPath,
    MRIE_RULE99_STAGEA_PLAN_SHA256: planSha256,
    MRIE_RULE99_STAGEA_TRANSPORT_PATH: EXPECTED_TRANSPORT_SOURCE,
    MRIE_RULE99_STAGEA_TRANSPORT_SHA256: transport.sha256,
    Path: "",
    PATHEXT: "",
    PSExecutionPolicyPreference: "Bypass",
    PSModulePath: "",
    SystemDrive: "C:",
    SystemRoot: "C:\\Windows",
    TEMP: paths.tempRoot,
    TMP: paths.tempRoot,
  });
'''
RULE215_TRANSPORT_RULE209_ENVIRONMENT = br'''  const childEnvironmentPairs = Object.freeze([
    Object.freeze(["MRIE_RULE99_STAGEA_ACTION_ID", actionId]),
    Object.freeze(["MRIE_RULE99_STAGEA_ATTEMPT", attempt]),
    Object.freeze(["MRIE_RULE99_STAGEA_ENTRY_PATH", ENTRYPOINT]),
    Object.freeze(["MRIE_RULE99_STAGEA_ENTRY_SHA256", entry.sha256]),
    Object.freeze(["MRIE_RULE99_STAGEA_MODE", mode]),
    Object.freeze(["MRIE_RULE99_STAGEA_PLAN_PATH", expectedPlanPath]),
    Object.freeze(["MRIE_RULE99_STAGEA_PLAN_SHA256", planSha256]),
    Object.freeze(["MRIE_RULE99_STAGEA_TRANSPORT_PATH", EXPECTED_TRANSPORT_SOURCE]),
    Object.freeze(["MRIE_RULE99_STAGEA_TRANSPORT_SHA256", transport.sha256]),
    Object.freeze(["Path", ""]),
    Object.freeze(["PATHEXT", ""]),
    Object.freeze(["PSExecutionPolicyPreference", "Bypass"]),
    Object.freeze(["PSModulePath", ""]),
    Object.freeze(["SystemDrive", "C:"]),
    Object.freeze(["SystemRoot", "C:\\Windows"]),
    Object.freeze(["TEMP", paths.tempRoot]),
    Object.freeze(["TMP", paths.tempRoot]),
  ]);
  if (childEnvironmentPairs.length !== EXPECTED_ENVIRONMENT_NAMES.length) {
    throw refuse("CHILD_ENVIRONMENT_PAIR_COUNT_MISMATCH");
  }
  const observedEnvironmentNames = new Set();
  for (let index = 0; index < childEnvironmentPairs.length; index += 1) {
    const pair = childEnvironmentPairs[index];
    if (!Array.isArray(pair) || !Object.isFrozen(pair) || pair.length !== 2) {
      throw refuse("CHILD_ENVIRONMENT_PAIR_INVALID");
    }
    const [name, value] = pair;
    if (typeof name !== "string" || typeof value !== "string") {
      throw refuse("CHILD_ENVIRONMENT_PAIR_INVALID");
    }
    const normalizedName = name.toUpperCase();
    if (normalizedName !== EXPECTED_ENVIRONMENT_NAMES[index]) {
      throw refuse("CHILD_ENVIRONMENT_PAIR_ORDER_MISMATCH");
    }
    if (observedEnvironmentNames.has(normalizedName)) {
      throw refuse("CHILD_ENVIRONMENT_PAIR_DUPLICATE");
    }
    observedEnvironmentNames.add(normalizedName);
  }
  for (const name of LITERAL_EMPTY_ENVIRONMENT_NAMES) {
    const index = EXPECTED_ENVIRONMENT_NAMES.indexOf(name);
    if (index < 0 || childEnvironmentPairs[index][1] !== "") {
      throw refuse("CHILD_ENVIRONMENT_LITERAL_EMPTY_MISMATCH");
    }
  }
  const childEnvironment = Object.create(null);
  for (const [name, value] of childEnvironmentPairs) {
    Object.defineProperty(childEnvironment, name, {
      configurable: false,
      enumerable: true,
      value,
      writable: false,
    });
  }
  const environment = Object.freeze(childEnvironment);
  if (Object.getPrototypeOf(environment) !== null || Object.keys(environment).length !== 17) {
    throw refuse("CHILD_ENVIRONMENT_OBJECT_MISMATCH");
  }
  for (const name of LITERAL_EMPTY_ENVIRONMENT_NAMES) {
    if (!Object.hasOwn(environment, name) || environment[name] !== "") {
      throw refuse("CHILD_ENVIRONMENT_LITERAL_EMPTY_MISMATCH");
    }
  }
'''
RULE215_TEST_RULE212_ENVIRONMENT_ASSERTIONS = br'''    property_names = tuple(
        re.findall(
            r"^    ([A-Za-z][A-Za-z0-9_]*): ",
            environment_preflight,
            flags=re.MULTILINE,
        )
    )
    assert property_names == (
        "MRIE_RULE99_STAGEA_ACTION_ID",
        "MRIE_RULE99_STAGEA_ATTEMPT",
        "MRIE_RULE99_STAGEA_ENTRY_PATH",
        "MRIE_RULE99_STAGEA_ENTRY_SHA256",
        "MRIE_RULE99_STAGEA_MODE",
        "MRIE_RULE99_STAGEA_PLAN_PATH",
        "MRIE_RULE99_STAGEA_PLAN_SHA256",
        "MRIE_RULE99_STAGEA_TRANSPORT_PATH",
        "MRIE_RULE99_STAGEA_TRANSPORT_SHA256",
        "Path",
        "PATHEXT",
        "PSExecutionPolicyPreference",
        "PSModulePath",
        "SystemDrive",
        "SystemRoot",
        "TEMP",
        "TMP",
    )
    assert tuple(name.upper() for name in property_names) == EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER
    assert {name.upper() for name in property_names} == EXPECTED_STAGE_A_ENVIRONMENT_NAMES
    assert LITERAL_EMPTY_STAGE_A_ENVIRONMENT_NAMES == ()
    for removed_name in REMOVED_STAGE_A_ENVIRONMENT_NAMES:
        assert f"    {removed_name}:" not in environment_preflight
    for token in (
        "const environment = Object.freeze({",
        "    MRIE_RULE99_STAGEA_ACTION_ID: actionId,",
        "    MRIE_RULE99_STAGEA_ATTEMPT: attempt,",
        "    MRIE_RULE99_STAGEA_ENTRY_PATH: ENTRYPOINT,",
        "    MRIE_RULE99_STAGEA_ENTRY_SHA256: entry.sha256,",
        "    MRIE_RULE99_STAGEA_MODE: mode,",
        "    MRIE_RULE99_STAGEA_PLAN_PATH: expectedPlanPath,",
        "    MRIE_RULE99_STAGEA_PLAN_SHA256: planSha256,",
        "    MRIE_RULE99_STAGEA_TRANSPORT_PATH: EXPECTED_TRANSPORT_SOURCE,",
        "    MRIE_RULE99_STAGEA_TRANSPORT_SHA256: transport.sha256,",
        '    Path: "",',
        '    PATHEXT: "",',
        '    PSExecutionPolicyPreference: "Bypass",',
        '    PSModulePath: "",',
        '    SystemDrive: "C:",',
        '    SystemRoot: "C:\\\\Windows",',
        "    TEMP: paths.tempRoot,",
        "    TMP: paths.tempRoot,",
    ):
        assert token in environment_preflight
    _ordered(
        environment_preflight,
        "const environment = Object.freeze({",
        "    MRIE_RULE99_STAGEA_ACTION_ID: actionId,",
        "    MRIE_RULE99_STAGEA_TRANSPORT_SHA256: transport.sha256,",
        '    Path: "",',
        '    SystemRoot: "C:\\\\Windows",',
        "    TMP: paths.tempRoot,",
        "  });",
    )
    for forbidden in (
        "process.env",
        "...",
        "Object.assign",
        "Object.fromEntries",
        "Object.create(null)",
        "Object.setPrototypeOf",
        "Object.defineProperty",
        "Object.defineProperties",
        "Proxy(",
        "childEnvironmentPairs",
        "delete ",
        "??",
        '|| ""',
        "environment.",
        "environment[",
        "[",
    ):
        assert forbidden not in environment_preflight
    assert environment_preflight.count("const environment = Object.freeze({") == 1
    assert environment_preflight.index("const environment = Object.freeze({") < runner.index(
        "const argumentsVector = Object.freeze(["
    )'''


def _rule215_reconstructed_rule212_entry() -> bytes:
    raw = _rule216_reconstructed_rule215_entry()
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE215_ENTRY_IDENTITY
    assert raw.count(RULE215_ENTRY_NORMAL_CURRENT) == 1
    raw = raw.replace(
        RULE215_ENTRY_NORMAL_CURRENT,
        RULE215_ENTRY_NORMAL_PREDECESSOR,
        1,
    )
    assert raw.count(RULE215_ENTRY_CATCH_CURRENT) == 1
    raw = raw.replace(
        RULE215_ENTRY_CATCH_CURRENT,
        RULE215_ENTRY_CATCH_PREDECESSOR,
        1,
    )
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE215_RULE212_ENTRY_IDENTITY
    return raw


def _rule215_reconstructed_rule212_transport() -> bytes:
    raw = _rule216_reconstructed_rule215_transport()
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE215_TRANSPORT_IDENTITY
    edits = (
        (
            b"0CAC97D2A3CC1F1EF1FEC1FDB1FE8932777BE1B66917B9F5DEB2C17B80F3B59E",
            b"4C97C91F174C16A4A6804DE1686E4DD324023FA46733DE2E53FAE3D2F7F69F93",
        ),
        (
            b"const EXPECTED_ENTRYPOINT_BYTES = 101_838;",
            b"const EXPECTED_ENTRYPOINT_BYTES = 102_147;",
        ),
    )
    for current, predecessor in edits:
        assert raw.count(current) == 1
        raw = raw.replace(current, predecessor, 1)
    assert raw.count(RULE215_TRANSPORT_RULE209_ENVIRONMENT) == 1
    raw = raw.replace(
        RULE215_TRANSPORT_RULE209_ENVIRONMENT,
        RULE215_TRANSPORT_RULE212_ENVIRONMENT,
        1,
    )
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE215_RULE212_TRANSPORT_IDENTITY
    return raw


def _rule215_reconstructed_rule212_focused_test() -> bytes:
    raw = _rule216_reconstructed_rule215_focused_test()
    assert raw.count(RULE215_TEST_UPDATE_MARKER) == 1
    marker_index = raw.index(RULE215_TEST_UPDATE_MARKER)
    assert raw[marker_index - 2 : marker_index] == b"\n\n"
    raw = raw[: marker_index - 1]
    def replace_exact(current: bytes, predecessor: bytes, count: int = 1) -> None:
        nonlocal raw
        assert raw.count(current) == count, current
        raw = raw.replace(current, predecessor, count)

    replace_exact(
        b'    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (\n'
        b"        101_838,\n"
        b'        "0CAC97D2A3CC1F1EF1FEC1FDB1FE8932777BE1B66917B9F5DEB2C17B80F3B59E",\n'
        b"    ),\n",
        b'    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (\n'
        b"        102_147,\n"
        b'        "4C97C91F174C16A4A6804DE1686E4DD324023FA46733DE2E53FAE3D2F7F69F93",\n'
        b"    ),\n",
    )
    replace_exact(
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        149_944,\n"
        b'        "1181F48BB627AA23E3E8E7CEC158383A94CE1DD93F01B805DBA56B05F766D238",\n'
        b"    ),\n",
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        147_740,\n"
        b'        "F62A3FEE2D7049860DB1B4A09861314C026C09F2F5204695C06C118F9D1DFD30",\n'
        b"    ),\n",
    )
    replace_exact(
        b"    raw = _rule215_reconstructed_rule212_transport()\n",
        b'    raw = _bytes("scripts/phase3d_rule99_public_official_document_text_transport.mjs")\n',
    )
    replace_exact(
        b"    raw = _rule215_reconstructed_rule212_focused_test()\n",
        b'    raw = _bytes("tests/test_phase3d_rule99_public_official_document_text.py")\n',
    )
    region_start = raw.index(b"    pair_names = tuple(\n")
    region_end = raw.index(b"\n\n    argument_marker =", region_start)
    raw = (
        raw[:region_start]
        + RULE215_TEST_RULE212_ENVIRONMENT_ASSERTIONS
        + raw[region_end:]
    )
    replace_exact(
        b'    assert source.count("if ($null -eq $Stopwatch)") == 1\n'
        b'    assert source.count("if ($null -ne $Stopwatch)") == 1\n'
        b'    assert source.count("Get-Variable -Name Stopwatch") == 0\n',
        b'    assert source.count("if ($null -eq $Stopwatch)") == 0\n'
        b"    assert source.count(\n"
        b'        "$StopwatchVariable = Get-Variable -Name Stopwatch -Scope Script "\n'
        b'        "-ErrorAction SilentlyContinue"\n'
        b"    ) == 2\n",
    )
    replace_exact(
        b'        "if ($null -eq $Stopwatch)",\n'
        b'        "$script:Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()",\n',
        b'        "$StopwatchVariable = Get-Variable -Name Stopwatch -Scope Script -ErrorAction SilentlyContinue",\n'
        b'        "if ($null -eq $StopwatchVariable -or $null -eq $StopwatchVariable.Value)",\n'
        b'        "$script:Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()",\n',
        2,
    )
    replace_exact(
        b'        "if ($null -ne $Stopwatch)",\n'
        b'        "$Stopwatch.Stop()",\n',
        b'        "$StopwatchVariable = Get-Variable -Name Stopwatch -Scope Script -ErrorAction SilentlyContinue",\n'
        b'        "if ($null -ne $StopwatchVariable -and $null -ne $StopwatchVariable.Value)",\n'
        b'        "$StopwatchVariable.Value.Stop()",\n',
    )
    replace_exact(
        b'    ) < outcome_catch.index("$Stopwatch.Stop()")\n',
        b'    ) < outcome_catch.index("$StopwatchVariable.Value.Stop()")\n',
    )
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE215_RULE212_FOCUSED_TEST_IDENTITY
    return raw


def test_rule215_entry_exact_inverse_and_direct_stopwatch_guards() -> None:
    rule215_entry = _rule216_reconstructed_rule215_entry()
    assert (
        len(rule215_entry),
        hashlib.sha256(rule215_entry).hexdigest().upper(),
    ) == RULE215_ENTRY_IDENTITY
    reconstructed = _rule215_reconstructed_rule212_entry()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE215_RULE212_ENTRY_IDENTITY
    source = _text(ENTRY)
    assert source.count("$Stopwatch = $null") == 1
    assert source.count("Get-Variable -Name Stopwatch") == 0
    assert source.count("if ($null -eq $Stopwatch)") == 1
    assert source.count("if ($null -ne $Stopwatch)") == 1
    assert source.count("$script:Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()") == 1
    assert source.count("$Stopwatch.Stop()") == 2
    assert source.index("$Stopwatch = $null") < source.index(
        "$script:NormalOutcomePublicationReady = $true"
    )
    normal = source[source.index("$OutcomeAttempted = $true") :]
    _ordered(
        normal,
        "$OutcomeAttempted = $true",
        "if ($null -eq $Stopwatch)",
        "$script:Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()",
        "$Status = 'ENTRY_SUCCESS'",
    )
    catch = normal[normal.index("catch {\n    [Console]::Error.Write") :]
    _ordered(
        catch,
        "try {",
        "if ($null -ne $Stopwatch)",
        "$Stopwatch.Stop()",
        "catch {}",
        "exit 70",
    )


def test_rule215_transport_exact_inverse_and_permanent_environment() -> None:
    rule215_transport = _rule216_reconstructed_rule215_transport()
    assert (
        len(rule215_transport),
        hashlib.sha256(rule215_transport).hexdigest().upper(),
    ) == RULE215_TRANSPORT_IDENTITY
    reconstructed = _rule215_reconstructed_rule212_transport()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE215_RULE212_TRANSPORT_IDENTITY
    raw = _rule216_reconstructed_rule215_transport()
    assert raw.count(RULE215_TRANSPORT_RULE209_ENVIRONMENT) == 1
    assert RULE215_TRANSPORT_RULE212_ENVIRONMENT not in raw
    text = raw.decode("utf-8", "strict")
    assert text.count("const childEnvironment = Object.create(null);") == 1
    assert text.count("const environment = Object.freeze(childEnvironment);") == 1
    assert "const environment = Object.freeze({" not in text
    assert RULE215_ENTRY_IDENTITY[1] in text
    assert f"const EXPECTED_ENTRYPOINT_BYTES = {RULE215_ENTRY_IDENTITY[0]:_};" in text


def test_rule215_focused_test_exact_inverse_and_predecessor_chain() -> None:
    import ast

    reconstructed = _rule215_reconstructed_rule212_focused_test()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE215_RULE212_FOCUSED_TEST_IDENTITY
    assert (
        len(_rule212_reconstructed_rule209_transport()),
        hashlib.sha256(_rule212_reconstructed_rule209_transport()).hexdigest().upper(),
    ) == RULE209_ACCEPTED_CURRENT_TRANSPORT_IDENTITY
    rule209_test = _rule212_reconstructed_rule209_focused_test()
    assert (
        len(rule209_test),
        hashlib.sha256(rule209_test).hexdigest().upper(),
    ) == RULE212_ACCEPTED_RULE209_FOCUSED_TEST_IDENTITY
    raw = _bytes("tests/test_phase3d_rule99_public_official_document_text.py")
    assert raw.count(RULE215_TEST_UPDATE_MARKER) == 1
    ast.parse(raw.decode("utf-8", "strict"))


# RULE216_PREVALIDATION_ENVIRONMENT_NORMALIZATION_UPDATE_START
RULE216_TEST_UPDATE_MARKER = (
    b"\n# RULE216_PREVALIDATION_ENVIRONMENT_NORMALIZATION_UPDATE_START\n"
)
RULE216_RULE215_ENTRY_IDENTITY = (
    101_838,
    "0CAC97D2A3CC1F1EF1FEC1FDB1FE8932777BE1B66917B9F5DEB2C17B80F3B59E",
)
RULE216_RULE215_TRANSPORT_IDENTITY = (
    149_944,
    "1181F48BB627AA23E3E8E7CEC158383A94CE1DD93F01B805DBA56B05F766D238",
)
RULE216_RULE215_FOCUSED_TEST_IDENTITY = (
    548_403,
    "F81483D3EED5E83AE6395798A05E2E7F2824EBEF497BB1522F1564EA87F1BD7A",
)
RULE216_ENTRY_IDENTITY = (
    102_238,
    "36B78E6505F51AFBB9C21A191310E48BEAC66BEF004F8A015954A8F3D2B45000",
)
RULE216_TRANSPORT_IDENTITY = (
    149_944,
    "0D32A5FC46D817DEF1E5894144A0C5214CBE608E48753E98A534D926501B219C",
)
RULE216_ENTRY_NORMALIZATION_CURRENT = b"""$PretrustStartupEnvironmentNamesToRemove = @(
    'HOMEDRIVE'
    'HOMEPATH'
    'USERDOMAIN'
    'USERNAME'
    'USERPROFILE'
)
foreach ($PretrustStartupEnvironmentNameToRemove in $PretrustStartupEnvironmentNamesToRemove) {
    [System.Environment]::SetEnvironmentVariable(
        $PretrustStartupEnvironmentNameToRemove,
        $null,
        [System.EnvironmentVariableTarget]::Process
    )
}

"""


def _rule216_reconstructed_rule215_entry() -> bytes:
    raw = _rule218_reconstructed_rule216_entry()
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE216_ENTRY_IDENTITY
    assert raw.count(RULE216_ENTRY_NORMALIZATION_CURRENT) == 1
    raw = raw.replace(RULE216_ENTRY_NORMALIZATION_CURRENT, b"", 1)
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE216_RULE215_ENTRY_IDENTITY
    return raw


def _rule216_reconstructed_rule215_transport() -> bytes:
    raw = _rule218_reconstructed_rule216_transport()
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE216_TRANSPORT_IDENTITY
    edits = (
        (
            b"36B78E6505F51AFBB9C21A191310E48BEAC66BEF004F8A015954A8F3D2B45000",
            b"0CAC97D2A3CC1F1EF1FEC1FDB1FE8932777BE1B66917B9F5DEB2C17B80F3B59E",
        ),
        (
            b"const EXPECTED_ENTRYPOINT_BYTES = 102_238;",
            b"const EXPECTED_ENTRYPOINT_BYTES = 101_838;",
        ),
    )
    for current, predecessor in edits:
        assert raw.count(current) == 1
        raw = raw.replace(current, predecessor, 1)
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE216_RULE215_TRANSPORT_IDENTITY
    return raw


def _rule216_reconstructed_rule215_focused_test() -> bytes:
    raw = _rule218_reconstructed_rule216_focused_test()
    assert raw.count(RULE216_TEST_UPDATE_MARKER) == 1
    marker_index = raw.index(RULE216_TEST_UPDATE_MARKER)
    assert raw[marker_index - 2 : marker_index] == b"\n\n"
    raw = raw[: marker_index - 1]

    def replace_exact(current: bytes, predecessor: bytes, count: int = 1) -> None:
        nonlocal raw
        assert raw.count(current) == count, current
        raw = raw.replace(current, predecessor, count)

    replace_exact(
        b'    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (\n'
        b"        102_238,\n"
        b'        "36B78E6505F51AFBB9C21A191310E48BEAC66BEF004F8A015954A8F3D2B45000",\n'
        b"    ),\n",
        b'    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (\n'
        b"        101_838,\n"
        b'        "0CAC97D2A3CC1F1EF1FEC1FDB1FE8932777BE1B66917B9F5DEB2C17B80F3B59E",\n'
        b"    ),\n",
    )
    replace_exact(
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        149_944,\n"
        b'        "0D32A5FC46D817DEF1E5894144A0C5214CBE608E48753E98A534D926501B219C",\n'
        b"    ),\n",
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        149_944,\n"
        b'        "1181F48BB627AA23E3E8E7CEC158383A94CE1DD93F01B805DBA56B05F766D238",\n'
        b"    ),\n",
    )
    replace_exact(
        b"def _rule215_reconstructed_rule212_entry() -> bytes:\n"
        b"    raw = _rule216_reconstructed_rule215_entry()\n"
        b"    assert (\n"
        b"        len(raw),\n"
        b"        hashlib.sha256(raw).hexdigest().upper(),\n"
        b"    ) == RULE215_ENTRY_IDENTITY\n",
        b"def _rule215_reconstructed_rule212_entry() -> bytes:\n"
        b'    raw = _bytes("scripts/phase3d_rule99_public_official_document_text_entry.ps1")\n'
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"\n'
        b"    ) == RULE215_ENTRY_IDENTITY\n",
    )
    replace_exact(
        b"def _rule215_reconstructed_rule212_transport() -> bytes:\n"
        b"    raw = _rule216_reconstructed_rule215_transport()\n"
        b"    assert (\n"
        b"        len(raw),\n"
        b"        hashlib.sha256(raw).hexdigest().upper(),\n"
        b"    ) == RULE215_TRANSPORT_IDENTITY\n",
        b"def _rule215_reconstructed_rule212_transport() -> bytes:\n"
        b'    raw = _bytes("scripts/phase3d_rule99_public_official_document_text_transport.mjs")\n'
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"\n'
        b"    ) == RULE215_TRANSPORT_IDENTITY\n",
    )
    replace_exact(
        b"    raw = _rule216_reconstructed_rule215_focused_test()\n",
        b'    raw = _bytes("tests/test_phase3d_rule99_public_official_document_text.py")\n',
    )
    replace_exact(
        b"def test_rule215_entry_exact_inverse_and_direct_stopwatch_guards() -> None:\n"
        b"    rule215_entry = _rule216_reconstructed_rule215_entry()\n"
        b"    assert (\n"
        b"        len(rule215_entry),\n"
        b"        hashlib.sha256(rule215_entry).hexdigest().upper(),\n"
        b"    ) == RULE215_ENTRY_IDENTITY\n",
        b"def test_rule215_entry_exact_inverse_and_direct_stopwatch_guards() -> None:\n"
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"\n'
        b"    ) == RULE215_ENTRY_IDENTITY\n",
    )
    replace_exact(
        b"def test_rule215_transport_exact_inverse_and_permanent_environment() -> None:\n"
        b"    rule215_transport = _rule216_reconstructed_rule215_transport()\n"
        b"    assert (\n"
        b"        len(rule215_transport),\n"
        b"        hashlib.sha256(rule215_transport).hexdigest().upper(),\n"
        b"    ) == RULE215_TRANSPORT_IDENTITY\n",
        b"def test_rule215_transport_exact_inverse_and_permanent_environment() -> None:\n"
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"\n'
        b"    ) == RULE215_TRANSPORT_IDENTITY\n",
    )
    replace_exact(
        b"    raw = _rule216_reconstructed_rule215_transport()\n",
        b'    raw = _bytes("scripts/phase3d_rule99_public_official_document_text_transport.mjs")\n',
    )
    replace_exact(
        b"    raw = (\n"
        b"        _rule212_reconstructed_rule209_transport()\n"
        b'        if relative.endswith("_transport.mjs")\n'
        b"        else (\n"
        b"            _rule215_reconstructed_rule212_entry()\n"
        b'            if relative.endswith("_entry.ps1")\n'
        b"            else _bytes(relative)\n"
        b"        )\n"
        b"    )\n",
        b"    raw = (\n"
        b"        _rule212_reconstructed_rule209_transport()\n"
        b'        if relative.endswith("_transport.mjs")\n'
        b"        else _bytes(relative)\n"
        b"    )\n",
    )
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE216_RULE215_FOCUSED_TEST_IDENTITY
    return raw


def test_rule216_entry_exact_inverse_and_prevalidation_normalization() -> None:
    rule216_entry = _rule218_reconstructed_rule216_entry()
    assert (
        len(rule216_entry),
        hashlib.sha256(rule216_entry).hexdigest().upper(),
    ) == RULE216_ENTRY_IDENTITY
    reconstructed = _rule216_reconstructed_rule215_entry()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE216_RULE215_ENTRY_IDENTITY
    source = rule216_entry.decode("utf-8", "strict")
    normalization = RULE216_ENTRY_NORMALIZATION_CURRENT.decode("utf-8", "strict")
    assert source.count(normalization) == 1
    assert source.count("[System.Environment]::SetEnvironmentVariable(") == 1
    startup = _unique_span(
        source,
        "$script:PSModuleAutoLoadingPreference = 'None'",
        "$ProjectRoot = 'C:\\Projects\\Market Rotation Intelligence Engine'",
    )
    assert _ps_array_literals(
        startup,
        "$PretrustStartupEnvironmentNamesToRemove = @(",
    ) == REMOVED_STAGE_A_ENVIRONMENT_NAMES
    assert startup.count(
        "foreach ($PretrustStartupEnvironmentNameToRemove in "
        "$PretrustStartupEnvironmentNamesToRemove) {"
    ) == 1
    assert startup.count("$PretrustStartupEnvironmentNameToRemove,") == 1
    assert startup.count("$null,") == 1
    assert startup.count("[System.EnvironmentVariableTarget]::Process") == 1
    _ordered(
        startup,
        "$script:PSModuleAutoLoadingPreference = 'None'",
        "$global:PSModuleAutoLoadingPreference = 'None'",
        "$ErrorActionPreference = 'Stop'",
        "Set-StrictMode -Version 2.0",
        "$PretrustStartupEnvironmentNamesToRemove = @(",
        "'HOMEDRIVE'",
        "'HOMEPATH'",
        "'USERDOMAIN'",
        "'USERNAME'",
        "'USERPROFILE'",
        "foreach ($PretrustStartupEnvironmentNameToRemove",
        "[System.Environment]::SetEnvironmentVariable(",
        "$PretrustStartupEnvironmentNameToRemove,",
        "$null,",
        "[System.EnvironmentVariableTarget]::Process",
    )
    for forbidden in (
        "[Environment]::GetEnvironmentVariable",
        "[Environment]::GetEnvironmentVariables",
        "$env:",
        "Env:",
        "Get-Item",
        "Get-ChildItem",
        "Test-Path",
        ".Remove(",
        ".Clear(",
        "try {",
        "catch {",
        "if (",
        "[Console]",
    ):
        assert forbidden not in startup
    for removed_name in REMOVED_STAGE_A_ENVIRONMENT_NAMES:
        assert source.count(f"'{removed_name}'") == 1
    captured_environment_names = re.findall(
        r"\[Environment\]::GetEnvironmentVariable\(\s*'([^']+)'",
        source,
    )
    assert captured_environment_names == [
        "MRIE_RULE99_STAGEA_ENTRY_SHA256",
        "MRIE_RULE99_STAGEA_TRANSPORT_SHA256",
        "MRIE_RULE99_STAGEA_ENTRY_SHA256",
        "MRIE_RULE99_STAGEA_TRANSPORT_SHA256",
    ]
    normalization_index = source.index(
        "$PretrustStartupEnvironmentNamesToRemove = @("
    )
    for later_token in (
        "$ProjectRoot = 'C:\\Projects\\Market Rotation Intelligence Engine'",
        "$RawLaunchEntrySha256Binding = [string] [Environment]::GetEnvironmentVariable(",
        "$RawLaunchTransportSha256Binding = [string] [Environment]::GetEnvironmentVariable(",
        "[Environment]::GetEnvironmentVariables('Process')",
        "$Environment = Assert-MrieExactEnvironment $DerivedPlanPath $DerivedTempRoot",
        "$Stopwatch = $null",
        "$EntryPath = [System.IO.Path]::Combine(",
    ):
        assert normalization_index < source.index(later_token)
    assert normalization_index < source.rindex(
        "$EmergencyRefusal = Publish-MrieStageAPrecommonFatalOutcome"
    )
    environment = _function_block(source, "Assert-MrieExactEnvironment")
    assert "[System.Environment]::SetEnvironmentVariable(" not in environment
    assert environment.count("[Environment]::GetEnvironmentVariables('Process')") == 1
    assert _ps_hashtable_keys(environment, "$Expected = [ordered]@{") == (
        "MRIE_RULE99_STAGEA_ACTION_ID",
        "MRIE_RULE99_STAGEA_ATTEMPT",
        "MRIE_RULE99_STAGEA_ENTRY_PATH",
        "MRIE_RULE99_STAGEA_ENTRY_SHA256",
        "MRIE_RULE99_STAGEA_MODE",
        "MRIE_RULE99_STAGEA_PLAN_PATH",
        "MRIE_RULE99_STAGEA_PLAN_SHA256",
        "MRIE_RULE99_STAGEA_TRANSPORT_PATH",
        "MRIE_RULE99_STAGEA_TRANSPORT_SHA256",
        "Path",
        "PATHEXT",
        "PSExecutionPolicyPreference",
        "PSModulePath",
        "SystemDrive",
        "SystemRoot",
        "TEMP",
        "TMP",
    )
    assert "EXACT_17_MEMBER_MATCH" in environment
    assert "UNKNOWN_ENVIRONMENT_NAME" in environment
    assert "MISSING_ENVIRONMENT_NAME" in environment
    assert "ENVIRONMENT_VALUE_DRIFT" in environment


def test_rule216_transport_exact_inverse_and_entry_pin_only() -> None:
    rule216_transport = _rule218_reconstructed_rule216_transport()
    assert (
        len(rule216_transport),
        hashlib.sha256(rule216_transport).hexdigest().upper(),
    ) == RULE216_TRANSPORT_IDENTITY
    reconstructed = _rule216_reconstructed_rule215_transport()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE216_RULE215_TRANSPORT_IDENTITY
    raw = rule216_transport
    text = raw.decode("utf-8", "strict")
    assert text.count(RULE216_ENTRY_IDENTITY[1]) == 1
    assert text.count(
        f"const EXPECTED_ENTRYPOINT_BYTES = {RULE216_ENTRY_IDENTITY[0]:_};"
    ) == 1
    assert text.count("const childEnvironment = Object.create(null);") == 1
    assert text.count("const environment = Object.freeze(childEnvironment);") == 1
    assert "const environment = Object.freeze({" not in text
    for removed_name in REMOVED_STAGE_A_ENVIRONMENT_NAMES:
        assert removed_name not in text


def test_rule216_focused_test_exact_inverse_and_predecessor_chain() -> None:
    import ast

    reconstructed = _rule216_reconstructed_rule215_focused_test()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE216_RULE215_FOCUSED_TEST_IDENTITY
    rule212_entry = _rule215_reconstructed_rule212_entry()
    assert (
        len(rule212_entry),
        hashlib.sha256(rule212_entry).hexdigest().upper(),
    ) == RULE215_RULE212_ENTRY_IDENTITY
    rule212_transport = _rule215_reconstructed_rule212_transport()
    assert (
        len(rule212_transport),
        hashlib.sha256(rule212_transport).hexdigest().upper(),
    ) == RULE215_RULE212_TRANSPORT_IDENTITY
    rule212_test = _rule215_reconstructed_rule212_focused_test()
    assert (
        len(rule212_test),
        hashlib.sha256(rule212_test).hexdigest().upper(),
    ) == RULE215_RULE212_FOCUSED_TEST_IDENTITY
    raw = _rule218_reconstructed_rule216_focused_test()
    assert raw.count(RULE216_TEST_UPDATE_MARKER) == 1
    ast.parse(raw.decode("utf-8", "strict"))


# RULE218_FIXED_PATHEXT_SENTINEL_NORMALIZATION_UPDATE_START
RULE218_TEST_UPDATE_MARKER = (
    b"\n# RULE218_FIXED_PATHEXT_SENTINEL_NORMALIZATION_UPDATE_START\n"
)
RULE218_RULE216_ENTRY_IDENTITY = (
    102_238,
    "36B78E6505F51AFBB9C21A191310E48BEAC66BEF004F8A015954A8F3D2B45000",
)
RULE218_RULE216_TRANSPORT_IDENTITY = (
    149_944,
    "0D32A5FC46D817DEF1E5894144A0C5214CBE608E48753E98A534D926501B219C",
)
RULE218_RULE216_FOCUSED_TEST_IDENTITY = (
    563_281,
    "CAFD0821D18AE69CCF798E61114C691D803782452994F6552B0A167C8E99CE92",
)
RULE218_ENTRY_IDENTITY = (
    102_371,
    "EA90E84B1FBF6CBB7F4BD4D553E82DFBE2B2F2686036566CC74EB23AC36B0BF5",
)
RULE218_TRANSPORT_IDENTITY = (
    149_958,
    "E24DEF243D4ED3568AD155D46EAC08267051E71212146ED7F225CC5E4AE3219D",
)
RULE218_PATHEXT_SENTINEL = ".MRIE_SENTINEL"
RULE218_ENTRY_SENTINEL_SETTER_CURRENT = (
    b"[System.Environment]::SetEnvironmentVariable("
    b"'PATHEXT', '.MRIE_SENTINEL', "
    b"[System.EnvironmentVariableTarget]::Process)\n"
)
RULE218_ENTRY_EXPECTED_CURRENT = b"        PATHEXT = '.MRIE_SENTINEL'\n"
RULE218_ENTRY_EXPECTED_PREDECESSOR = b"        PATHEXT = ''\n"
RULE218_TRANSPORT_PATHEXT_CURRENT = (
    b'    Object.freeze(["PATHEXT", ".MRIE_SENTINEL"]),\n'
)
RULE218_TRANSPORT_PATHEXT_PREDECESSOR = (
    b'    Object.freeze(["PATHEXT", ""]),\n'
)


def _rule218_reconstructed_rule216_entry() -> bytes:
    raw = _rule219_reconstructed_rule218_entry()
    assert (len(raw), hashlib.sha256(raw).hexdigest().upper()) == (
        RULE218_ENTRY_IDENTITY
    )
    assert raw.count(RULE218_ENTRY_SENTINEL_SETTER_CURRENT) == 1
    assert raw.count(RULE218_ENTRY_EXPECTED_CURRENT) == 1
    raw = raw.replace(RULE218_ENTRY_SENTINEL_SETTER_CURRENT, b"", 1)
    raw = raw.replace(
        RULE218_ENTRY_EXPECTED_CURRENT,
        RULE218_ENTRY_EXPECTED_PREDECESSOR,
        1,
    )
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE218_RULE216_ENTRY_IDENTITY
    return raw


def _rule218_reconstructed_rule216_transport() -> bytes:
    raw = _rule219_reconstructed_rule218_transport()
    assert (len(raw), hashlib.sha256(raw).hexdigest().upper()) == (
        RULE218_TRANSPORT_IDENTITY
    )
    edits = (
        (
            b"EA90E84B1FBF6CBB7F4BD4D553E82DFBE2B2F2686036566CC74EB23AC36B0BF5",
            b"36B78E6505F51AFBB9C21A191310E48BEAC66BEF004F8A015954A8F3D2B45000",
        ),
        (
            b"const EXPECTED_ENTRYPOINT_BYTES = 102_371;",
            b"const EXPECTED_ENTRYPOINT_BYTES = 102_238;",
        ),
        (
            RULE218_TRANSPORT_PATHEXT_CURRENT,
            RULE218_TRANSPORT_PATHEXT_PREDECESSOR,
        ),
    )
    for current, predecessor in edits:
        assert raw.count(current) == 1
        raw = raw.replace(current, predecessor, 1)
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE218_RULE216_TRANSPORT_IDENTITY
    return raw


def _rule218_reconstructed_rule216_focused_test() -> bytes:
    raw = _rule219_reconstructed_rule218_focused_test()
    assert raw.count(RULE218_TEST_UPDATE_MARKER) == 1
    marker_index = raw.index(RULE218_TEST_UPDATE_MARKER)
    assert raw[marker_index - 2 : marker_index] == b"\n\n"
    raw = raw[: marker_index - 1]

    def replace_exact(current: bytes, predecessor: bytes, count: int = 1) -> None:
        nonlocal raw
        assert raw.count(current) == count, current
        raw = raw.replace(current, predecessor, count)

    replace_exact(
        b'    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (\n'
        b"        102_371,\n"
        b'        "EA90E84B1FBF6CBB7F4BD4D553E82DFBE2B2F2686036566CC74EB23AC36B0BF5",\n'
        b"    ),\n",
        b'    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (\n'
        b"        102_238,\n"
        b'        "36B78E6505F51AFBB9C21A191310E48BEAC66BEF004F8A015954A8F3D2B45000",\n'
        b"    ),\n",
    )
    replace_exact(
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        149_958,\n"
        b'        "E24DEF243D4ED3568AD155D46EAC08267051E71212146ED7F225CC5E4AE3219D",\n'
        b"    ),\n",
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        149_944,\n"
        b'        "0D32A5FC46D817DEF1E5894144A0C5214CBE608E48753E98A534D926501B219C",\n'
        b"    ),\n",
    )
    replace_exact(
        b'    assert "PATHEXT = \'.MRIE_SENTINEL\'" in environment\n',
        b'    assert "PATHEXT = \'\'" in environment\n',
    )
    replace_exact(
        b'        \'Object.freeze(["PATHEXT", ".MRIE_SENTINEL"])\',\n',
        b'        \'Object.freeze(["PATHEXT", ""])\',\n',
    )
    replace_exact(
        b"def _rule216_reconstructed_rule215_entry() -> bytes:\n"
        b"    raw = _rule218_reconstructed_rule216_entry()\n"
        b"    assert (\n"
        b"        len(raw),\n"
        b"        hashlib.sha256(raw).hexdigest().upper(),\n"
        b"    ) == RULE216_ENTRY_IDENTITY\n",
        b"def _rule216_reconstructed_rule215_entry() -> bytes:\n"
        b'    raw = _bytes("scripts/phase3d_rule99_public_official_document_text_entry.ps1")\n'
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"\n'
        b"    ) == RULE216_ENTRY_IDENTITY\n",
    )
    replace_exact(
        b"def _rule216_reconstructed_rule215_transport() -> bytes:\n"
        b"    raw = _rule218_reconstructed_rule216_transport()\n"
        b"    assert (\n"
        b"        len(raw),\n"
        b"        hashlib.sha256(raw).hexdigest().upper(),\n"
        b"    ) == RULE216_TRANSPORT_IDENTITY\n",
        b"def _rule216_reconstructed_rule215_transport() -> bytes:\n"
        b'    raw = _bytes("scripts/phase3d_rule99_public_official_document_text_transport.mjs")\n'
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"\n'
        b"    ) == RULE216_TRANSPORT_IDENTITY\n",
    )
    replace_exact(
        b"    raw = _rule218_reconstructed_rule216_focused_test()\n",
        b'    raw = _bytes("tests/test_phase3d_rule99_public_official_document_text.py")\n',
        2,
    )
    replace_exact(
        b"def test_rule216_entry_exact_inverse_and_prevalidation_normalization() -> None:\n"
        b"    rule216_entry = _rule218_reconstructed_rule216_entry()\n"
        b"    assert (\n"
        b"        len(rule216_entry),\n"
        b"        hashlib.sha256(rule216_entry).hexdigest().upper(),\n"
        b"    ) == RULE216_ENTRY_IDENTITY\n",
        b"def test_rule216_entry_exact_inverse_and_prevalidation_normalization() -> None:\n"
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"\n'
        b"    ) == RULE216_ENTRY_IDENTITY\n",
    )
    replace_exact(
        b'    source = rule216_entry.decode("utf-8", "strict")\n',
        b"    source = _text(ENTRY)\n",
    )
    replace_exact(
        b"def test_rule216_transport_exact_inverse_and_entry_pin_only() -> None:\n"
        b"    rule216_transport = _rule218_reconstructed_rule216_transport()\n"
        b"    assert (\n"
        b"        len(rule216_transport),\n"
        b"        hashlib.sha256(rule216_transport).hexdigest().upper(),\n"
        b"    ) == RULE216_TRANSPORT_IDENTITY\n",
        b"def test_rule216_transport_exact_inverse_and_entry_pin_only() -> None:\n"
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"\n'
        b"    ) == RULE216_TRANSPORT_IDENTITY\n",
    )
    replace_exact(
        b"    raw = rule216_transport\n",
        b'    raw = _bytes("scripts/phase3d_rule99_public_official_document_text_transport.mjs")\n',
    )
    assert b"rule218" not in raw.lower()
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE218_RULE216_FOCUSED_TEST_IDENTITY
    return raw


def test_rule218_entry_exact_inverse_and_sentinel_normalization() -> None:
    rule218_entry = _rule219_reconstructed_rule218_entry()
    assert (len(rule218_entry), hashlib.sha256(rule218_entry).hexdigest().upper()) == (
        RULE218_ENTRY_IDENTITY
    )
    reconstructed = _rule218_reconstructed_rule216_entry()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE218_RULE216_ENTRY_IDENTITY
    source = rule218_entry.decode("utf-8", "strict")
    setter = RULE218_ENTRY_SENTINEL_SETTER_CURRENT.decode("utf-8", "strict").rstrip(
        "\n"
    )
    assert source.count("[System.Environment]::SetEnvironmentVariable(") == 2
    assert source.count(setter) == 1
    assert source.count(RULE218_PATHEXT_SENTINEL) == 2
    startup = _unique_span(
        source,
        "$script:PSModuleAutoLoadingPreference = 'None'",
        "$ProjectRoot = 'C:\\Projects\\Market Rotation Intelligence Engine'",
    )
    assert _ps_array_literals(
        startup,
        "$PretrustStartupEnvironmentNamesToRemove = @(",
    ) == REMOVED_STAGE_A_ENVIRONMENT_NAMES
    assert startup.count(
        "foreach ($PretrustStartupEnvironmentNameToRemove in "
        "$PretrustStartupEnvironmentNamesToRemove) {"
    ) == 1
    assert startup.count("[System.Environment]::SetEnvironmentVariable(") == 2
    assert startup.count("$null,") == 1
    assert startup.count("[System.EnvironmentVariableTarget]::Process") == 2
    _ordered(
        startup,
        "$PretrustStartupEnvironmentNamesToRemove = @(",
        "foreach ($PretrustStartupEnvironmentNameToRemove",
        "$PretrustStartupEnvironmentNameToRemove,",
        "$null,",
        "[System.EnvironmentVariableTarget]::Process",
        setter,
    )
    for forbidden in (
        "[Environment]::GetEnvironmentVariable",
        "[Environment]::GetEnvironmentVariables",
        "$env:",
        "Env:",
        "Get-Item",
        "Get-ChildItem",
        "Test-Path",
        "if (",
        "try {",
        "catch {",
        ".COM",
        ".EXE",
        ".BAT",
        ".CMD",
        ";",
    ):
        assert forbidden not in startup
    setter_index = source.index(setter)
    for later_token in (
        "$ProjectRoot = 'C:\\Projects\\Market Rotation Intelligence Engine'",
        "$RawLaunchEntrySha256Binding = [string] [Environment]::GetEnvironmentVariable(",
        "$RawLaunchTransportSha256Binding = [string] [Environment]::GetEnvironmentVariable(",
        "[Environment]::GetEnvironmentVariables('Process')",
        "$Environment = Assert-MrieExactEnvironment $DerivedPlanPath $DerivedTempRoot",
        "$Stopwatch = $null",
        "$EntryPath = [System.IO.Path]::Combine(",
    ):
        assert setter_index < source.index(later_token)
    environment = _function_block(source, "Assert-MrieExactEnvironment")
    assert environment.count("PATHEXT = '.MRIE_SENTINEL'") == 1
    assert "PATHEXT = ''" not in environment
    assert environment.count("[Environment]::GetEnvironmentVariables('Process')") == 1
    assert "[System.Environment]::SetEnvironmentVariable(" not in environment
    assert _ps_hashtable_keys(environment, "$Expected = [ordered]@{") == (
        "MRIE_RULE99_STAGEA_ACTION_ID",
        "MRIE_RULE99_STAGEA_ATTEMPT",
        "MRIE_RULE99_STAGEA_ENTRY_PATH",
        "MRIE_RULE99_STAGEA_ENTRY_SHA256",
        "MRIE_RULE99_STAGEA_MODE",
        "MRIE_RULE99_STAGEA_PLAN_PATH",
        "MRIE_RULE99_STAGEA_PLAN_SHA256",
        "MRIE_RULE99_STAGEA_TRANSPORT_PATH",
        "MRIE_RULE99_STAGEA_TRANSPORT_SHA256",
        "Path",
        "PATHEXT",
        "PSExecutionPolicyPreference",
        "PSModulePath",
        "SystemDrive",
        "SystemRoot",
        "TEMP",
        "TMP",
    )
    assert "EXACT_17_MEMBER_MATCH" in environment
    assert "ENVIRONMENT_VALUE_DRIFT" in environment


def test_rule218_transport_exact_inverse_and_sentinel_launch_binding() -> None:
    rule218_transport = _rule219_reconstructed_rule218_transport()
    assert (
        len(rule218_transport),
        hashlib.sha256(rule218_transport).hexdigest().upper(),
    ) == RULE218_TRANSPORT_IDENTITY
    reconstructed = _rule218_reconstructed_rule216_transport()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE218_RULE216_TRANSPORT_IDENTITY
    source = rule218_transport.decode("utf-8", "strict")
    assert source.count(RULE218_ENTRY_IDENTITY[1]) == 1
    assert source.count(
        f"const EXPECTED_ENTRYPOINT_BYTES = {RULE218_ENTRY_IDENTITY[0]:_};"
    ) == 1
    assert source.count('Object.freeze(["PATHEXT", ".MRIE_SENTINEL"])') == 1
    assert 'Object.freeze(["PATHEXT", ""])' not in source
    runner = source[
        source.index("export async function runRule99PublicOfficialDocumentTextTransport") :
    ]
    environment_preflight = _unique_span(
        runner,
        'deadline(prespawnDeadline, "CHILD_ENVIRONMENT_PREFLIGHT_BEFORE")',
        'deadline(prespawnDeadline, "CHILD_ENVIRONMENT_PREFLIGHT_AFTER")',
    )
    pair_names = tuple(
        re.findall(
            r'Object\.freeze\(\["([A-Za-z][A-Za-z0-9_]*)",',
            environment_preflight,
        )
    )
    assert len(pair_names) == 17
    assert len(set(name.upper() for name in pair_names)) == 17
    assert tuple(name.upper() for name in pair_names) == (
        EXPECTED_STAGE_A_ENVIRONMENT_NAME_ORDER
    )
    assert environment_preflight.count(
        'Object.freeze(["PATHEXT", ".MRIE_SENTINEL"])'
    ) == 1
    assert "const childEnvironment = Object.create(null)" in environment_preflight
    assert "const environment = Object.freeze(childEnvironment)" in environment_preflight
    assert "Object.getPrototypeOf(environment) !== null" in environment_preflight
    assert "Object.keys(environment).length !== 17" in environment_preflight
    for forbidden in (
        "process.env",
        "Object.assign",
        "Object.fromEntries",
        'Object.freeze(["PATHEXT", ".COM',
        'Object.freeze(["PATHEXT", ".EXE',
        'Object.freeze(["PATHEXT", ".BAT',
        'Object.freeze(["PATHEXT", ".CMD',
    ):
        assert forbidden not in environment_preflight


def test_rule218_focused_test_exact_inverse_and_predecessor_chain() -> None:
    import ast

    reconstructed = _rule218_reconstructed_rule216_focused_test()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE218_RULE216_FOCUSED_TEST_IDENTITY
    rule215_entry = _rule216_reconstructed_rule215_entry()
    assert (
        len(rule215_entry),
        hashlib.sha256(rule215_entry).hexdigest().upper(),
    ) == RULE216_RULE215_ENTRY_IDENTITY
    rule215_transport = _rule216_reconstructed_rule215_transport()
    assert (
        len(rule215_transport),
        hashlib.sha256(rule215_transport).hexdigest().upper(),
    ) == RULE216_RULE215_TRANSPORT_IDENTITY
    rule215_test = _rule216_reconstructed_rule215_focused_test()
    assert (
        len(rule215_test),
        hashlib.sha256(rule215_test).hexdigest().upper(),
    ) == RULE216_RULE215_FOCUSED_TEST_IDENTITY
    raw = _bytes("tests/test_phase3d_rule99_public_official_document_text.py")
    assert raw.count(RULE218_TEST_UPDATE_MARKER) == 1
    ast.parse(raw.decode("utf-8", "strict"))


# RULE219_BOUNDED_SOURCE_LOCAL_CANONICAL_JSON_PARSER_UPDATE_START
RULE219_TEST_UPDATE_MARKER = (
    b"\n# RULE219_BOUNDED_SOURCE_LOCAL_CANONICAL_JSON_PARSER_UPDATE_START\n"
)
RULE219_RULE218_ENTRY_IDENTITY = (
    102_371,
    "EA90E84B1FBF6CBB7F4BD4D553E82DFBE2B2F2686036566CC74EB23AC36B0BF5",
)
RULE219_RULE218_TRANSPORT_IDENTITY = (
    149_958,
    "E24DEF243D4ED3568AD155D46EAC08267051E71212146ED7F225CC5E4AE3219D",
)
RULE219_RULE218_FOCUSED_TEST_IDENTITY = (
    578_551,
    "201B8B0B3C70F04B53D1DAD35220BCF2E4632C7378396DEE42C607D81F1DA0EA",
)
RULE219_ENTRY_IDENTITY = (
    120_630,
    "2E47D86D36D3A86FF6B65F6AFB925BDCA4133ECBB654176E072013EDB8E73C11",
)
RULE219_TRANSPORT_IDENTITY = (
    149_958,
    "D87018ADA85AA424B14543F420F7FD0042F75EE584F86DE97A07E8211275CA9C",
)
RULE219_FIXTURE_IDENTITY = (
    352,
    "D5779BBD8DCF043D05F7B99BAD23503E435FF1738DAB91466AACE8D207DC80D1",
)
RULE219_ACCEPTED_RULE218_PLAN_IDENTITY = (
    8_150,
    "01F61601FACF74560107352929C98CDD1EFDBF7D4A308F9A0988F342911E15A0",
)
RULE220_COLLISION_ASSURANCE = (
    "UNPINNED_CLR_UNICODE_CASE_TABLE",
    "FULL_DOMAIN_INDEPENDENT_ORDINALIGNORECASE_ORACLE_NOT_PROVIDED",
    "PRODUCTION_COMPARER_STATICALLY_BOUND",
    "ASCII_COLLISION_MODEL_AND_FIXED_NONASCII_CORPUS_ONLY",
)
RULE220_ORDINAL_IGNORE_CASE_CANONICAL_CORPUS = (
    (b'{"A":0,"a":1}\n', ("A", "a"), True),
    (br'{"S":0,"\u017f":1}' + b"\n", ("S", "\u017f"), True),
    (br'{"SS":0,"\u00df":1}' + b"\n", ("SS", "\u00df"), False),
)
RULE219_ACCEPTED_RULE218_PLAN = (
    ROOT
    / "reports"
    / "phase3d-rule99-public-official-document-text"
    / "plans"
    / "inert-official-document-text-rehearsal"
    / "a659d97e7dce42c0a806d9fea9882475"
    / "attempt-000001"
    / "action-plan.json"
)
RULE219_ENTRY_CONSTANTS_CURRENT = (
    b"$MaximumPlanBytes = 131072L\n"
    b"$MaximumCanonicalJsonDepth = 32\n"
    b"$MaximumCanonicalJsonNodes = 4096L\n"
    b"$MaximumCanonicalJsonContainerMembers = 1024\n"
    b"$MaximumCanonicalJsonStringCodeUnits = 8192\n"
)
RULE219_ENTRY_CONSTANTS_PREDECESSOR = b"$MaximumPlanBytes = 131072L\n"
RULE219_PARSER_START_MARKER = (
    b"# RULE219_BOUNDED_SOURCE_LOCAL_CANONICAL_JSON_PARSER_START\n"
)
RULE219_PARSER_END_MARKER = (
    b"# RULE219_BOUNDED_SOURCE_LOCAL_CANONICAL_JSON_PARSER_END\n"
)
RULE219_RULE218_PLAIN_VALUE_BLOCK = br"""function ConvertTo-MrieStageAPlainValue {
    param([AllowNull()][object] $Value, [int] $Depth = 0)
    if ($Depth -gt 32) { throw (New-MrieStageARefusal 'JSON_DEPTH_EXCEEDED') }
    if ($null -eq $Value) { return $null }
    if ($Value -is [string] -or $Value -is [bool] -or
        $Value -is [byte] -or $Value -is [int16] -or $Value -is [int32] -or $Value -is [int64]) {
        return $Value
    }
    if ($Value -is [System.Collections.IDictionary]) {
        $Result = [ordered]@{}
        foreach ($Key in $Value.Keys) {
            if ($Key -isnot [string]) { throw (New-MrieStageARefusal 'JSON_NONSTRING_KEY') }
            $Result[[string] $Key] = ConvertTo-MrieStageAPlainValue $Value[$Key] ($Depth + 1)
        }
        return $Result
    }
    if ($Value -is [System.Array] -or $Value -is [System.Collections.IList]) {
        $Items = [System.Collections.Generic.List[object]]::new()
        foreach ($Item in $Value) {
            [void] $Items.Add((ConvertTo-MrieStageAPlainValue $Item ($Depth + 1)))
        }
        return $Items.ToArray()
    }
    if ($Value -is [System.Management.Automation.PSCustomObject]) {
        $Result = [ordered]@{}
        foreach ($Property in $Value.PSObject.Properties) {
            $Result[$Property.Name] = ConvertTo-MrieStageAPlainValue $Property.Value ($Depth + 1)
        }
        return $Result
    }
    throw (New-MrieStageARefusal 'JSON_UNSUPPORTED_VALUE')
}

"""
RULE219_WRITER_ESCAPE_CURRENT = br"""function ConvertTo-MrieStageAJsonStringLiteral {
    param([string] $Value)
    $Builder = [System.Text.StringBuilder]::new()
    [void] $Builder.Append('"')
    foreach ($Character in $Value.ToCharArray()) {
        $Code = [int] $Character
        if ($Code -eq 34) { [void] $Builder.Append('\"'); continue }
        if ($Code -eq 92) { [void] $Builder.Append('\\'); continue }
        if ($Code -eq 8) { [void] $Builder.Append('\b'); continue }
        if ($Code -eq 9) { [void] $Builder.Append('\t'); continue }
        if ($Code -eq 10) { [void] $Builder.Append('\n'); continue }
        if ($Code -eq 12) { [void] $Builder.Append('\f'); continue }
        if ($Code -eq 13) { [void] $Builder.Append('\r'); continue }
        if ($Code -lt 32 -or $Code -gt 126) { [void] $Builder.Append(('\u{0:x4}' -f $Code)); continue }
        [void] $Builder.Append($Character)
    }
    [void] $Builder.Append('"')
    return $Builder.ToString()
}

"""
RULE219_WRITER_ESCAPE_PREDECESSOR = br"""function ConvertTo-MrieStageAJsonStringLiteral {
    param([string] $Value)
    $Builder = [System.Text.StringBuilder]::new()
    [void] $Builder.Append('"')
    foreach ($Character in $Value.ToCharArray()) {
        $Code = [int] $Character
        switch ($Code) {
            34 { [void] $Builder.Append('\"'); continue }
            92 { [void] $Builder.Append('\\'); continue }
            8 { [void] $Builder.Append('\b'); continue }
            9 { [void] $Builder.Append('\t'); continue }
            10 { [void] $Builder.Append('\n'); continue }
            12 { [void] $Builder.Append('\f'); continue }
            13 { [void] $Builder.Append('\r'); continue }
        }
        if ($Code -lt 32 -or $Code -gt 126) { [void] $Builder.Append(('\u{0:x4}' -f $Code)); continue }
        [void] $Builder.Append($Character)
    }
    [void] $Builder.Append('"')
    return $Builder.ToString()
}

"""
RULE219_WRITER_DEPTH_CURRENT = (
    b"    if ($Depth -gt $MaximumCanonicalJsonDepth) "
    b"{ throw (New-MrieStageARefusal 'JSON_DEPTH_EXCEEDED') }\n"
)
RULE219_WRITER_DEPTH_PREDECESSOR = (
    b"    if ($Depth -gt 32) "
    b"{ throw (New-MrieStageARefusal 'JSON_DEPTH_EXCEEDED') }\n"
)
RULE219_WRITER_KEYS_CURRENT = (
    b"        $KeyList = [System.Collections.Generic.List[string]]::new()\n"
    b"        foreach ($KeyObject in $Value.Keys) "
    b"{ [void] $KeyList.Add([string] $KeyObject) }\n"
    b"        $Keys = [string[]] $KeyList.ToArray()\n"
)
RULE219_WRITER_KEYS_PREDECESSOR = (
    b"        $Keys = [string[]] @($Value.Keys | "
    b"ForEach-Object { [string] $_ })\n"
)
RULE219_RULE218_CONVERT_FROM_BLOCK = br"""function ConvertFrom-MrieStageACanonicalJsonBytes {
    param([byte[]] $Bytes, [string] $Label)
    $Primary = $null
    $Plain = $null
    try { Assert-MrieStageADeadline $WorkDeadlineMilliseconds ($Label + '_CANONICAL_PARSE_BEFORE') }
    catch { $Primary = $_ }
    if ($null -eq $Primary) {
        try {
            if ($Bytes.Length -le 0) { throw (New-MrieStageARefusal 'EMPTY_CANONICAL_JSON') }
            if ($Bytes.Length -ge 3 -and $Bytes[0] -eq 239 -and $Bytes[1] -eq 187 -and $Bytes[2] -eq 191) {
                throw (New-MrieStageARefusal 'UTF8_BOM_REFUSED')
            }
            try { $Text = $Utf8NoBomStrict.GetString($Bytes) }
            catch { throw (New-MrieStageARefusal 'MALFORMED_UTF8') }
            try { $Parsed = ConvertFrom-Json -InputObject $Text -ErrorAction Stop }
            catch { throw (New-MrieStageARefusal 'MALFORMED_JSON') }
            $Plain = ConvertTo-MrieStageAPlainValue $Parsed
            $Canonical = ConvertTo-MrieStageACanonicalJsonText $Plain
            $CanonicalBytes = $Utf8NoBomStrict.GetBytes($Canonical + "`n")
            if ($CanonicalBytes.Length -ne $Bytes.Length) { throw (New-MrieStageARefusal 'NONCANONICAL_JSON') }
            for ($Index = 0; $Index -lt $Bytes.Length; $Index++) {
                if ($Bytes[$Index] -ne $CanonicalBytes[$Index]) { throw (New-MrieStageARefusal 'NONCANONICAL_JSON') }
            }
        }
        catch { $Primary = $_ }
    }
    try { Assert-MrieStageADeadline $WorkDeadlineMilliseconds ($Label + '_CANONICAL_PARSE_AFTER') }
    catch { if ($null -eq $Primary) { $Primary = $_ } }
    if ($null -ne $Primary) { throw $Primary }
    return $Plain
}
"""


def _rule219_reconstructed_rule218_entry() -> bytes:
    raw = _rule223_reconstructed_rule219_entry()
    assert (len(raw), hashlib.sha256(raw).hexdigest().upper()) == (
        RULE219_ENTRY_IDENTITY
    )
    assert raw.count(RULE219_ENTRY_CONSTANTS_CURRENT) == 1
    raw = raw.replace(
        RULE219_ENTRY_CONSTANTS_CURRENT,
        RULE219_ENTRY_CONSTANTS_PREDECESSOR,
        1,
    )
    assert raw.count(RULE219_PARSER_START_MARKER) == 1
    parser_start = raw.index(RULE219_PARSER_START_MARKER)
    writer_start = raw.index(b"function ConvertTo-MrieStageAJsonStringLiteral {")
    assert parser_start < writer_start
    raw = (
        raw[:parser_start]
        + RULE219_RULE218_PLAIN_VALUE_BLOCK
        + raw[writer_start:]
    )
    assert raw.count(RULE219_WRITER_ESCAPE_CURRENT) == 1
    raw = raw.replace(
        RULE219_WRITER_ESCAPE_CURRENT,
        RULE219_WRITER_ESCAPE_PREDECESSOR,
        1,
    )
    assert raw.count(RULE219_WRITER_DEPTH_CURRENT) == 1
    raw = raw.replace(
        RULE219_WRITER_DEPTH_CURRENT,
        RULE219_WRITER_DEPTH_PREDECESSOR,
        1,
    )
    assert raw.count(RULE219_WRITER_KEYS_CURRENT) == 1
    raw = raw.replace(
        RULE219_WRITER_KEYS_CURRENT,
        RULE219_WRITER_KEYS_PREDECESSOR,
        1,
    )
    convert_start = raw.index(
        b"function ConvertFrom-MrieStageACanonicalJsonBytes {"
    )
    assert raw.count(RULE219_PARSER_END_MARKER) == 1
    convert_end = raw.index(RULE219_PARSER_END_MARKER) + len(
        RULE219_PARSER_END_MARKER
    )
    raw = (
        raw[:convert_start]
        + RULE219_RULE218_CONVERT_FROM_BLOCK
        + raw[convert_end:]
    )
    callsite_edits = (
        (
            b"    $Fixture = $null\n"
            b"    [void] (ConvertFrom-MrieStageACanonicalJsonBytes "
            b"$FixtureIdentity.bytes 'fixture' ([ref] $Fixture))\n",
            b"    $Fixture = ConvertFrom-MrieStageACanonicalJsonBytes "
            b"$FixtureIdentity.bytes 'fixture'\n",
        ),
        (
            b"    $Plan = $null\n"
            b"    [void] (ConvertFrom-MrieStageACanonicalJsonBytes "
            b"$PlanIdentity.bytes 'plan' ([ref] $Plan))\n",
            b"    $Plan = ConvertFrom-MrieStageACanonicalJsonBytes "
            b"$PlanIdentity.bytes 'plan'\n",
        ),
    )
    for current, predecessor in callsite_edits:
        assert raw.count(current) == 1
        raw = raw.replace(current, predecessor, 1)
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE219_RULE218_ENTRY_IDENTITY
    return raw


def _rule219_reconstructed_rule218_transport() -> bytes:
    raw = _rule223_reconstructed_rule219_transport()
    assert (len(raw), hashlib.sha256(raw).hexdigest().upper()) == (
        RULE219_TRANSPORT_IDENTITY
    )
    edits = (
        (
            b"2E47D86D36D3A86FF6B65F6AFB925BDCA4133ECBB654176E072013EDB8E73C11",
            b"EA90E84B1FBF6CBB7F4BD4D553E82DFBE2B2F2686036566CC74EB23AC36B0BF5",
        ),
        (
            b"const EXPECTED_ENTRYPOINT_BYTES = 120_630;",
            b"const EXPECTED_ENTRYPOINT_BYTES = 102_371;",
        ),
    )
    for current, predecessor in edits:
        assert raw.count(current) == 1
        raw = raw.replace(current, predecessor, 1)
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE219_RULE218_TRANSPORT_IDENTITY
    return raw


def _rule219_reconstructed_rule218_focused_test() -> bytes:
    raw = _rule223_reconstructed_rule219_focused_test()
    assert raw.count(RULE219_TEST_UPDATE_MARKER) == 1
    marker_index = raw.index(RULE219_TEST_UPDATE_MARKER)
    assert raw[marker_index - 2 : marker_index] == b"\n\n"
    raw = raw[: marker_index - 1]

    def replace_exact(current: bytes, predecessor: bytes, count: int = 1) -> None:
        nonlocal raw
        assert raw.count(current) == count, current
        raw = raw.replace(current, predecessor, count)

    replace_exact(
        b'    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (\n'
        b"        120_630,\n"
        b'        "2E47D86D36D3A86FF6B65F6AFB925BDCA4133ECBB654176E072013EDB8E73C11",\n'
        b"    ),\n",
        b'    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (\n'
        b"        102_371,\n"
        b'        "EA90E84B1FBF6CBB7F4BD4D553E82DFBE2B2F2686036566CC74EB23AC36B0BF5",\n'
        b"    ),\n",
    )
    replace_exact(
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        149_958,\n"
        b'        "D87018ADA85AA424B14543F420F7FD0042F75EE584F86DE97A07E8211275CA9C",\n'
        b"    ),\n",
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        149_958,\n"
        b'        "E24DEF243D4ED3568AD155D46EAC08267051E71212146ED7F225CC5E4AE3219D",\n'
        b"    ),\n",
    )
    replace_exact(
        b"def _rule218_reconstructed_rule216_entry() -> bytes:\n"
        b"    raw = _rule219_reconstructed_rule218_entry()\n"
        b"    assert (len(raw), hashlib.sha256(raw).hexdigest().upper()) == (\n"
        b"        RULE218_ENTRY_IDENTITY\n"
        b"    )\n",
        b"def _rule218_reconstructed_rule216_entry() -> bytes:\n"
        b'    raw = _bytes("scripts/phase3d_rule99_public_official_document_text_entry.ps1")\n'
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"\n'
        b"    ) == RULE218_ENTRY_IDENTITY\n",
    )
    replace_exact(
        b"def _rule218_reconstructed_rule216_transport() -> bytes:\n"
        b"    raw = _rule219_reconstructed_rule218_transport()\n"
        b"    assert (len(raw), hashlib.sha256(raw).hexdigest().upper()) == (\n"
        b"        RULE218_TRANSPORT_IDENTITY\n"
        b"    )\n",
        b"def _rule218_reconstructed_rule216_transport() -> bytes:\n"
        b'    raw = _bytes("scripts/phase3d_rule99_public_official_document_text_transport.mjs")\n'
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"\n'
        b"    ) == RULE218_TRANSPORT_IDENTITY\n",
    )
    replace_exact(
        b"def _rule218_reconstructed_rule216_focused_test() -> bytes:\n"
        b"    raw = _rule219_reconstructed_rule218_focused_test()\n",
        b"def _rule218_reconstructed_rule216_focused_test() -> bytes:\n"
        b'    raw = _bytes("tests/test_phase3d_rule99_public_official_document_text.py")\n',
    )
    replace_exact(
        b"def test_rule218_entry_exact_inverse_and_sentinel_normalization() -> None:\n"
        b"    rule218_entry = _rule219_reconstructed_rule218_entry()\n"
        b"    assert (len(rule218_entry), hashlib.sha256(rule218_entry).hexdigest().upper()) == (\n"
        b"        RULE218_ENTRY_IDENTITY\n"
        b"    )\n",
        b"def test_rule218_entry_exact_inverse_and_sentinel_normalization() -> None:\n"
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"\n'
        b"    ) == RULE218_ENTRY_IDENTITY\n",
    )
    replace_exact(
        b'    source = rule218_entry.decode("utf-8", "strict")\n',
        b"    source = _text(ENTRY)\n",
    )
    replace_exact(
        b"def test_rule218_transport_exact_inverse_and_sentinel_launch_binding() -> None:\n"
        b"    rule218_transport = _rule219_reconstructed_rule218_transport()\n"
        b"    assert (\n"
        b"        len(rule218_transport),\n"
        b"        hashlib.sha256(rule218_transport).hexdigest().upper(),\n"
        b"    ) == RULE218_TRANSPORT_IDENTITY\n",
        b"def test_rule218_transport_exact_inverse_and_sentinel_launch_binding() -> None:\n"
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"\n'
        b"    ) == RULE218_TRANSPORT_IDENTITY\n",
    )
    replace_exact(
        b'    source = rule218_transport.decode("utf-8", "strict")\n',
        b"    source = _text(TRANSPORT)\n",
    )
    assert b"rule219" not in raw.lower()
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE219_RULE218_FOCUSED_TEST_IDENTITY
    return raw


class _Rule219JsonFault(ValueError):
    pass


class _Rule219ModelParser:
    def __init__(self, raw: bytes):
        if not 2 <= len(raw) <= 131_072:
            raise _Rule219JsonFault("SIZE")
        if raw[-1:] != b"\n":
            raise _Rule219JsonFault("FINAL_LF")
        if any(byte < 0x20 or byte > 0x7E for byte in raw[:-1]):
            raise _Rule219JsonFault("ASCII")
        self.raw = raw
        self.text = raw[:-1].decode("ascii")
        self.offset = 0
        self.nodes = 0

    def parse(self) -> object:
        value = self.value(0)
        if self.offset != len(self.text):
            raise _Rule219JsonFault("TRAILING")
        if _rule219_model_canonical(value) != self.raw:
            raise _Rule219JsonFault("NONCANONICAL")
        return value

    def add_node(self) -> None:
        self.nodes += 1
        if self.nodes > 4_096:
            raise _Rule219JsonFault("NODES")

    def value(self, depth: int) -> object:
        if depth > 32 or self.offset >= len(self.text):
            raise _Rule219JsonFault("DEPTH_OR_TRUNCATION")
        self.add_node()
        character = self.text[self.offset]
        if character == "{":
            return self.object(depth)
        if character == "[":
            return self.array(depth)
        if character == '"':
            return self.string()
        if character in "+-" or "0" <= character <= "9":
            return self.integer()
        for literal, value in (("false", False), ("null", None), ("true", True)):
            if self.text.startswith(literal, self.offset):
                self.offset += len(literal)
                if self.offset < len(self.text) and self.text[self.offset] not in ",]}":
                    raise _Rule219JsonFault("LITERAL")
                return value
        raise _Rule219JsonFault("STRUCTURE")

    def string(self) -> str:
        if self.text[self.offset] != '"':
            raise _Rule219JsonFault("STRING")
        self.offset += 1
        result: list[str] = []
        while self.offset < len(self.text):
            character = self.text[self.offset]
            self.offset += 1
            if character == '"':
                return "".join(result)
            code = ord(character)
            if code < 0x20 or code > 0x7E:
                raise _Rule219JsonFault("STRING")
            if character != "\\":
                result.append(character)
            else:
                if self.offset >= len(self.text):
                    raise _Rule219JsonFault("ESCAPE")
                escape = self.text[self.offset]
                self.offset += 1
                short = {
                    '"': '"',
                    "\\": "\\",
                    "b": "\b",
                    "f": "\f",
                    "n": "\n",
                    "r": "\r",
                    "t": "\t",
                }
                if escape in short:
                    result.append(short[escape])
                elif escape == "u":
                    code_unit = self.hex_unit()
                    if 0xD800 <= code_unit <= 0xDBFF:
                        if not self.text.startswith("\\u", self.offset):
                            raise _Rule219JsonFault("SURROGATE")
                        self.offset += 2
                        low = self.hex_unit()
                        if not 0xDC00 <= low <= 0xDFFF:
                            raise _Rule219JsonFault("SURROGATE")
                        result.extend((chr(code_unit), chr(low)))
                    elif 0xDC00 <= code_unit <= 0xDFFF:
                        raise _Rule219JsonFault("SURROGATE")
                    else:
                        result.append(chr(code_unit))
                else:
                    raise _Rule219JsonFault("ESCAPE")
            if len(result) > 8_192:
                raise _Rule219JsonFault("STRING_BOUND")
        raise _Rule219JsonFault("STRING")

    def hex_unit(self) -> int:
        if self.offset + 4 > len(self.text):
            raise _Rule219JsonFault("HEX")
        digits = self.text[self.offset : self.offset + 4]
        if any(character not in "0123456789abcdef" for character in digits):
            raise _Rule219JsonFault("HEX")
        self.offset += 4
        return int(digits, 16)

    def integer(self) -> int:
        start = self.offset
        if self.text[self.offset] in "+-":
            raise _Rule219JsonFault("INTEGER")
        if self.text[self.offset] == "0":
            self.offset += 1
            if self.offset < len(self.text) and self.text[self.offset].isdigit():
                raise _Rule219JsonFault("INTEGER")
        elif "1" <= self.text[self.offset] <= "9":
            while self.offset < len(self.text) and self.text[self.offset].isdigit():
                self.offset += 1
        else:
            raise _Rule219JsonFault("INTEGER")
        token = self.text[start : self.offset]
        if len(token) > 19:
            raise _Rule219JsonFault("INTEGER_RANGE")
        if self.offset < len(self.text) and self.text[self.offset] not in ",]}":
            raise _Rule219JsonFault("INTEGER")
        value = int(token)
        if value > 9_223_372_036_854_775_807:
            raise _Rule219JsonFault("INTEGER_RANGE")
        return value

    def object(self, depth: int) -> dict[str, object]:
        self.offset += 1
        result: dict[str, object] = {}
        insensitive: set[tuple[str, str]] = set()
        if self.offset < len(self.text) and self.text[self.offset] == "}":
            self.offset += 1
            return result
        members = 0
        while True:
            members += 1
            if members > 1_024 or self.offset >= len(self.text):
                raise _Rule219JsonFault("MEMBERS")
            self.add_node()
            key = self.string()
            if key in result:
                raise _Rule219JsonFault("DUPLICATE")
            # The independent grammar model covers every version-stable ASCII collision
            # and only the fixed S/s/long-s non-ASCII corpus. Production semantics remain
            # bound to StringComparer.OrdinalIgnoreCase; no full Python/.NET equivalence
            # or unfrozen Unicode-table authority is claimed.
            if key in ("S", "s", "\u017f"):
                folded = ("FIXED_S_LONG_S", "S")
            elif key.isascii():
                folded = ("ASCII", key.upper())
            else:
                folded = ("NONASCII", key)
            if folded in insensitive:
                raise _Rule219JsonFault("CASE_COLLISION")
            insensitive.add(folded)
            if self.offset >= len(self.text) or self.text[self.offset] != ":":
                raise _Rule219JsonFault("COLON")
            self.offset += 1
            result[key] = self.value(depth + 1)
            if self.offset >= len(self.text):
                raise _Rule219JsonFault("OBJECT")
            if self.text[self.offset] == "}":
                self.offset += 1
                return result
            if self.text[self.offset] != ",":
                raise _Rule219JsonFault("OBJECT")
            self.offset += 1
            if self.offset >= len(self.text) or self.text[self.offset] != '"':
                raise _Rule219JsonFault("OBJECT")

    def array(self, depth: int) -> list[object]:
        self.offset += 1
        result: list[object] = []
        if self.offset < len(self.text) and self.text[self.offset] == "]":
            self.offset += 1
            return result
        while True:
            if len(result) >= 1_024:
                raise _Rule219JsonFault("MEMBERS")
            result.append(self.value(depth + 1))
            if self.offset >= len(self.text):
                raise _Rule219JsonFault("ARRAY")
            if self.text[self.offset] == "]":
                self.offset += 1
                return result
            if self.text[self.offset] != ",":
                raise _Rule219JsonFault("ARRAY")
            self.offset += 1
            if self.offset >= len(self.text) or self.text[self.offset] == "]":
                raise _Rule219JsonFault("ARRAY")


def _rule219_model_string(value: str) -> str:
    result = ['"']
    short = {
        8: "\\b",
        9: "\\t",
        10: "\\n",
        12: "\\f",
        13: "\\r",
        34: '\\"',
        92: "\\\\",
    }
    for character in value:
        code = ord(character)
        if code in short:
            result.append(short[code])
        elif code < 0x20 or code > 0x7E:
            result.append(f"\\u{code:04x}")
        else:
            result.append(character)
    result.append('"')
    return "".join(result)


def _rule219_model_text(value: object) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, str):
        return _rule219_model_string(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, dict):
        return "{" + ",".join(
            _rule219_model_string(key) + ":" + _rule219_model_text(value[key])
            for key in sorted(value)
        ) + "}"
    if isinstance(value, list):
        return "[" + ",".join(_rule219_model_text(item) for item in value) + "]"
    raise _Rule219JsonFault("TYPE")


def _rule219_model_canonical(value: object) -> bytes:
    return (_rule219_model_text(value) + "\n").encode("ascii", "surrogatepass")


def _rule219_model_parse(raw: bytes) -> object:
    return _Rule219ModelParser(raw).parse()


def test_rule219_entry_exact_inverse_and_source_local_parser_contract() -> None:
    rule219_entry = _rule223_reconstructed_rule219_entry()
    assert (len(rule219_entry), hashlib.sha256(rule219_entry).hexdigest().upper()) == (
        RULE219_ENTRY_IDENTITY
    )
    reconstructed = _rule219_reconstructed_rule218_entry()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE219_RULE218_ENTRY_IDENTITY
    source = rule219_entry.decode("utf-8", "strict")
    assert source.count("ConvertFrom-Json") == 0
    assert source.count("ConvertTo-Json") == 0
    assert source.count("ConvertTo-MrieStageAPlainValue") == 0
    for forbidden in (
        "Import-Module",
        "Get-Command",
        "Add-Type",
        "Invoke-Expression",
        "Reflection.Emit",
        "System.Text.Json",
        "JavaScriptSerializer",
        "DataContractJsonSerializer",
    ):
        assert forbidden not in source
    assert source.count(
        "# RULE219_BOUNDED_SOURCE_LOCAL_CANONICAL_JSON_PARSER_START"
    ) == 1
    assert source.count(
        "# RULE219_BOUNDED_SOURCE_LOCAL_CANONICAL_JSON_PARSER_END"
    ) == 1
    parser = source[
        source.index("# RULE219_BOUNDED_SOURCE_LOCAL_CANONICAL_JSON_PARSER_START") :
        source.index("# RULE219_BOUNDED_SOURCE_LOCAL_CANONICAL_JSON_PARSER_END")
    ]
    for function_name in (
        "New-MrieStageAJsonSiteRefusal",
        "Assert-MrieStageAJsonProgress",
        "Read-MrieStageAJsonString",
        "Read-MrieStageAJsonInteger",
        "Read-MrieStageAJsonLiteral",
        "Read-MrieStageAJsonObject",
        "Read-MrieStageAJsonArray",
        "Read-MrieStageAJsonValue",
        "ConvertTo-MrieStageAJsonStringLiteral",
        "ConvertTo-MrieStageACanonicalJsonText",
        "ConvertFrom-MrieStageACanonicalJsonBytes",
    ):
        assert parser.count(f"function {function_name} {{") == 1
    assert "$MaximumCanonicalJsonDepth = 32" in source
    assert "$MaximumCanonicalJsonNodes = 4096L" in source
    assert "$MaximumCanonicalJsonContainerMembers = 1024" in source
    assert "$MaximumCanonicalJsonStringCodeUnits = 8192" in source
    assert "[System.StringComparer]::Ordinal" in parser
    assert "[System.StringComparer]::OrdinalIgnoreCase" in parser
    assert "$Result.Value = [object[]] $Items.ToArray()" in parser
    assert parser.count("[ref] $Result") >= 7
    assert "$NextProgressOffset.Value = [int] $NextProgressOffset.Value + 256" in parser
    assert parser.count("($Index -band 255)") == 2
    assert "$Canonical + [char] 10" in parser
    assert "$Plain = $Candidate" in parser
    assert "$Candidate = $null" in parser
    convert = _function_block(source, "ConvertFrom-MrieStageACanonicalJsonBytes")
    assert "param([byte[]] $Bytes, [string] $Label, [ref] $Result)" in convert
    assert "$Result.Value = $null" in convert
    assert "$Result.Value = $Plain" in convert
    assert "return $Plain" not in convert
    string_reader = _function_block(source, "Read-MrieStageAJsonString")
    assert "switch -CaseSensitive ($Escape)" not in string_reader
    _ordered(
        string_reader,
        "$SurrogatePairAppended = $false",
        "elseif ($Escape -ceq 'u')",
        "$SurrogatePairAppended = $true",
        "if ($SurrogatePairAppended) { continue }",
        "if ($Builder.Length -ge $MaximumCanonicalJsonStringCodeUnits)",
    )
    writer = _function_block(source, "ConvertTo-MrieStageAJsonStringLiteral")
    assert "switch ($Code)" not in writer
    for code in (34, 92, 8, 9, 10, 12, 13):
        assert writer.count(f"if ($Code -eq {code})") == 1
    assert writer.count("continue") == 8
    object_parser = _function_block(source, "Read-MrieStageAJsonObject")
    assert object_parser.count(
        "$Record = [System.Collections.Specialized.OrderedDictionary]::new(\n"
        "        [System.StringComparer]::Ordinal\n"
        "    )"
    ) == 1
    assert object_parser.count(
        "[System.Collections.Specialized.OrderedDictionary]::new("
    ) == 1
    assert object_parser.count(
        "$OrdinalKeys = [System.Collections.Generic.HashSet[string]]::new(\n"
        "        [System.StringComparer]::Ordinal\n"
        "    )"
    ) == 1
    assert object_parser.count(
        "$IgnoreCaseKeys = [System.Collections.Generic.HashSet[string]]::new(\n"
        "        [System.StringComparer]::OrdinalIgnoreCase\n"
        "    )"
    ) == 1
    assert object_parser.count(
        "[System.Collections.Generic.HashSet[string]]::new("
    ) == 2
    assert object_parser.count("$OrdinalKeys.Add($Key)") == 1
    assert object_parser.count("$IgnoreCaseKeys.Add($Key)") == 1
    assert object_parser.count("$Record.Add($Key, $MemberValue)") == 1
    _ordered(
        object_parser,
        "$NodeCount.Value = [int64] $NodeCount.Value + 1L",
        "if ($NodeCount.Value -gt $MaximumCanonicalJsonNodes)",
        "$Key = $null",
        "Read-MrieStageAJsonString",
        "if (-not $OrdinalKeys.Add($Key))",
        "'DUPLICATE_KEY_REFUSED'",
        "if (-not $IgnoreCaseKeys.Add($Key))",
        "'CASE_COLLISION_REFUSED'",
        "$Text[$Offset.Value] -cne ':'",
        "$MemberValue = $null",
        "Read-MrieStageAJsonValue",
        "$Record.Add($Key, $MemberValue)",
    )
    allowed = tuple(
        re.findall(
            r"        '([A-Z_]+)' \{ \$Allowed = \$true; break \}",
            _function_block(source, "New-MrieStageAJsonSiteRefusal"),
        )
    )
    assert allowed == (
        "ENVELOPE_REFUSED",
        "SIZE_BOUND_REFUSED",
        "ASCII_REFUSED",
        "DEPTH_BOUND_REFUSED",
        "NODE_BOUND_REFUSED",
        "MEMBER_BOUND_REFUSED",
        "STRING_BOUND_REFUSED",
        "STRING_SYNTAX_REFUSED",
        "ESCAPE_SYNTAX_REFUSED",
        "SURROGATE_SYNTAX_REFUSED",
        "INTEGER_SYNTAX_REFUSED",
        "INTEGER_RANGE_REFUSED",
        "DUPLICATE_KEY_REFUSED",
        "CASE_COLLISION_REFUSED",
        "STRUCTURE_SYNTAX_REFUSED",
        "LITERAL_SYNTAX_REFUSED",
        "TRAILING_DATA_REFUSED",
        "NONCANONICAL_REFUSED",
    )
    assert "PLAN_JSON_" in parser
    assert "FIXTURE_JSON_" in parser
    assert "STAGE_A_UNCLASSIFIED_REFUSAL" in parser
    assert source.count(
        "[void] (ConvertFrom-MrieStageACanonicalJsonBytes "
        "$PlanIdentity.bytes 'plan' ([ref] $Plan))"
    ) == 1
    assert source.count(
        "[void] (ConvertFrom-MrieStageACanonicalJsonBytes "
        "$FixtureIdentity.bytes 'fixture' ([ref] $Fixture))"
    ) == 1
    assert source.count("ConvertFrom-MrieStageACanonicalJsonBytes") == 3
    main_plan = source.index(
        "[void] (ConvertFrom-MrieStageACanonicalJsonBytes "
        "$PlanIdentity.bytes 'plan' ([ref] $Plan))"
    )
    main_validate = source.index("$Validated = Assert-MriePlan $Plan $Environment")
    intent = source.index(
        "$IntentIdentity = Write-MrieCreateOnceRecord "
        "$Plan.intent_pending_path $Plan.intent_path"
    )
    inert_call = source.index("$Source = Get-MrieInertSource $Plan $Validated.uri")
    assert main_plan < main_validate < intent < inert_call
    inert = _function_block(source, "Get-MrieInertSource")
    _ordered(
        inert,
        "$FixtureIdentity = Read-MrieBoundedDirectFile",
        "$Fixture = $null",
        "[void] (ConvertFrom-MrieStageACanonicalJsonBytes",
        "Assert-MrieExactKeys $Fixture",
        "if ($Fixture.schema -cne",
    )


def test_rule219_transport_pin_only_inverse_and_fixture_identity() -> None:
    rule219_transport = _rule223_reconstructed_rule219_transport()
    assert (
        len(rule219_transport),
        hashlib.sha256(rule219_transport).hexdigest().upper(),
    ) == RULE219_TRANSPORT_IDENTITY
    reconstructed = _rule219_reconstructed_rule218_transport()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE219_RULE218_TRANSPORT_IDENTITY
    source = rule219_transport.decode("utf-8", "strict")
    assert source.count(RULE219_ENTRY_IDENTITY[1]) == 1
    assert source.count(
        f"const EXPECTED_ENTRYPOINT_BYTES = {RULE219_ENTRY_IDENTITY[0]:_};"
    ) == 1
    assert _identity(
        "tests/fixtures/phase3d_rule99_public_official_document_text_inert_response.v1.json"
    ) == RULE219_FIXTURE_IDENTITY


def test_rule219_model_admits_exact_plan_fixture_and_required_shapes() -> None:
    plan_raw = RULE219_ACCEPTED_RULE218_PLAN.read_bytes()
    assert (
        len(plan_raw),
        hashlib.sha256(plan_raw).hexdigest().upper(),
    ) == RULE219_ACCEPTED_RULE218_PLAN_IDENTITY
    plan = _rule219_model_parse(plan_raw)
    assert isinstance(plan, dict)
    assert len(plan) == 69
    assert list(plan) == sorted(plan)
    fixture_raw = _bytes(
        "tests/fixtures/phase3d_rule99_public_official_document_text_inert_response.v1.json"
    )
    fixture = _rule219_model_parse(fixture_raw)
    assert fixture["body_chunks"] == [
        [77, 82, 73, 69, 32, 73, 78, 69, 82, 84, 10],
        [78, 79, 32, 67, 79, 78, 84, 65, 67, 84, 10],
    ]
    positive = (
        br'{"a":[],"b":[null],"c":{"d":[0,9223372036854775807]},"e":"\b\f\n\r\t\"\\\u0000\ud83d\ude00"}'
        + b"\n"
    )
    parsed = _rule219_model_parse(positive)
    assert parsed["a"] == []
    assert parsed["b"] == [None]
    assert parsed["c"]["d"] == [0, 9_223_372_036_854_775_807]
    empty_root = _rule219_model_parse(b"[]\n")
    singleton_root = _rule219_model_parse(b'[{"a":0}]\n')
    multi_root = _rule219_model_parse(b"[0,1]\n")
    assert isinstance(empty_root, list) and len(empty_root) == 0
    assert isinstance(singleton_root, list) and singleton_root == [{"a": 0}]
    assert isinstance(multi_root, list) and multi_root == [0, 1]


def test_rule220_collision_assurance_and_canonical_corpus() -> None:
    assert len(RULE220_COLLISION_ASSURANCE) == 4
    assert " / ".join(RULE220_COLLISION_ASSURANCE) == (
        "UNPINNED_CLR_UNICODE_CASE_TABLE / "
        "FULL_DOMAIN_INDEPENDENT_ORDINALIGNORECASE_ORACLE_NOT_PROVIDED / "
        "PRODUCTION_COMPARER_STATICALLY_BOUND / "
        "ASCII_COLLISION_MODEL_AND_FIXED_NONASCII_CORPUS_ONLY"
    )
    for raw, expected_keys, expected_collision in (
        RULE220_ORDINAL_IGNORE_CASE_CANONICAL_CORPUS
    ):
        parsed = None
        observed_collision = False
        try:
            parsed = _rule219_model_parse(raw)
        except _Rule219JsonFault as exc:
            assert exc.args == ("CASE_COLLISION",)
            observed_collision = True
        assert observed_collision is expected_collision
        if not observed_collision:
            assert isinstance(parsed, dict)
            assert tuple(parsed) == expected_keys


def test_rule220_model_rejects_complete_ascii_case_collision_domain() -> None:
    for code in range(ord("A"), ord("Z") + 1):
        upper = chr(code)
        lower = chr(code + 32)
        for left, right in ((upper, lower), (lower, upper)):
            raw = f'{{"{left}":0,"{right}":1}}\n'.encode("ascii")
            try:
                _rule219_model_parse(raw)
            except _Rule219JsonFault as exc:
                assert exc.args == ("CASE_COLLISION",)
            else:
                raise AssertionError(
                    f"Rule 220 model admitted ASCII collision {left!r}/{right!r}"
                )


def test_rule219_model_rejects_every_frozen_boundary() -> None:
    depth_excess = b"[" * 33 + b"0" + b"]" * 33 + b"\n"
    member_excess = b"[" + b",".join([b"0"] * 1_025) + b"]\n"
    node_excess = b"[" + b",".join([b"[0,0,0]"] * 1_024) + b"]\n"
    string_excess = b'{"a":"' + (b"x" * 8_193) + b'"}\n'
    rejected = (
        b"{}",
        b"{}\n\n",
        b"\xef\xbb\xbf{}\n",
        b'{"a":"\x80"}\n',
        b"{ }\n",
        b"{}\r\n",
        b"{}x\n",
        b'{"a":0,}\n',
        b"[0,]\n",
        b'{"a":0,"a":1}\n',
        b'{"A":0,"a":1}\n',
        depth_excess,
        member_excess,
        node_excess,
        string_excess,
        br'"\q"' + b"\n",
        br'"\/"' + b"\n",
        br'"\u00AF"' + b"\n",
        br'"\u0061"' + b"\n",
        br'"\ud83d"' + b"\n",
        br'"\ude00"' + b"\n",
        br'"\ud83d\u0041"' + b"\n",
        b"01\n",
        b"-1\n",
        b"+1\n",
        b"1.0\n",
        b"1e1\n",
        b"9223372036854775808\n",
        b"True\n",
        b"NaN\n",
        b"Infinity\n",
    )
    for raw in rejected:
        try:
            _rule219_model_parse(raw)
        except _Rule219JsonFault:
            pass
        else:
            raise AssertionError(f"Rule 219 model unexpectedly admitted {raw[:80]!r}")


def test_rule219_focused_test_exact_inverse_and_predecessor_chain() -> None:
    import ast

    reconstructed = _rule219_reconstructed_rule218_focused_test()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE219_RULE218_FOCUSED_TEST_IDENTITY
    rule218_entry = _rule219_reconstructed_rule218_entry()
    assert (
        len(rule218_entry),
        hashlib.sha256(rule218_entry).hexdigest().upper(),
    ) == RULE219_RULE218_ENTRY_IDENTITY
    rule218_transport = _rule219_reconstructed_rule218_transport()
    assert (
        len(rule218_transport),
        hashlib.sha256(rule218_transport).hexdigest().upper(),
    ) == RULE219_RULE218_TRANSPORT_IDENTITY
    rule216_test = _rule218_reconstructed_rule216_focused_test()
    assert (
        len(rule216_test),
        hashlib.sha256(rule216_test).hexdigest().upper(),
    ) == RULE218_RULE216_FOCUSED_TEST_IDENTITY
    raw = _bytes("tests/test_phase3d_rule99_public_official_document_text.py")
    assert raw.count(RULE219_TEST_UPDATE_MARKER) == 1
    ast.parse(raw.decode("utf-8", "strict"))


# RULE223_ASYNC_BOUNDARY_CLASSIFIER_CORRECTION_START
RULE223_TEST_UPDATE_MARKER = (
    b"\n# RULE223_ASYNC_BOUNDARY_CLASSIFIER_CORRECTION_START\n"
)
RULE223_RULE219_ENTRY_IDENTITY = (
    120_630,
    "2E47D86D36D3A86FF6B65F6AFB925BDCA4133ECBB654176E072013EDB8E73C11",
)
RULE223_RULE219_TRANSPORT_IDENTITY = (
    149_958,
    "D87018ADA85AA424B14543F420F7FD0042F75EE584F86DE97A07E8211275CA9C",
)
RULE223_RULE219_FOCUSED_TEST_IDENTITY = (
    618_055,
    "84032F8C10BD08E0FE3ED337F28A73689BE0E1EF4F285D43BF432184C797F841",
)
RULE223_ENTRY_IDENTITY = (
    121_271,
    "4E8DA3F0DEEF7D86096D1AF63A6AAF6FDEDEC837F79B9B136EBE1891BB03670D",
)
RULE223_TRANSPORT_IDENTITY = (
    149_958,
    "FABF63A459CB7069A6E6175041A604BEBE2B3BF292AD4EAD503613321491F79A",
)


def _rule223_reconstructed_rule219_entry() -> bytes:
    raw = _bytes("scripts/phase3d_rule99_public_official_document_text_entry.ps1")
    assert _identity(
        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"
    ) == RULE223_ENTRY_IDENTITY
    edits = (
        (
            b"    $StagePrefix = $null\n"
            b"    switch -CaseSensitive ($Stage) {\n"
            b"        'SEND' { $StagePrefix = 'HTTP_SEND'; break }\n"
            b"        'RESPONSE_STREAM_ACQUIRE' { $StagePrefix = 'HTTP_RESPONSE_STREAM_ACQUIRE'; break }\n"
            b"        'ENTITY_READ' { $StagePrefix = 'HTTP_ENTITY_READ'; break }\n"
            b"        'ENTITY_EOF_READ' { $StagePrefix = 'HTTP_ENTITY_EOF_READ'; break }\n"
            b"        default { throw (New-MrieStageARefusal 'HTTP_TASK_STAGE_REFUSED') }\n"
            b"    }\n",
            b"",
        ),
        (b"            $WaitFailed = $false\n", b"            $WaitFailure = $null\n"),
        (
            b"            catch { $WaitFailed = $true; $Completed = $true }\n",
            b"            catch { $WaitFailure = $_; $Completed = $true }\n",
        ),
        (
            b"            catch { throw (New-MrieStageARefusal ($StagePrefix + '_TASK_RESULT_REFUSED')) }\n"
            b"            if ($WaitFailed) { throw (New-MrieStageARefusal ($StagePrefix + '_TASK_WAIT_REFUSED')) }\n",
            b"            if ($null -ne $WaitFailure) { throw $WaitFailure }\n",
        ),
        (
            b"    try { $SendTask = $SendAsyncMethod.Invoke($Client, $SendArguments) }\n"
            b"    catch { throw (New-MrieStageARefusal 'HTTP_SEND_INVOKE_REFUSED') }\n",
            b"    $SendTask = $SendAsyncMethod.Invoke($Client, $SendArguments)\n",
        ),
    )
    for current, predecessor in edits:
        assert raw.count(current) == 1, current
        raw = raw.replace(current, predecessor, 1)
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE223_RULE219_ENTRY_IDENTITY
    return raw


def _rule223_reconstructed_rule219_transport() -> bytes:
    raw = _bytes("scripts/phase3d_rule99_public_official_document_text_transport.mjs")
    assert _identity(
        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"
    ) == RULE223_TRANSPORT_IDENTITY
    edits = (
        (
            b"4E8DA3F0DEEF7D86096D1AF63A6AAF6FDEDEC837F79B9B136EBE1891BB03670D",
            b"2E47D86D36D3A86FF6B65F6AFB925BDCA4133ECBB654176E072013EDB8E73C11",
        ),
        (
            b"const EXPECTED_ENTRYPOINT_BYTES = 121_271;",
            b"const EXPECTED_ENTRYPOINT_BYTES = 120_630;",
        ),
    )
    for current, predecessor in edits:
        assert raw.count(current) == 1, current
        raw = raw.replace(current, predecessor, 1)
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE223_RULE219_TRANSPORT_IDENTITY
    return raw


def _rule223_reconstructed_rule219_focused_test() -> bytes:
    raw = _bytes("tests/test_phase3d_rule99_public_official_document_text.py")
    assert raw.count(RULE223_TEST_UPDATE_MARKER) == 1
    marker_index = raw.index(RULE223_TEST_UPDATE_MARKER)
    assert raw[marker_index - 2 : marker_index] == b"\n\n"
    raw = raw[: marker_index - 1]

    def replace_exact(current: bytes, predecessor: bytes, count: int = 1) -> None:
        nonlocal raw
        assert raw.count(current) == count, current
        raw = raw.replace(current, predecessor, count)

    replace_exact(
        b'    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (\n'
        b"        121_271,\n"
        b'        "4E8DA3F0DEEF7D86096D1AF63A6AAF6FDEDEC837F79B9B136EBE1891BB03670D",\n'
        b"    ),\n",
        b'    "scripts/phase3d_rule99_public_official_document_text_entry.ps1": (\n'
        b"        120_630,\n"
        b'        "2E47D86D36D3A86FF6B65F6AFB925BDCA4133ECBB654176E072013EDB8E73C11",\n'
        b"    ),\n",
    )
    replace_exact(
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        149_958,\n"
        b'        "FABF63A459CB7069A6E6175041A604BEBE2B3BF292AD4EAD503613321491F79A",\n'
        b"    ),\n",
        b'    "scripts/phase3d_rule99_public_official_document_text_transport.mjs": (\n'
        b"        149_958,\n"
        b'        "D87018ADA85AA424B14543F420F7FD0042F75EE584F86DE97A07E8211275CA9C",\n'
        b"    ),\n",
    )
    replace_exact(
        b'        "$StagePrefix = $null",\n'
        b'        "switch -CaseSensitive ($Stage)",\n'
        b'        "\'SEND\' { $StagePrefix = \'HTTP_SEND\'; break }",\n'
        b'        "\'RESPONSE_STREAM_ACQUIRE\' { $StagePrefix = \'HTTP_RESPONSE_STREAM_ACQUIRE\'; break }",\n'
        b'        "\'ENTITY_READ\' { $StagePrefix = \'HTTP_ENTITY_READ\'; break }",\n'
        b'        "\'ENTITY_EOF_READ\' { $StagePrefix = \'HTTP_ENTITY_EOF_READ\'; break }",\n'
        b'        "default { throw (New-MrieStageARefusal \'HTTP_TASK_STAGE_REFUSED\') }",\n',
        b"",
    )
    replace_exact(b'        "$WaitFailed = $false",\n', b'        "$WaitFailure = $null",\n')
    replace_exact(
        b'        "catch { $WaitFailed = $true; $Completed = $true }",\n',
        b'        "catch { $WaitFailure = $_; $Completed = $true }",\n',
    )
    replace_exact(
        b'        "catch { throw (New-MrieStageARefusal ($StagePrefix + \'_TASK_RESULT_REFUSED\')) }",\n'
        b'        "if ($WaitFailed) { throw (New-MrieStageARefusal ($StagePrefix + \'_TASK_WAIT_REFUSED\')) }",\n',
        b'        "if ($null -ne $WaitFailure) { throw $WaitFailure }",\n',
    )
    replace_exact(
        b'    assert wait.count("switch -CaseSensitive ($Stage)") == 1\n'
        b'    assert wait.count("HTTP_TASK_STAGE_REFUSED") == 1\n'
        b'    assert wait.count("_TASK_WAIT_REFUSED") == 1\n'
        b'    assert wait.count("_TASK_RESULT_REFUSED") == 1\n'
        b'    assert "$WaitFailure" not in wait\n'
        b'    assert "catch { $WaitFailed = $true; $Completed = $true }" in wait\n',
        b"",
    )
    replace_exact(
        b'        "try { $SendTask = $SendAsyncMethod.Invoke($Client, $SendArguments) }",\n'
        b'        "catch { throw (New-MrieStageARefusal \'HTTP_SEND_INVOKE_REFUSED\') }",\n',
        b'        "$SendTask = $SendAsyncMethod.Invoke($Client, $SendArguments)",\n',
    )
    replace_exact(
        b"def _rule219_reconstructed_rule218_entry() -> bytes:\n"
        b"    raw = _rule223_reconstructed_rule219_entry()\n"
        b"    assert (len(raw), hashlib.sha256(raw).hexdigest().upper()) == (\n"
        b"        RULE219_ENTRY_IDENTITY\n"
        b"    )\n",
        b"def _rule219_reconstructed_rule218_entry() -> bytes:\n"
        b'    raw = _bytes("scripts/phase3d_rule99_public_official_document_text_entry.ps1")\n'
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"\n'
        b"    ) == RULE219_ENTRY_IDENTITY\n",
    )
    replace_exact(
        b"def _rule219_reconstructed_rule218_transport() -> bytes:\n"
        b"    raw = _rule223_reconstructed_rule219_transport()\n"
        b"    assert (len(raw), hashlib.sha256(raw).hexdigest().upper()) == (\n"
        b"        RULE219_TRANSPORT_IDENTITY\n"
        b"    )\n",
        b"def _rule219_reconstructed_rule218_transport() -> bytes:\n"
        b'    raw = _bytes("scripts/phase3d_rule99_public_official_document_text_transport.mjs")\n'
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"\n'
        b"    ) == RULE219_TRANSPORT_IDENTITY\n",
    )
    replace_exact(
        b"def _rule219_reconstructed_rule218_focused_test() -> bytes:\n"
        b"    raw = _rule223_reconstructed_rule219_focused_test()\n",
        b"def _rule219_reconstructed_rule218_focused_test() -> bytes:\n"
        b'    raw = _bytes("tests/test_phase3d_rule99_public_official_document_text.py")\n',
    )
    replace_exact(
        b"def test_rule219_entry_exact_inverse_and_source_local_parser_contract() -> None:\n"
        b"    rule219_entry = _rule223_reconstructed_rule219_entry()\n"
        b"    assert (len(rule219_entry), hashlib.sha256(rule219_entry).hexdigest().upper()) == (\n"
        b"        RULE219_ENTRY_IDENTITY\n"
        b"    )\n",
        b"def test_rule219_entry_exact_inverse_and_source_local_parser_contract() -> None:\n"
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"\n'
        b"    ) == RULE219_ENTRY_IDENTITY\n",
    )
    replace_exact(
        b'    source = rule219_entry.decode("utf-8", "strict")\n',
        b"    source = _text(ENTRY)\n",
    )
    replace_exact(
        b"def test_rule219_transport_pin_only_inverse_and_fixture_identity() -> None:\n"
        b"    rule219_transport = _rule223_reconstructed_rule219_transport()\n"
        b"    assert (\n"
        b"        len(rule219_transport),\n"
        b"        hashlib.sha256(rule219_transport).hexdigest().upper(),\n"
        b"    ) == RULE219_TRANSPORT_IDENTITY\n",
        b"def test_rule219_transport_pin_only_inverse_and_fixture_identity() -> None:\n"
        b"    assert _identity(\n"
        b'        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"\n'
        b"    ) == RULE219_TRANSPORT_IDENTITY\n",
    )
    replace_exact(
        b'    source = rule219_transport.decode("utf-8", "strict")\n',
        b"    source = _text(TRANSPORT)\n",
    )
    assert (
        len(raw),
        hashlib.sha256(raw).hexdigest().upper(),
    ) == RULE223_RULE219_FOCUSED_TEST_IDENTITY
    return raw


def test_rule223_entry_classifier_is_exact_bounded_and_noncausal() -> None:
    assert _identity(
        "scripts/phase3d_rule99_public_official_document_text_entry.ps1"
    ) == RULE223_ENTRY_IDENTITY
    source = _text(ENTRY)
    wait = _function_block(source, "Wait-MrieHttpTask")
    expected_stage_map = (
        ("SEND", "HTTP_SEND"),
        ("RESPONSE_STREAM_ACQUIRE", "HTTP_RESPONSE_STREAM_ACQUIRE"),
        ("ENTITY_READ", "HTTP_ENTITY_READ"),
        ("ENTITY_EOF_READ", "HTTP_ENTITY_EOF_READ"),
    )
    for stage, prefix in expected_stage_map:
        assert wait.count(f"'{stage}' {{ $StagePrefix = '{prefix}'; break }}") == 1
    assert wait.count("HTTP_TASK_STAGE_REFUSED") == 1
    assert wait.count("_TASK_WAIT_REFUSED") == 1
    assert wait.count("_TASK_RESULT_REFUSED") == 1
    assert wait.index("HTTP_TASK_STAGE_REFUSED") < wait.index("$Task.Wait(")
    result_index = wait.index("$Task.GetAwaiter().GetResult()")
    assert result_index < wait.index("_TASK_RESULT_REFUSED")
    assert wait.index("_TASK_RESULT_REFUSED") < wait.index("_TASK_WAIT_REFUSED")
    assert "$WaitFailure" not in wait
    assert "catch { $WaitFailed = $true; $Completed = $true }" in wait
    for forbidden in (
        "InnerException",
        "StackTrace",
        "HResult",
        "TargetObject",
        "Exception.Message",
        "ErrorDetails",
    ):
        assert forbidden not in wait
    live = _function_block(source, "Get-MrieLiveSource")
    assert live.count("$SendAsyncMethod.Invoke(") == 1
    assert live.count("HTTP_SEND_INVOKE_REFUSED") == 1
    invoke_span = _unique_span(
        live,
        "try { $SendTask = $SendAsyncMethod.Invoke($Client, $SendArguments) }",
        "$script:Response = Wait-MrieHttpTask $SendTask 'SEND'",
    )
    assert "$_" not in invoke_span
    reconstructed = _rule223_reconstructed_rule219_entry()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE223_RULE219_ENTRY_IDENTITY


def test_rule223_synthetic_code_matrix_is_closed_and_exact() -> None:
    stage_prefixes = {
        "SEND": "HTTP_SEND",
        "RESPONSE_STREAM_ACQUIRE": "HTTP_RESPONSE_STREAM_ACQUIRE",
        "ENTITY_READ": "HTTP_ENTITY_READ",
        "ENTITY_EOF_READ": "HTTP_ENTITY_EOF_READ",
    }
    assert tuple(stage_prefixes) == (
        "SEND",
        "RESPONSE_STREAM_ACQUIRE",
        "ENTITY_READ",
        "ENTITY_EOF_READ",
    )
    assert tuple(prefix + "_TASK_WAIT_REFUSED" for prefix in stage_prefixes.values()) == (
        "HTTP_SEND_TASK_WAIT_REFUSED",
        "HTTP_RESPONSE_STREAM_ACQUIRE_TASK_WAIT_REFUSED",
        "HTTP_ENTITY_READ_TASK_WAIT_REFUSED",
        "HTTP_ENTITY_EOF_READ_TASK_WAIT_REFUSED",
    )
    assert tuple(prefix + "_TASK_RESULT_REFUSED" for prefix in stage_prefixes.values()) == (
        "HTTP_SEND_TASK_RESULT_REFUSED",
        "HTTP_RESPONSE_STREAM_ACQUIRE_TASK_RESULT_REFUSED",
        "HTTP_ENTITY_READ_TASK_RESULT_REFUSED",
        "HTTP_ENTITY_EOF_READ_TASK_RESULT_REFUSED",
    )
    assert "UNKNOWN" not in stage_prefixes
    assert "HTTP_TASK_STAGE_REFUSED" not in stage_prefixes.values()


def test_rule223_transport_diff_is_exact_two_literal_repin_and_fixture_is_unchanged() -> None:
    assert _identity(
        "scripts/phase3d_rule99_public_official_document_text_transport.mjs"
    ) == RULE223_TRANSPORT_IDENTITY
    source = _text(TRANSPORT)
    assert source.count(RULE223_ENTRY_IDENTITY[1]) == 1
    assert source.count(
        f"const EXPECTED_ENTRYPOINT_BYTES = {RULE223_ENTRY_IDENTITY[0]:_};"
    ) == 1
    reconstructed = _rule223_reconstructed_rule219_transport()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE223_RULE219_TRANSPORT_IDENTITY
    assert _identity(
        "tests/fixtures/phase3d_rule99_public_official_document_text_inert_response.v1.json"
    ) == RULE219_FIXTURE_IDENTITY


def test_rule223_focused_test_reconstructs_rule219_exactly() -> None:
    import ast

    reconstructed = _rule223_reconstructed_rule219_focused_test()
    assert (
        len(reconstructed),
        hashlib.sha256(reconstructed).hexdigest().upper(),
    ) == RULE223_RULE219_FOCUSED_TEST_IDENTITY
    ast.parse(reconstructed.decode("utf-8", "strict"))
    current = _bytes("tests/test_phase3d_rule99_public_official_document_text.py")
    assert current.count(RULE223_TEST_UPDATE_MARKER) == 1
    ast.parse(current.decode("utf-8", "strict"))
