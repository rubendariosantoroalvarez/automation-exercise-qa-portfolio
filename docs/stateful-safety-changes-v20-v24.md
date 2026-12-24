# Stateful safety revisions V20–V24 (source and evidence separated)

These are source changes and locally checked guards, not new remote passes. The original V3 API run created, verified, updated and deleted one synthetic account, with delete200 and login404; **there was no post-delete detail404 readback in that run**. Its seven test decisions remain historical evidence, not proof of the strengthened future criterion and not a reason to send another request to the previously deleted account.

The future Pytest API025, teardown and explicit recovery helper check both login404 and getUserDetailByEmail404 (no user). If login200, recovery verifies exact own detail email before a single delete, then both absence endpoints. Unknown ownership, deletion already attempted, mismatched response and open availability circuit are HOLD; preserve recovery, never retry automatically. API recovery is a separately authorized operation, not an ordinary fixture run.

The future Postman collection has **28 requests for the same 25 designed cases** (previous export 27 requests). API025 adds a separate own-detail absence GET after login404. The collection latches one delete attempt and retains the private fixture state unless both checks pass. No Postman runtime run has been performed; syntax and generated structure only. allow_write, private_recovery_ready, and global_stateful_clearance all default false. Set the write scopes only after external runner verification and the local fixture-preparation helper. A collection variable is not independent proof of local state or authorization; no secrets exported.

## Global stateful admission (metadata only)

All new browser stateful groups, API account fixture preparation and Postman private fixture preparation require:

- AE_QA_STATEFUL_ROOT: canonical dedicated root (name starts QA_AutomationExercise_), not a symlink/junction.
- AE_QA_STATEFUL_COPIES: local JSON array of **all** exact known relative independent project roots, including current copy.
- AE_QA_STATEFUL_TEMP_ROOTS: local JSON array of **all** exact relative prior/current dedicated temporary-parent directories (*temp-only*), including actual current TEMP.
- AE_QA_STATEFUL_PRIOR_STATES_VERIFIED=YES: set **only by the external runner after confirming global prior remote effects retired, normal quits, zero related processes and completeness of that manifest**.

Run python -m support.stateful_global as a metadata-only preflight. It compares exact manifests with a bounded dedicated-root scan (only expected direct/nested project markers and temp-parent metadata), rejects unknown candidate paths or links, missing/current unknown roots, prior private record entry or dedicated ae-qa-consent-* profile entry; no secret/profile contents read. It does not discover arbitrary copies outside the dedicated root or prove remote cleanup by itself. A new copy or TEMP is not permission to evade a pending effect. Do not copy/export these local environment values or paths to the public repository. All stateful execution serial, no automatic consent, no independent effects until all checks pass.

V18 UI051 blocked on modal close-control validation after first add was attempted, one profile retained. V20 **separate recovery succeeded** with exact original ID1 qty1, single normal removal, positive anonymous/empty and normal quit; zero processes and original profile retired. UI051 remains BLOCKED, not PASS. No subsequent stateful group is authorized merely by this report. V23/24 separate exact currently independent cases UI053,055,057–058, pending modal-dependent 051/052/054/056. Missing or mismatched actual cart row ID/quantity, duplicate/hidden/unknown row, or unverified control retains profile; no removal of unknown effect. Track exact cumulative owned quantity before every add. Native removal requires one exact visible enabled anchor in owned row/table, no form submission, safe self/base target.

The diagnostic plan for the blocked close control is distinct from a retest: static read-only metadata first if useful, or one own add with global gate and verified View Cart cleanup without clicking disputed close, if separately authorized. No new test count. No purchase/Place Order, no real account, no contact, no subscription/review submission, no profile export.
