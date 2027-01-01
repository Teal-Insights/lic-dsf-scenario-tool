# Recorded product decisions

Accepted product direction, 9 September 2026. Changes require a dated record explaining what supersedes the earlier decision; a restricted demonstration does not silently change the general product contract.

| ID | Decision | Status |
|---|---|---|
| G-001 | General-purpose, upload-first LIC-DSF scenario analysis over the template's own customized-scenario mechanism | Accepted |
| G-002 | Public repository, MIT software license and independently usable documentation | Required for release |
| G-003 | Public source and history contain general software and reviewed public documentation only | Mandatory |
| G-004 | Official World Bank published IDA21 template is the reference input; embedded Ghana-labelled data are illustrative | Accepted |
| G-005 | Supported uploads may calculate and export with explicit pending exact-Excel-verification labels | Accepted |
| G-006 | Hash identity, structural compatibility and numerical verification remain distinct | Accepted |
| G-007 | Work-in-progress notice, descriptive product title and numbered steps; modest maintainer attribution in footer | Accepted |
| G-008 | Saved scenarios, comparator, cumulative reasoning and explicit sharing scope are core features | Accepted |
| G-009 | Design against the Digital Public Goods Standard; formal recognition and legal/rights conclusions require their own evidence | Accepted |
| G-010 | Original workbooks and prior results remain recoverable; changed inputs invalidate current-result status | Accepted |
| G-011 | Two chart views: familiar Standard LIC-DSF and polished Policy briefing; one shared numerical/evidence record | Required in app and exports |

Implementation choices still requiring evidence include exact supported workbook layouts, treatment of populated customized-scenario cells, compatibility diagnostics, installation and platform acceptance. They must not be concealed behind an upload button or inferred solely from a template filename.

Implementation clarification, 9 September 2026: outward chart context is an optional label explicitly saved for the full workbook identity, with an independent revision. It never defaults from internal filenames, scenario names or private journals. New comparison exports use v2, preserving v1 reading and the existing numerical contract. Every rendered chart page retains evidence and a visible source-hash reference; neither the label nor the hash upgrades a verification claim.

## Analyst journey clarification

Use familiar projection-year language, visible illustrative learning examples and a purpose/scope explanation linked to the methodology. Put the shared chart-context label beside chart controls. Keep file identity and verification details accessible without making them the primary baseline view. Percentage-point adjustments step by 0.1, with typed precision; financing rate entry uses percent and converts once to the canonical decimal representation. Preserve untouched supplied rate precision. These presentation changes do not expand numerical coverage, add scenario-file import, or convert private journals into shared rationale.

## 10 September: generic exercises and shared explanations

Three illustrative exercise families use the loaded workbook’s years and supplied financing terms. Growth and funding have matched center cases; investment has a cost-only control and an explicitly assumed later growth benefit. All paths are visible and editable, with unsupported negative funding rates refused rather than clamped. No example is a calibrated recommendation.

New deliberately shared explanations are optional per driver and financing path, saved with scenario revisions and included in comparison-v3 JSON and PDF annexes. Missing explanations for adjusted drivers remain explicit. Existing private journals remain private. Additive workspace schema 3 migration does not rewrite earlier numerical records or promote private text. At this decision date, scenario-file import and annual-output expansion were separate pending work. The 11 September scenario-file decision below supersedes the import status only.

## Visible analyst workflow

The selected input has an editable 21-year path, nearby expandable help and a shared explanation field. Direction colors also use text/sign cues and remain distinct from unsaved-edit markers. Blank values are unfinished, not zero. A complete-grid view and changed-input summary support review. The five steps distinguish loaded, manually reviewed, saved, calculated, compared and download-prepared states; none implies fresh Excel verification.

A current calculation/comparison loads Standard LIC-DSF and Policy briefing previews together. Full-width charts are the default; side-by-side layout is available only on wide screens. Each view has explicitly labelled PDF/PNG downloads. Both images are accepted only for one unchanged comparison. Changing numerical inputs, source or selection clears both. The chart heading and the legend labels of the selected cases are edited in one **Chart text** panel beside the previews. Editing them retains the previews with their saved text and pauses comparison and downloads. **Apply to both views** or **Discard edits and keep saved text** refreshes both views automatically when the selected calculations are current and numerical inputs are unchanged; neither action recalculates the scenarios. A saved revision that changes only a case's name, legend label or shared explanations keeps its current calculation; only changed inputs or financing terms require a new calculation. Summaries of every selected alternative accompany the chosen indicator; full reported-year summaries also appear in both PDFs. The numerical engine, its selected-year output coverage, tolerances and sharing boundaries are unchanged. See the updated tutorial for the complete workflow.

## Documentation clarification

The row identifiers, units, year mapping and output coverage are consolidated in the [input/output reference](workbooks-inputs-outputs.md). [The tutorial](tutorial.md) uses only the separately supplied official illustrative workbook. Annual output expansion and hosted calculation remain pending. [Exchange and recovery](exchange-recovery.md) distinguishes scenario input files, comparison results and private workspace backups; the 11 September scenario-file decision below defines the supported exchange scope.

## 11 September: round 002 design slice (Claude Code implementation, independently reviewed)

Outward chart text is edited beside the previews: one **Chart text** panel in step 5 holds the heading and one legend label per selected case, with counters and a shared apply/discard pair. A legend change saves a new revision of the case; a revision that changes only the name, legend label or shared explanations keeps the calculation of the revision it was saved from (`store._numerical_base_revision`), while any change to inputs or financing terms, including a restore after an intervening change, still requires calculation. The exported `revision` is the current saved revision and `result_hash` still identifies the unchanged result.

State copy was made truthful: the step navigation no longer points backwards after a comparison, a draft edit that clears previews says so, a stale heading from another tab is reloaded automatically (or the draft is kept and the recovery button named), a single case compared with itself is flagged, and a chart render failure names the fix. Input safety: typographic minus signs pasted into number fields are converted or leave the field unfinished instead of flipping the sign; blank-year errors focus the visible year box; financing terms are checked before save; the scenario name is required; legend labels are checked for emptiness, duplicates, paths and the reserved “Reference baseline” at save time; intake refusals are plain sentences.

Presentation: colours mean the same in both chart views (baseline navy, emphasised case cyan, comparator gray); the standard overview has one legend and labelled threshold lines; the analyst's heading is the page title with the view name as a kicker; policy headlines name the comparator and the unit (“Lower growth is 1.1 pp of GDP above Growth control in 2044”) and the app lists the same sentences as text takeaways; negative numbers use a typographic minus; the sampled-points caveat is printed once per page; annex driver labels are bold. Download names are `scenario-comparison-standard`, `scenario-comparison-policy` and `scenario-comparison-data.json`. Indicator names on screen match the exports. The comparison table shows two decimals and no difference column for the comparator.

Deferred with reasons: connector length in the policy overview (a relative-difference encoding would change the chart's meaning; decision requested), one paper size for all PDF pages (layout risk for long headings; separate slice), keeping previews on screen while a draft is dirty (conflicts with the “changing inputs clears both” contract; decision requested), a revisions list and restore, and a glyph check at heading apply time.

### 11 September, corrections after Codex review (R2-CX-01 to R2-CX-04)

Legend labels and the heading are applied through one atomic store operation (`ScenarioStore.save_chart_text`, route `/api/chart-text`): all values validated first, all expected revisions checked in one `BEGIN IMMEDIATE` transaction, complete rollback on any refusal, and the final label set validated as a whole so swaps are accepted and duplicates refused. After any chart-text apply, discard or automatic conflict reload, the open case is reloaded as one coherent editor snapshot (inputs, financing terms, explanations, revision, result state) with an unsaved journal draft preserved; a new revision token is never combined with older editor inputs. The inline calculation status beside the Calculate button is derived from the actual state on every exit path (refused start, failed or interrupted job, review-required result, a newer draft during the run). No engine, evidence, tolerance or privacy behavior changed.

## 11 September: single-scenario file exchange

One `lic-dsf-scenario-v1` file carries a complete numerical definition, exact workbook SHA-256 and projection years, shared label and shared explanations. Download selects these fields from the saved revision after server readback. It excludes the workbook, results, evidence, private journal, internal name and chart heading.

Import requires the exact loaded workbook and year sequence and opens a new unsaved draft. The shared label becomes its initial workspace name and chart label; review, save and calculate remain explicit steps. Saved cases are never overwritten by import. Unsupported fields/versions, invalid paths, financing or text, and files above 131,072 bytes are refused. Comparison-v3 results remain a different, non-importable format.

This supersedes earlier statements that all scenario-file import is pending. Cross-workbook translation, year remapping, upstream-model translation and multi-case sets remain outside this exchange contract. Numerical coverage, verification rules and full-workspace recovery are unchanged.

## 12 September: readable chart callouts and explanation continuations

Policy chart endpoint leaders stay to the left of the label column and below the text layer. Each label retains its actual observed year and value. PDF annexes keep driver headings with the first explanation lines and repeat the driver heading with a continuation marker when an explanation spans pages. These are renderer changes; numerical definitions, calculations, evidence and sharing fields are unchanged. Existing result identities remain bound to the code version that produced them; renderer validation alone does not establish acceptance of calculations under a newer application identity.


## Comparison clarity and reopening

Reopen a saved workbook in step 1 to retrieve its scenarios. The interface distinguishes a workbook that has not been selected from a selected workbook without saved cases. Scenario-label counters refresh when a draft or saved case opens.

The workbook reference baseline and a calculated customized scenario can differ even with zero macro adjustments. Choose a comparison case that isolates the assumptions being examined, and review macroeconomic paths and financing terms together. A reference-to-control difference is not itself a policy effect. This reminder is visible beside the chart previews. Standard-view lines may overlap when differences are small; the policy view shows differences explicitly.

Policy detail charts show differences from the selected comparison case across every reported year, with a zero line and explicit percentage-point units. Standard charts retain levels and thresholds. Neutral policy titles do not pick a winning case. Summaries cover every selected alternative: latest comparable value, reported minimum and maximum difference, sign changes and missing coverage. They do not infer annual peaks or causal benefits. Summaries and policy labels distinguish exact zero (0.00) from nonzero differences below 0.005 pp (≈0.00). Values use two decimals, or scientific notation for magnitudes of 10²¹ or more. The ordinary table rounds small differences; CSV/JSON retain full precision.


## Portable charts and complete briefing packet

The interface uses locally bundled IBM Plex Serif and Inter under the SIL Open Font License. No remote font service or extra user installation is required. Both chart styles show one selected indicator as a crisp SVG; choose another indicator to update both together. The standard overview remains available in the PDF report. The underlying observations, comparison and evidence are identical. Chart lines join only the supported reported years.

Download briefing packet (.zip) produces both PDF reports, twelve individual PNG and twelve vector SVG charts, five CSV tables, an Excel workbook with the same tables, full-precision comparison JSON and a SHA-256 file manifest. Tables include results, annual macro adjustments, financing terms, shared explanations and evidence. They carry the workbook identity and verification status. CSV/JSON numbers are not presentation-rounded; Excel retains its native numeric precision. Blank observations stay missing and calculation error strings remain text. CSV user text beginning with a formula character receives a protective apostrophe; the JSON preserves original text.

The packet is built from one current saved comparison, using the same export field selection as existing JSON. It excludes the original workbook, private journal and internal workspace names. Shared explanations can contain sensitive information: inspect the packet before sharing. It is not a backup or an importable scenario file.


## Readable guidance and evidence

Both PDF reports now begin with a reading guide, and Excel opens a **Read me first** sheet. These explain purpose, source, assumptions, comparison, check limits and file fingerprints before technical detail. CSV/JSON schemas and exact numerical values are unchanged. See [reading and sharing a briefing](reading-briefing.md).

Contextual help must explain an unfamiliar term at its point of use. Progress distinguishes missing calculations from missing selection. Input summaries may show rounded, abbreviated paths while exact edits and exports remain unchanged; small nonzero values must not appear as literal zero. No automated economic-realism assessment or official endorsement is implied.


## 12 September: general-purpose comparison corrections

This supersedes the earlier first-alternative/latest-year headline rule. No use case receives an automatic causal story. Policy detail charts plot differences over all reported years. Every alternative receives a summary of the latest comparable observation, reported range, sign changes and missing coverage. The PDF snapshot uses the last reported year consistently, retaining missing values rather than silently switching the entire panel to an earlier year. Case colours and markers are shared across views, with alternatives sorted by shared label. Both PDFs include the all-indicator summaries. Numerical CSV/JSON contracts remain unchanged.

Table links open and focus the numerical table below the sticky status bar. Tables retain native scrolling and keyboard access. The active editor names its case and revision. A saved-input comparison distinguishes changed macro paths from financing treatment. Full-width charts remain the default and narrow screens cannot switch to unreadably small side-by-side panels. The 2024 references are explicitly identified as climate-section guidance; application to general scenario analysis is an interpretation.


## 13 September: experimental release, documentation and contributions

The first downloadable preview supports an explicit Windows and Mac distribution plan with architecture-specific evidence and honest signing status. Documentation should combine approachable worked guides with a useful code reference. Describe iterative development and welcome stakeholder co-design without implying endorsement. Provide a forwardable institutional IT information page without a blanket ask-IT-first onboarding step. Welcome contributions subject to maintainer roadmap control, contributor accountability, meaningful review and secure release controls.


## 13 September: DPG evidence and practical design choices

Maintain the earlier indicator-by-indicator DPG assessment, updating evidence as capabilities change. The standard informs good practices and iterative stakeholder co-design; no certification, formal recognition or full-compliance claim is made. Evaluate consequential technical requirements against stakeholder needs, privacy, security, accessibility and maintenance costs without assuming a conflict. Record unmet or uncertain criteria honestly. Formal nomination remains optional, and actual confidentiality, rights or analytical defects still require correction or a narrower offered scope.


## 13 September: locale-independent calculation files

Calculation requests, results and errors use explicit UTF-8 encoding at both ends of the worker boundary. An isolated Windows interpreter may ignore Python encoding environment variables, so a non-English workbook path must not depend on the operating-system locale. A subprocess regression reproduces the prior failure under a non-UTF-8 default. This changes file encoding only, not scenario assumptions, numerical methods or tolerances.


## 13 September: workbook XML intake hardening

Inspect every workbook ZIP member with a declaration-aware XML parser before downstream workbook reading. Reject DTDs/entities regardless of UTF-8/UTF-16 encoding or part filename. Malformed known XML parts fail with a stable intake error. Small valid-ZIP regression cases reproduce prior encoding/extension bypasses and verify their rejection. This does not execute macros, refresh external links or change economic formulas.


## 13 September: built-in teaching cases without file handling

First use should offer an optional official-example route without workbook selection or JSON import. This supersedes requiring separate workbook/scenario-file handling in the main tutorial, while preserving own-workbook intake and optional advanced exchange. The direct World Bank download is pinned to the recorded bytes, checked before use and cached locally; internet is needed for initial acquisition, not subsequent cached exercises. The template remains outside application archives and MIT licensing. No private workbook or scenario inputs are sent to its publisher.

The prepared investment set consists of No investment, Larger assumed benefit and Smaller assumed benefit, with matched 8% interest, 4-year grace and 9-year maturity. These complete paths include their coordinated fiscal assumptions and are tied to the exact official illustrative workbook. Each opens as an unsaved draft for review, save and calculation. The main tutorial compares against No investment; it neither estimates investment returns nor treats a reference-baseline/control gap as an investment effect. Simpler generic exercises remain available separately.

This direction is implemented in the alpha.2 source. This reconciled candidate requires fresh source checks and independent artifact review. Final rebuilt artifacts, actual public availability and release-specific installation acceptance remain separate. The calculation engine and numerical evidence limits are unchanged; independent fresh Excel verification and a complete offline/network audit are not established by these checks.

## 13 September: bounded packet rendering performance

Packet rendering reuses measured line wraps only within one export and reuses identical spreadsheet style objects. Printable ASCII prefix fitting uses measured binary search with the bundled fonts; Unicode/control text retains sequential fitting. The cache is bounded and discarded on completion or failure. All report layouts, font assets, PNG resolution, SVG outlines, tables, provenance and output inventory remain unchanged. Same-input packet equivalence and performance acceptance are separate from numerical verification; a new application identity requires fresh prepared teaching results.

## 14 September: reconcile the next desktop source candidate

The 0.1.0a2 source carries the application corrections used online into the desktop code: built-in example acquisition and teaching cases, clearer input summaries, stale-comparison feedback and bounded packet text layout. The hosted wrapper and deployment configuration are outside this source change. The public documentation deployment workflow and responsive site styles retain their existing bytes.

Preserve the three teaching-resource files exactly. All numerical definitions, projection years, financing assumptions and shared explanations retain their reviewed values. The label Larger assumed benefit supersedes Earlier assumed benefit; this corrects the label without changing the timing or size of any assumption.

At this source-reconciliation stage, desktop launcher corrections and Open Anyway guidance required separate bundle implementation and acceptance. The [release notes](release-notes-0.1.0a2.md) now describe the package changes and distinguish them from platform acceptance. Fresh source checks and exact package review cannot establish fresh Excel verification, hosted security acceptance or signing.

## 15 September: preserve teaching-resource bytes during checkout

The built-in JSON assumptions retain LF line endings in Git checkouts through a scoped `.gitattributes` rule. A Windows-style checkout with `core.autocrlf=true` previously converted these resources to CRLF; building and installing a wheel retained the converted bytes and the integrity check refused them. The source archive includes the attributes file so the rule also survives source distribution.

This mechanical correction preserves every reviewed resource byte and the existing expected fingerprints. It changes no numerical definition, year, financing assumption, shared explanation or integrity-check behavior. A scratch Git regression exercises CRLF conversion with an unprotected control file and checks the protected resources. A macOS simulation establishes the conversion mechanism; actual Windows CI and final desktop-package acceptance require separate evidence.

## 15 September: combine platform documentation for alpha.2

The release documentation combines Windows extraction and missing-runtime guidance with the unsigned Mac approval and stopping steps. Both platform packages must carry the same documentation commit as the release tag. This documentation-only integration changes no application source, teaching assumption, evaluator identity or numerical tolerance.

Bundled status prose records the evidence available at package assembly. Later platform receipts belong with the matching release and must identify the exact archive, source commit, environment, steps and observed result. Keep every unperformed check explicitly unverified; a later passing test does not alter the historical assembly status or establish coverage beyond that test. Source/history admission, package admission, actual desktop acceptance and fresh Excel verification remain separate.


## 3 October: separate unsigned Windows launcher build

A manual, main-only workflow compiles the general launcher with the hosted runner's existing x64 MSVC and Windows SDK. It records exact source, toolchain and PE evidence and uploads the unsigned executable separately from build diagnostics, with seven-day retention. Scoped LF attributes preserve the four pinned bootstrap source inputs during checkout.

This adds a build route and maintainer guidance. It does not change application calculations, teaching resources, existing source-check runners or documentation deployment. The resulting PE still needs artifact review and native process/package acceptance. Signing, Windows11 standard-user launch, Excel acceptance and public release remain separate. No signing credential, cloud resource or release permission is introduced.

## 7 October: recoverable workspace reads and confirmed visit deletion

Visit information and workbook reads must pass HTTP, JSON and response-shape checks before replacing the current browser workspace. A pending workbook request advances the existing source generation immediately; failure never restores an old generation or permits an old callback to land. Failed reads keep the previous workspace and provide an explicit retry. A retry cannot discard an unsaved scenario, journal or chart-text draft.

The illustrative hosted delete action retains confirmation, prevents duplicate in-flight requests, reports refusals or an unconfirmed response, and redirects only after the server confirms deletion. A lost response may follow a completed deletion; the interface must say that uncertainty plainly. If a subsequent response says the visit is unavailable, offer entry without claiming that temporary server work can be recovered. Existing visit limits, illustrative-only intake, calculations, saved cases and sharing boundaries are unchanged. Source and neutral frontend tests do not establish live browser, downloaded-file, numerical or deployment acceptance.


## Hosted calculation execution evidence

A successful uncached hosted calculation records `evidence.execution.mode` as
`fresh_calculation_for_visit` and `fresh_calculation_for_visit` as true after the
child succeeds, before its result is stored. The original child result hash is
retained as `calculated_result_hash`; the annotated result receives a new hash.
All numerical values, scenario/runtime identities, warnings and existing
revision/workbook/input refusal checks remain unchanged. Prepared teaching
result reuse continues to record false and its original prepared-result hash.
Fresh execution is not fresh Excel verification or numerical acceptance.
Changing package source changes its engine identity, so release preparation
must produce new identity-matched prepared teaching results; old results are
not rebaselined or admitted by this evidence-only change.


## Save and briefing guidance in the illustrative hosted source

Carry the tested neutral save/export help into the hosted frontend through the help elements and four guarded text updates alone. Preserve the hosted visit/recovery/waiting code, chart editing, both views, calculation/export gates and public teaching assumptions. The local guidance component exercised new save, same-case rename/update, duplicate and new-scenario creation; it did not calculate or establish hosted acceptance. This source port remains unrun and unpublished.

The source-only change leaves all Python engine-identity inputs unchanged. A rebuilt application wheel and image still need their own exact inventory/hash bindings. Live admission requires the approved reproducible build/rollback route and three cold complete visits, including Windows, ending in downloaded packets. Authentication, Linux/base/ABI/runtime, publication and native-device dependencies remain separate. No source receipt substitutes for those observations.


## 12 October: recover a prepared briefing download

Keep one completed packet in browser memory for the unchanged saved comparison and show **Save prepared briefing packet** beside the original action. The initial download attempt remains; the visible link can save the same bytes without another render or export slot. Comparison/source/input/chart-text invalidation and page termination revoke the copy. Existing recovery, calculation, sharing and illustrative visit limits remain authoritative. No arbitrary short expiry is added to this recovery action.

The source-visible missing retry control motivated this change. It is not an identified cause of the earlier live error or the observed download-event timeout. Frontend response/DOM tests are component evidence; actual downloaded-and-opened bytes, three cold live visits including Windows, release/image/runtime and fresh Excel evidence remain separate.


## 5 November 2026: generated library is the calculation backend

Supported outputs are calculated by the pinned `lic-dsf-2025-08-12` package at commit `121015367f8ca6a6d9dab5fc94bfe9596605fd00`, loaded with `Model.from_workbook`. excel-grapher is no longer an application dependency, and the semantic adapter is removed. Source installation requires Python 3.13 because that library requires it. `fastpyxl` is pinned at 1.1.0 for the same reason. The result contract, probe addresses, evidence labels and absolute tolerance `1e-6` stay in place. Sampled values come from the library's Chart Data series that the template displays on Output 3 and Output 7. Thresholds still come from cached CI Summary cells. Scenario adjustments are written into a temporary copy of the workbook; the analyst's file is not saved.

Changing the calculation identity invalidates saved current-run matches. Prepared teaching results from the previous evaluator are not rebaselined, and the official-example regression fixture is not rewritten. Fresh Excel verification was not run. Earlier Mac 3.11 packages and the Windows Server pilot were not rebuilt or rerun against this library.

On this revision the official-example no-change control matched the existing regression reference for 606 leaves at tolerance `1e-6`. That comparison was not a fresh Excel recalculation, and the reference was not rewritten. The lower-growth case did not complete.

Three defects in this library revision are unresolved and are not product requirements. Projection-year columns stay bound to the library's 2024 snapshot when the workbook's current year changes. `from_workbook` does not import user-entered override cells, including external financing terms typed over formula cells. `customized_public_delta` rejects negative values, including the lower-growth adjustment of −1 percentage point. Tests that state the correct behavior of these cases are expected to fail until a later library revision fixes them. Do not skip those tests, relax the tolerance, or edit the regression fixture to hide the mismatch.


## 6 November 2026: calculation library revision e0f5a8c

The pinned `lic-dsf-2025-08-12` revision is now `e0f5a8c2359e6931bb43adfdcb16a754232b2ffd`. The package version remains 0.1.0. This identity change invalidates saved current-run matches. The official-example regression fixture was not rewritten, and fresh Excel verification was not run.

On this revision the no-change control and the lower-growth case both matched the existing regression reference: 606 leaves each, at tolerance `1e-6`. That comparison was not a fresh Excel recalculation.

`customized_public_delta` accepts a negative growth adjustment, including −1 percentage point. Projection years follow cached formula year headers when those caches move with the workbook's current year. The library does not recalculate the header formulas itself, so a current-year edit whose header caches still say 2024 stays on 2024. Replacing those headers with literals is not the same as a recalculated save.

One defect remains unresolved and is not a product requirement. User-entered financing terms that replace the formulas in Customized Scenario-External C21, C23 and C24 are still ignored. The generated financing series continues to read Input 7. The check for those three cells stays failed. Do not skip it, relax the tolerance, or edit the regression fixture to hide it.


## 8 November 2026: calculation library revision 05d7f03

The pinned `lic-dsf-2025-08-12` revision is now `05d7f03862348df18d2b45a5d4a86152836edda4`. That generated package records excel-grapher 24.1.16. The package version remains 0.1.0. This identity change invalidates saved current-run matches. The official-example regression fixture was not rewritten, that regression was not rerun, and fresh Excel verification was not run.

`from_workbook` imports financing terms typed over the formulas in Customized Scenario-External C21, C23 and C24. The check for those three cells passed, at tolerance `1e-6`, as did the checks for a negative growth adjustment and for a projection year carried by cached formula headers. Projection years still follow those cached headers. The library does not recalculate the header formulas, so a current-year edit whose header caches still say 2024 stays on 2024.


## 9 November 2026: fresh Excel comparison of two illustrative cases

Desktop Excel 16.0.20527.20112 on 64-bit Windows recalculated byte copies of the official illustrative workbook for No investment and Larger assumed benefit. Macros stayed disabled and external links were not refreshed. The publisher file hash remained `3a0a0b80c7cbc95ac953f25ecae0b437129d669ceb8aeefb54ab86dc8727ea86`.

The library was `lic-dsf-2025-08-12` 0.1.0 at `05d7f03862348df18d2b45a5d4a86152836edda4`, using `generated_library_chart_series`. Both application runs were `computed_unverified` and matched the saved workbook cache on 76 of 76 probes. Excel's values for those probes agreed with the library samples. The largest absolute difference was `5.684341886080802e-14`, inside the locked tolerance `1e-6`. There was no first divergence. The four text sentinels matched exactly, and the public-debt benchmark cell stayed 55.

The application still labels these results `exact_excel: pending`. The receipt covers this workbook, these two built-in definitions, this engine revision and these 76 probes. Smaller assumed benefit, other outputs and other workbooks are outside it. The input mapping, procedure and recalculated fingerprints are in [verification](verification.md).


## 9 November 2026: in-browser application proof of concept

The five-step workspace can run in the browser. `python poc/browser/serve.py` serves the existing page at `/` with a same-origin bridge. Pyodide, in a worker in that tab, answers the application routes and calls the same `calculate` function. There is no calculation subprocess. The smaller calculation page remains at `/index.html`.

The pinned library stays `lic-dsf-2025-08-12` 0.1.0 at `05d7f03862348df18d2b45a5d4a86152836edda4`. This session module is loaded as source by the worker and is not part of the installed package, so the calculation identity is unchanged. The result contract, probe addresses, evidence labels and absolute tolerance `1e-6` stay in place. `exact_excel` remains pending. The Excel receipt above is not extended to the browser, to Smaller assumed benefit, or to other workbooks.

The analyst's workbook is not sent to the static server. The official illustrative template is an exception: the publisher's host does not allow the browser to download it, so the local server fetches that fixed public file only after the analyst asks, checks its size and SHA-256, and gives those bytes to the tab. Saved scenarios and the workbook copy then remain in the browser profile for this site. Clearing the site's data removes them. A refresh during a calculation can lose that unfinished run; the saved inputs remain.

The desktop time limit and subprocess lease are not available in the tab. One calculation occupies the worker until it returns, so a save or poll waits behind it. The page already shows that a calculation is running. Chart images use Pyodide's matplotlib and the package fonts. This page is not a release and does not replace the local server.

## 16 November 2026: in-browser application

This supersedes the 9 November 2026 label "proof of concept" for the in-browser workspace. `poc/browser/` serves the existing five-step page and answers its routes with Pyodide in the tab. That is the in-browser application. The desktop application remains available through the local server. The directory name `poc` is unchanged. The library pin, result contract, evidence labels, absolute tolerance `1e-6`, and the 9 November Excel receipt are unchanged.

## 16 November 2026: public in-browser address

The supported public address of the in-browser application is `https://d3iptw2fvdc3fp.cloudfront.net/`. `/` is the five-step workspace. The desktop application remains available through the local server. This address is the static in-browser application. A separate illustrative hosted server was still in the source at this date. The 17 November 2026 removal decision below withdraws it.

CloudFront terminates HTTPS for that hostname. The distribution ID is `E17B33HD6XO4KP`. Its first origin was the instance public DNS name over HTTP on port 80. The private S3 origin below supersedes that origin.

The origin sends `Cache-Control: no-store`. Cache policy `lic-dsf-browser-trial` (`08eaaa2f-248d-4827-9cdf-3f98beef0938`) sets a minimum and default TTL of 86400 seconds and a maximum of 31536000 seconds. The minimum TTL is what keeps those responses cached. Cookies, query strings and request headers are outside the cache key. Gzip and Brotli are enabled. Paths are reused across versions, so a query string does not select a new version.

After the origin is serving the new files, invalidate `/*` on `E17B33HD6XO4KP` and wait until that invalidation is completed. The next request for a URL is a miss, and the request after that is a hit. On 16 November 2026, invalidation `I4R42TUIO7JGCIZZVCC137Y5I9` completed. `/` and `/app-worker.js` each then returned a miss followed by a hit. `/` was 165,590 bytes and `/app-worker.js` was 4,999 bytes.

The page answers `/api/` in the browser. Saved scenarios and the workbook copy belong to this hostname. The Python runtime is downloaded from jsDelivr. The library pin, result contract, evidence labels, absolute tolerance `1e-6`, and the 9 November Excel receipt are unchanged.

## 16 November 2026: private S3 origin

This supersedes the EC2 origin in the public in-browser address decision above. Distribution `E17B33HD6XO4KP` reads a private S3 bucket through origin access control. The bucket does not allow public reads. Objects carry `Cache-Control: no-store`, and the cache policy above still keeps CloudFront copies for at least one day.

`/` and `/app` are rewritten to the stored five-step page. `/index.html` remains the smaller calculation page. The checked official template is stored with the site files. A publish uploads the new objects and then invalidates `/*`. On 16 November 2026, invalidation `I2M9LGL2DFGAL4T84WS7OZZBWO` completed after the origin change. `/` was a miss and the following request was a hit. `/` and `/app` were 165,590 bytes. `/index.html` was 9,501 bytes. The template object was 5,504,930 bytes and its SHA-256 remained `3a0a0b80c7cbc95ac953f25ecae0b437129d669ceb8aeefb54ab86dc8727ea86`.

The bucket, access-control, and route-function identifiers are kept in the ignored `.env` file. They are not part of the public source. The template object is not part of the source either.

## 17 November 2026: projection years after the template's 2024

The pinned library remains `lic-dsf-2025-08-12` 0.1.0 at `05d7f03862348df18d2b45a5d4a86152836edda4`. Its generated formulas still contain the template calendar. This application retargets those formulas, for the duration of a calculation, by the difference between the workbook's first projection year and 2024. A workbook whose cached headers still say 2024 stays on 2024. Loading a workbook is unchanged. The absolute tolerance stays `1e-6`. `exact_excel` stays pending. The 9 November Excel receipt is not extended.

The checked reproduction is the official illustrative workbook with every cached year header moved one year later and Input 1 - Basics C18 set to 2025. Before the correction, that case did not calculate: `input3_us_deflator` rejected the shifted axis, `ext_debt_old_mlt_debt_service` raised `CoordinateError` on `('IMF', 2024)`, and Input 5 vintage principal looked up stock at the literal template year 2024. After the correction, the six chart metrics at offsets 0, 2, 5, 10, 15 and 20, for the reference baseline and the as-supplied customized case, match the official workbook's samples at the same offset. The largest absolute difference on those 72 points was 0. Baseline PV of PPG external debt-to-GDP at offset 0 is `44.88462374681342` on both axes (2024 in the official file, 2025 in the shifted file). The external rating, overall rating and selected shock remain `High`, `High` and `Exports`. This is a comparison with the official samples, not a fresh Excel recalculation of a 2025 workbook. That reproduction was run again after the baked-row correction below and still matched.

The library also bakes the template's classification, CPIA, remittance and GDP rows. A row whose cells still match that snapshot stays on the snapshot. A row that differs is read from the workbook for that calculation, and the snapshot is restored afterward. Loading declared inputs is unchanged. On 17 November 2026 the Excel-recalculated public converter output matched all 76 probes at `1e-6`, chart samples and the four rating and shock sentinels. That file is not in the repository. `tests/test_shifted_projection_probes.py` uses `DSF_SHIFTED_WORKBOOK` when that variable is set, otherwise a local copy or `PUBLIC_REPRO_DRIVE_LINK`. With none of those, the check is skipped. A workbook that disagrees still fails.

The calculation identity changes because the application source changed. Saved current-run matches from the previous identity are no longer current. The official-example regression fixture was not rewritten.

On 17 November 2026 this revision was published to the public in-browser application. The page, scripts, manifest, fonts and official template object were already the bytes on this branch, so they were left in place. The application wheel was replaced. It is 728,729 bytes and its SHA-256 is `327a5046810af030e84be429eaef9270a22754b358e7600e3dc5598f0e8164b7`. Invalidation `IB8S47MRCYM4E8GQP583D96J1E` completed. The next request for the wheel was a miss and the following request was a hit. `exact_excel` stays pending.

## 17 November 2026: local-calculation note for ministries and IT

[Local calculation for ministries and IT](browser-local-calculation.md) is the forwardable note for issue 20. Calculation in the browser-based calculator runs on the analyst’s computer. Teal Insights does not receive the workbook or results by default. That statement is data confidentiality. It is not a security certification, a completed network audit, or a choice of delivery architecture. A live address remains a separate integrity question for the companion delivery note. This repository does not yet contain that companion note. The current public address reuses paths, so replacing files there changes what a later visit runs.

Before production use, a ministry-facing page must link a Terms of Service and a Privacy Policy on the same origin or an agreed institutional host. The note states what those documents must cover. It does not contain their legal text. Teal Insights drafts them. A maintainer reviews the draft against the note. Counsel reviews them when Teal Insights’ counsel requires that review. Canonical URLs are not yet assigned. The drafting task is issue 22; the counsel-approved copy will be linked or attached there.

Numerical coverage, the Excel receipt, and the absolute tolerance `1e-6` are unchanged.

## 17 November 2026: remove the illustrative hosted pilot

This supersedes the boundary that kept a separate Waitress and Caddy illustrative server beside the desktop application and the public in-browser application.

That pilot is removed from the source. The removed pieces are `hosted_server.py`, `hosted.py`, `hosted_wait.js`, the hosted cache, queue, export and worker modules, the deploy image and Caddy files, `.dockerignore`, `docs/hosted-pilot.md`, and the pilot verification scripts and tests. Waitress was never a package dependency.

The desktop application and the in-browser application remain. Both still start from `web.html` and the shared calculation modules. The shared page no longer includes the visit-deletion control. A failed workbook or boot read still keeps the current screen and offers **Retry loading**.

Visit limits, the one-hour visit lifetime, and the hosted no-upload boundary are no longer product behavior. Earlier decision entries that describe that pilot record the service as it was. They do not keep it in the tree.

The calculation identity, the absolute tolerance `1e-6`, the 9 November Excel receipt, and the CloudFront private-S3 origin are unchanged.

## 18 November 2026: calculation failure cell

Unexpected calculation errors still use the stable code `calculation_failed_private_details_available`. The local application and the in-browser application also show the engine exception type and message beside Calculate. When that message names a generated input, the diagnostic includes the worksheet cell from the pinned library's cell map, such as `Input 4 - External Financing!D16`. The text can contain a workbook value. It stays on the calculation screen until the next calculation, case change, or workbook change, and the local worker writes it to that job's `error.json`. It is not saved on the scenario and not included in a briefing export. A traceback, or an engine message containing a slash or backslash, is omitted.

The checked case is the library message `input4_blend_variant out of domain: 'IDA NEW Blend fixed' not in {'IDA NEW Blend floating'}`, which names `Input 4 - External Financing!D16`. A coordinate message names the cell for that coordinate. A sequence index does not, because the library message does not identify a coordinate. Numerical results, tolerances, and the 9 November Excel receipt are unchanged. The calculation identity changes because the application source changed, so a saved run from the previous identity is no longer current.

## 2 December 2026: same-origin Pyodide 314.0.7

This supersedes the jsDelivr download in the 16 November 2026 public in-browser address decision for this source. The in-browser workers and the wheel manifest load unmodified Pyodide 314.0.7 from `/pyodide/v314.0.7/full/` on the page origin. `loadPyodide` receives that directory as `indexURL` and as `packageBaseUrl`. The same pin was loaded from `https://cdn.jsdelivr.net/pyodide/v314.0.7/full/`.

The runtime files are not in this source tree. The source release is the full distribution archive `pyodide-314.0.7.tar.bz2` at `https://github.com/pyodide/pyodide/releases/download/314.0.7/pyodide-314.0.7.tar.bz2`, tag `314.0.7`, commit `b1e4fcc2488962f6360a97f19b9982d6fdb5d16f` (337,536,678 bytes, SHA-256 `192b5864e6e6d30ab074861af800cb8b4acb0998ef0f9342c3367448aeb86645`). The license at that commit is Mozilla Public License 2.0, separate from this application's MIT license.

From a source checkout, `python poc/browser/serve.py` serves one filename under `/pyodide/v314.0.7/full/` by reading it from `https://d3iptw2fvdc3fp.cloudfront.net`. A redirect whose final host or path leaves that directory is refused. An upstream error is replaced with a fixed unavailable message.

On 2 December 2026 the public address served these files under `/pyodide/v314.0.7/full/`. Each response carried `Cache-Control: public, max-age=31536000, immutable`. 31536000 seconds is 365 days. `pyodide.mjs` was 17,931 bytes, SHA-256 `6f1d60f7bf529beb300f0f47983c921d3982363640ba20af0e38efdddbc66109`, and matched the jsDelivr file. `pyodide.asm.wasm` was 9,598,218 bytes, SHA-256 `cc36e3cab04fdfc9a63ff13eb52eae2b911bf46c025cc7b281f394bd3de1d5e6`, and matched. `pyodide-lock.json` was 119,077 bytes, SHA-256 `5dc2fc119108bc148c7457dc86e7675b5c87e1cafd420b9c34c1eaef7b36c010`, and matched. `python_stdlib.zip` was 2,545,637 bytes, SHA-256 `fa1957e5777068fc4f7437f96d860ae2fbe9c19732ba06c84e004ec16dd7dd7a`, and matched. The served `LICENSE` was 16,725 bytes, SHA-256 `1f256ecad192880510e84ad60474eab7589218784b9a50bc7ceee34c2b91f1d5`, the same as `LICENSE` at the commit above. These content lengths also matched the jsDelivr objects: `micropip-0.11.1-py3-none-any.whl` 115,486 bytes, `numpy-2.4.6-cp314-cp314-pyemscripten_2026_0_wasm32.whl` 2,960,568 bytes, `pyyaml-6.0.3-cp314-cp314-pyemscripten_2026_0_wasm32.whl` 112,901 bytes, `matplotlib-3.10.8-cp314-cp314-pyemscripten_2026_0_wasm32.whl` 6,982,033 bytes, `packaging-26.1-py3-none-any.whl` 95,852 bytes, and `pillow-12.2.0-cp314-cp314-pyemscripten_2026_0_wasm32.whl` 1,037,806 bytes. Those six wheels were not hashed. The lock file names 357 packages. This check did not inventory the rest.

The published page had not switched. `/app-worker.js` was 4,999 bytes and still imported `https://cdn.jsdelivr.net/pyodide/v314.0.7/full/pyodide.mjs`. `/manifest.json` still named that jsDelivr directory. Visitors to the public address still download the runtime from jsDelivr until this source is published. The library pin, result contract, evidence labels, absolute tolerance `1e-6`, and the 9 November Excel receipt are unchanged.

## 6 December 2026: publish the merged public application

This publishes `main` at `2a42116` to the private S3 origin. The uploaded objects are the five-step page, the calculation page, both workers, the browser session, the wheel manifest, and the application wheel. Fonts, the checked official template, the generated library wheel, and the Pyodide runtime objects were already the bytes to keep, so they were left in place. Each uploaded object carries `Cache-Control: no-store`.

`/` and `/app` are the five-step page, `workspace.html`, 164,366 bytes, SHA-256 `3c34f5db309723ad8f629fb42ef736a014f59cb417d9de0478bc02c05ead3dce`. `/index.html` is 9,505 bytes, SHA-256 `f54957aea3ba0f2ac1f797f98c7ffaa9fb818ea2b5b14c47c20e2dcfd6fa1496`. `/app-worker.js` is 5,076 bytes, SHA-256 `d19127d86b184400dbc191744fa85e164e698e602d0122f5318c397b8e7184ec`, and imports `/pyodide/v314.0.7/full/pyodide.mjs`. `/worker.js` is 3,106 bytes, SHA-256 `7b4b4f0665de2391aa88cc646200479c6ad67914c9807734e63d1b1e7f777899`. `/session.py` is 16,423 bytes, SHA-256 `89ef3aa1b896c71dc3290db0b7a67ecc7c950df729ef0d5e322aea936cd5d444`. `/manifest.json` is 473 bytes, SHA-256 `02c3df162cd99f5e01e08fd869873b130928b7a085e487bd84568f4ebcac4504`, and names `/pyodide/v314.0.7/full/`. The application wheel is 704,843 bytes, SHA-256 `aa91ac53f45153663862e37b24624e708b8cc9e99ac835e5f674f7ce3d03befd`. It contains `calculation_detail.py` and does not contain the removed hosted-pilot modules.

Invalidation `I6499QPIOIWXU33VO56KJB6JVZ` completed for `/*` on `E17B33HD6XO4KP`. The next request for each replaced object was a miss, and a following request was a hit. `/` and `/app` returned the same 164,366 bytes as `workspace.html`. This check compared published bytes. It did not run a calculation in the browser. The library pin, result contract, evidence labels, absolute tolerance `1e-6`, and the 9 November Excel receipt are unchanged.

## 14 December 2026: calculation library revision b26e2b6

The pinned `lic-dsf-2025-08-12` revision is now `b26e2b6c2a50851d9991022620a5ed0b90b3ee99`. That generated package records `excel-grapher` 25.0.1. The package version remains 0.1.0, and the Python 3.13 and `fastpyxl` 1.1.0 requirements are unchanged. This revision updates `pyproject.toml`, `uv.lock`, `src/lic_dsf/engine.py`, `poc/browser/build_wheels.py`, `poc/browser/runtime.py`, and `tests/test_library_defects.py`.

This library revision evaluates dynamic year axes in Python from Stage-1 `first_projection_year` (`Input 1 - Basics!C18`) rather than scraping cached formula year headers from workbook XML, and maps outputs onto the workbook's actual years natively. This supersedes the 17 November 2026 formula-retargeting workaround in `src/lic_dsf/projection_axis.py`, which is removed. Workbook intake still checks the cached year headers on the supported customized-scenario and output sheets.

The library still bakes the template's `CLASSIFICATION_*`, `CPIA_*`, `DATA_GDPUSD_*`, and `DATA_REM_*` constants, so `src/lic_dsf/baked_rows.py` remains in place and is updated from the removed `_snapshot_cells` helper to `_cells_mapping`.

One library defect is unresolved in this revision and is not a product requirement. `lic_dsf_2025_08_12.labels.evaluate_axes` constructs dynamic `INSTRUMENT` axes for seven intermediate `Ext_Debt_Data` series from `Input 4 - External Financing!B11:B17` and raises `SchemaError` when two rows select the same IDA instrument label (such as `IDA - blend` in both B11 and B12, which is valid in Excel). Every consumer of those seven series immediately rekeys back to the static snapshot domain by position, while `internals.py` still reads the workbook's actual `input4_instrument_names` for VLOOKUP formulas. During sampling, `engine._unique_instrument_axes` disambiguates duplicate string labels on `INSTRUMENT` axes only and restores `labels.label_axis` afterward; non-instrument duplicate axes still raise `AxisError`.

On 14 December 2026 on CPython 3.13.5 (Windows AMD64), with the official illustrative workbook (`3a0a0b80c7cbc95ac953f25ecae0b437129d669ceb8aeefb54ab86dc8727ea86`):

- `scripts/verify_official_example.py` passed both the no-change control and lower-growth regression cases against the unchanged `tests/fixtures/official-example-regression.json` (606 checked leaves each, tolerance `1e-6`, `computed_unverified`, 76 of 76 saved-cache probes matched; fresh Excel verification not performed).
- `tests/test_library_defects.py` passed all 6 checks, including dynamic projection year from `Input 1 - Basics!C18` both with and without refreshed header caches, negative growth delta, financing overrides in C21/C23/C24, and scoped duplicate `INSTRUMENT` axis disambiguation.
- `tests/test_shifted_projection.py` passed: the 2025-shifted official workbook matched the 2024 official samples across all 72 chart points at the same offset within `1e-6`.
- `tests/test_shifted_projection_probes.py` passed all 76 probes against the local Excel-recalculated public converter output within `1e-6` (largest absolute numerical difference `1.1368683772161603e-13`).
- `scripts/check_javascript.py` passed all 14 JavaScript suites, and `ruff check src tests scripts` passed.

The calculation identity changes (`engine_revision` `b26e2b6c2a50851d9991022620a5ed0b90b3ee99`, `core_sha256` `1bc3734d14a353ab2a70c23debdec20fc03f6dcb46e889703c6dd5d4a8d57e85`), so saved current-run matches from earlier identities are no longer current. The official-example regression fixture was not rewritten, the locked absolute tolerance remains `1e-6`, `exact_excel` stays `pending`, and the scoped 9 November 2026 Excel receipt is not extended to this revision. The public in-browser application at `https://d3iptw2fvdc3fp.cloudfront.net/` was not republished by this source change.

## 15 December 2026: calculation library revision 64b8e5b

The pinned `lic-dsf-2025-08-12` revision is now `64b8e5baf1397b55c218352850accaff56cb02b7` (`excel-grapher` 25.0.1, deployed from `Teal-Insights/lic-dsf-extraction-pipeline@948ffcf81f11ed514c2612279330ea9f1cd85a85`). The package version remains 0.1.0.

This revision fixes the duplicate `INSTRUMENT` axis defect (`Teal-Insights/lic-dsf-extraction-pipeline#97`) by binding the seven `Ext_Debt_Data` instrument axes as static row-slot maps instead of dynamic labels evaluated from `Input 4 - External Financing!B11:B17`. The temporary `engine._unique_instrument_axes` workaround from 14 December is removed. This revision also expands `input4_instrument_names`, `input4_blend_variant` (accepting `IDA NEW Blend fixed`), and `blend_ida_new_floating_currency`, and promotes `Classification` value rows from constants to `Model` inputs.

Two library limitations remain unresolved and are not product requirements:

- Newly promoted numeric `Classification` inputs (`classification_remittances_reported_values` and `classification_remittances_actual_values`, domain `real_between`) reject literal empty-string cells (`""`, XML string type `s`) with `ValueError: ... has type str; real_between requires int or float`, whereas `None` is accepted. On the local Excel-recalculated public converter workbook, `Classification!CL18` and `Classification!CW18` hold `""`, so `tests/test_shifted_projection_probes.py` fails during `Model.from_workbook`. That test stays failed rather than adding a new workaround or skipping it.
- `CPIA_RECORD_FIELDS`, `CPIA_SCORE_BY_YEAR`, `DATA_GDPUSD_IFS_CODE`, `DATA_GDPUSD_METADATA`, and `DATA_REM_METADATA` remain constants in `lic_dsf_2025_08_12.data`. Without `src/lic_dsf/baked_rows.py`, the four risk-rating and shock sentinels return `#N/A` on a non-template country workbook; `baked_rows.py` therefore stays in place and now skips any symbol that has a `*_DEFAULT` input attribute so it covers only remaining constants. When the empty-string cells above are supplied as `None` alongside `baked_rows.py`, all 76 probes of that converter workbook match Excel within `1e-6` (max absolute difference `1.1368683772161603e-13`) with no `INSTRUMENT` workaround.

On 15 December 2026 on CPython 3.13.5 (Windows AMD64):

- `scripts/verify_official_example.py` passed both control and lower-growth regression cases against the unchanged `tests/fixtures/official-example-regression.json` (606 checked leaves each, tolerance `1e-6`, `computed_unverified`, 76 of 76 saved-cache probes matched; fresh Excel verification not performed).
- `tests/test_library_defects.py` passed all 6 checks, including native evaluation of duplicate `'IDA - blend'` labels on `Input 4` rows B11 and B12 without any workaround.
- `tests/test_shifted_projection.py`, `tests/test_calculation_detail.py`, `tests/test_model_from_workbook.py`, `tests/test_no_excel_grapher.py`, and `tests/test_no_country_name.py` passed.
- `tests/test_shifted_projection_probes.py` failed on `Classification!CL18` empty string (`""`) as noted above.
- `scripts/check_javascript.py` passed all 14 JavaScript suites, and `ruff check src tests scripts` passed.

The calculation identity changes (`engine_revision` `64b8e5baf1397b55c218352850accaff56cb02b7`, `core_sha256` `6fa6a01dce50fea8a31ab8e045e4fdfeca9645f5a5b59063fdd3b0a97c409d5e`), invalidating earlier saved current-run matches. The regression fixture, locked tolerance `1e-6`, `exact_excel: pending` label, and the 9 November Excel receipt scope are unchanged. The public in-browser application was not republished by this source change.

## 16 December 2026: calculation library revision b69de18

The pinned `lic-dsf-2025-08-12` revision is now `b69de184562b7b19317b988e6ddcd7d2dbf78893` (`excel-grapher` 25.0.4, deployed from `Teal-Insights/lic-dsf-extraction-pipeline@04829659d942aec4c8c77b3ad0910fb935a9ad19`). The package version remains 0.1.0, and the Python 3.13 and `fastpyxl` 1.1.0 requirements are unchanged. This revision updates `pyproject.toml`, `uv.lock`, `src/lic_dsf/engine.py`, `poc/browser/build_wheels.py`, `poc/browser/runtime.py`, and `tests/test_library_defects.py`, and removes `src/lic_dsf/baked_rows.py`.

This library revision resolves both limitations recorded on 15 December 2026:

- `lic_dsf_2025_08_12.excel.coerce_input_measure` now coerces literal empty-string cells (`""`) to `None` on numeric dtypes (`float`, `int`, `number`), unless `""` is an explicit enum member, resolving the `Classification!CL18` / `CW18` empty-string failure.
- The remaining country-dependent `CPIA`, `Classification`, `data_REM_FINAL`, and `data_GDPUSD` lookup rows (`cpia_year_headers`, `cpia_ifs_code`, `cpia_score_by_year`, `classification_*_codes`/`_years`, `data_rem_year_headers`, `data_rem_ifs_code`, `data_rem_by_year`, `data_gdpusd_year_headers`, `data_gdpusd_country_code`, `data_gdpusd_by_year`, `data_gdpusd_ifs_code`) are promoted from constants to `Model` inputs. The remaining constants with those prefixes in `lic_dsf_2025_08_12.data` are static headers and non-lookup metadata only. This supersedes the 17 November 2026 baked-row workaround in `src/lic_dsf/baked_rows.py`, which is removed along with its `workbook_rows` call in `src/lic_dsf/engine.py`.

One workbook-geometry mismatch affects the local 16 November 2026 converter output workbook in `tests/test_shifted_projection_probes.py` and is not worked around here:

- Because `data_rem_year_headers` (`data_REM_FINAL!H1:R1`, domain `between 1990..2100`) and `data_rem_by_year` (`data_REM_FINAL!H2:R2`, domain `real_between`) are now validated `Model` inputs matching the 11-year (`2019`–`2029`) IDA21 template geometry, the older 16 November converter workbook—whose `data_REM_FINAL` sheet has only 10 year columns (`2013`–`2022`) with `'Source'` in `R1` and `'DSA (level)'` in `R2`—fails during Stage-1 `Model.from_workbook` with `ValueError: data_rem_year_headers(2029,) has type str; between requires int` (mapped by `calculation_detail.failure_detail` to `ValueError at data_REM_FINAL!R1: ...`). That test stays failed rather than adding a workaround or skipping it. When `data_rem_year_headers` and `data_rem_by_year` are supplied cleanly for that workbook's 10 remittance years plus an empty 11th slot, all 76 probes match Excel within `1e-6` (largest absolute difference `1.1368683772161603e-13`) with no `baked_rows` workaround.

On 16 December 2026 on CPython 3.13.5 (Windows AMD64):

- `scripts/verify_official_example.py` passed both control and lower-growth regression cases against the unchanged `tests/fixtures/official-example-regression.json` (606 checked leaves each, tolerance `1e-6`, `computed_unverified`, 76 of 76 saved-cache probes matched; fresh Excel verification not performed).
- `tests/test_library_defects.py` passed all 8 checks, including empty-string coercion on numeric `Classification` inputs and native evaluation of non-template country `CPIA`/`Classification`/remittance/GDP lookup inputs without `baked_rows`.
- `tests/test_shifted_projection.py`, `tests/test_calculation_detail.py`, `tests/test_model_from_workbook.py`, `tests/test_no_excel_grapher.py`, `tests/test_no_country_name.py`, `tests/test_briefing_pack.py`, and the remaining component suites (aside from sandbox-restricted `os.link` / parent-PID checks) passed.
- `tests/test_shifted_projection_probes.py` failed at `data_REM_FINAL!R1` as noted above.
- `scripts/check_javascript.py` passed all 14 JavaScript suites, and `ruff check src tests scripts` passed.

The calculation identity changes (`engine_revision` `b69de184562b7b19317b988e6ddcd7d2dbf78893`, `core_sha256` `26ffda4be8a042148383fcca7dbe801ea5a2b48722c6fe4d6a5e01ad1b490e93`), invalidating earlier saved current-run matches. The regression fixture, locked tolerance `1e-6`, `exact_excel: pending` label, and the 9 November Excel receipt scope are unchanged. The public in-browser application was not republished by this source change.

## 21 December 2026: replace openpyxl with fastpyxl

`openpyxl==3.1.5` is removed as a dependency, and all workbook reading, writing, and briefing-pack styling now uses the pinned `fastpyxl==1.1.0` package already required by `lic-dsf-2025-08-12` (retaining `et-xmlfile==2.0.0` as `fastpyxl`'s dependency). This updates `pyproject.toml`, `uv.lock`, `poc/browser/build_wheels.py`, `src/lic_dsf/app.py`, `src/lic_dsf/briefing_pack.py`, `src/lic_dsf/engine.py`, `src/lic_dsf/workbooks.py`, `THIRD_PARTY.md`, `docs/it-review.md`, `docs/verification.md`, and the test modules that previously imported or patched `openpyxl`, and adds `tests/test_no_openpyxl.py` to keep `openpyxl` out of source imports and declared dependencies.

`engine_identity()` now records versions for `lic-dsf-2025-08-12`, `fastpyxl`, `numpy`, and `PyYAML` (dropping `openpyxl`). Because both the recorded version map and application source hashes change (`engine_revision` `b69de184562b7b19317b988e6ddcd7d2dbf78893`, `core_sha256` `629c5a1ff8ae955e2d4412948d2cbb4f9e4c68d51a3d3efe0d9697693e2f932e`), saved current-run matches from earlier identities are no longer current.

On 21 December 2026 on CPython 3.13.5 (Windows AMD64), with `openpyxl` uninstalled from `.venv` and `uv pip check` reporting all 17 installed packages compatible:

- `scripts/verify_official_example.py` passed both control and lower-growth regression cases against the unchanged `tests/fixtures/official-example-regression.json` (606 checked leaves each, tolerance `1e-6`, `computed_unverified`, 76 of 76 saved-cache probes matched; fresh Excel verification not performed).
- `tests/test_no_openpyxl.py`, `tests/test_no_excel_grapher.py`, `tests/test_briefing_pack.py`, `tests/test_context_api.py`, `tests/test_workbook_cells.py`, `tests/test_library_defects.py` (8 of 8), `tests/test_shifted_projection.py`, `tests/test_browser_session.py`, `tests/test_context_store.py`, `tests/test_rationale.py`, `tests/test_store.py`, and the remaining component suites (aside from the pre-existing `test_worker_encoding` parent-PID environment check and the documented `data_REM_FINAL!R1` failure in `tests/test_shifted_projection_probes.py` on the older 16 November converter workbook) passed.
- `scripts/check_javascript.py` passed all 14 JavaScript suites, and `ruff check src tests scripts` passed.

The pinned calculation library revision (`b69de184562b7b19317b988e6ddcd7d2dbf78893`), official-example regression fixture, locked absolute tolerance `1e-6`, `exact_excel: pending` label, and scoped 9 November 2026 Excel receipt are unchanged. The public in-browser application at `https://d3iptw2fvdc3fp.cloudfront.net/` was not republished by this source change.

### 22 December 2026: pin fastpyxl 1.1.1 for openpyxl copyright notice

Because `fastpyxl` is an MIT-licensed fork of `openpyxl` and `fastpyxl` 1.1.0 omitted `openpyxl`'s original copyright line in its bundled `LICENCE.rst`, the dependency pin is updated from `fastpyxl==1.1.0` to `fastpyxl==1.1.1` in `pyproject.toml`, `uv.lock`, and `poc/browser/build_wheels.py`. The `fastpyxl` 1.1.1 wheel (`fastpyxl-1.1.1-py3-none-any.whl`, SHA-256 `d37fca457ec6ca5f188ad763d85106758633c9337bdab52d92c5d739f5988775`) restores `Copyright (c) 2010 openpyxl` alongside `Copyright (c) 2024-2026 Promptly Technologies LLC` in `fastpyxl-1.1.1.dist-info/licenses/LICENCE.rst`. `THIRD_PARTY.md` records the `openpyxl` fork and notice restoration, `docs/it-review.md` reflects the 1.1.1 pin, and `tests/test_no_openpyxl.py` adds `test_fastpyxl_retains_openpyxl_copyright_notice` to check installed `fastpyxl` license metadata.

`engine_identity()` now records `fastpyxl` `1.1.1` (`engine_revision` `b69de184562b7b19317b988e6ddcd7d2dbf78893`, `core_sha256` unchanged at `629c5a1ff8ae955e2d4412948d2cbb4f9e4c68d51a3d3efe0d9697693e2f932e`). Because the recorded dependency version map changes, saved current-run matches from `fastpyxl` `1.1.0` are no longer current.

On 22 December 2026 on CPython 3.13.5 (Windows AMD64), after reinstalling `lic-dsf-scenario-tool` with `fastpyxl==1.1.1` and confirming `uv pip check` reports all 17 installed packages compatible:

- `scripts/verify_official_example.py` passed both control and lower-growth regression cases against the unchanged `tests/fixtures/official-example-regression.json` (606 checked leaves each, tolerance `1e-6`, `computed_unverified`, 76 of 76 saved-cache probes matched; fresh Excel verification not performed).
- `tests/test_no_openpyxl.py` (3 of 3, including the `openpyxl` copyright-notice check), `tests/test_library_defects.py` (8 of 8), `tests/test_shifted_projection.py`, `tests/test_briefing_pack.py`, `tests/test_context_api.py`, `tests/test_workbook_cells.py`, and the remaining component suites (aside from sandbox-restricted `os.link` hardlink checks, the local Windows `.venv` parent-PID failure in `test_worker_encoding`, and the documented `data_REM_FINAL!R1` failure in `tests/test_shifted_projection_probes.py` on the older 16 November converter workbook) passed.
- `scripts/check_javascript.py` passed all 14 JavaScript suites, and `ruff check src tests scripts` passed.

The pinned calculation library revision, official-example regression fixture, locked absolute tolerance `1e-6`, `exact_excel: pending` label, and scoped 9 November 2026 Excel receipt are unchanged. The public in-browser application at `https://d3iptw2fvdc3fp.cloudfront.net/` was not republished by this source change.

## 24 December 2026: replace the shifted-projection converter fixture

For [issue #36](https://github.com/Teal-Insights/lic-dsf-scenario-tool/issues/36), use the Excel-recalculated 24 December public converter output in `tests/test_shifted_projection_probes.py`. It replaces the 16 November output for this test only. The default local file and any download must match the [recorded fingerprint](verification.md#shifted-projection-public-converter-output). `DSF_SHIFTED_WORKBOOK` still selects an explicit comparison file. Neither workbook is committed.

The 2026 source exercises the same ten-year remittance layout as the November case. The converter retained those observations and added the 2023 header with no invented value. The November file still fails at `data_REM_FINAL!R1` on `b69de18`. Its first projection year is 2025 rather than 2026, but the two Excel caches agree exactly on all 76 samples by projection offset. The separate 2025 shifted-template test remains in place.

On Windows with CPython 3.13.5, `fastpyxl` 1.1.1 and `lic-dsf-2025-08-12` at `b69de18`, the model matched the replacement's Excel cache on 72 numerical probes (maximum absolute difference `1.1368683772161603e-13`, locked `atol=1e-6`) and four exact text sentinels. No engine change or input workaround was needed. This is saved-cache regression evidence only: `exact_excel` remains `pending`, the 9 November receipt is unchanged and the draft was not finalized.

Local source checks on 24 December:

- The standalone Python suite passed 230 tests, including both shifted-projection tests, with two platform skips (Linux GNU tar and unavailable symbolic links). The run used direct CPython with the virtual environment's packages available to child processes and `DSF_SHIFTED_WORKBOOK` unset.
- The Windows virtual environment launcher still caused `calculation_parent_unavailable` in `test_worker_encoding`. A separate concurrent run hit a schema check in `test_concurrent_initializers_recheck_under_lock`. Both tests passed in the standalone run; neither issue was fixed by this fixture change.
- Both unchanged official-example regression cases passed (606 checks each), as did all 14 JavaScript suites and `ruff check src tests scripts`.

## 29 December 2026: calculation library revision 98e4edb

The pinned `lic-dsf-2025-08-12` revision is now `98e4edbfe5435918f3634a15f4b29de8e402e00d` (`excel-grapher` 25.6.0, deployed from `Teal-Insights/lic-dsf-extraction-pipeline@d6ad1b2d0ac531bccb4ff1c5553ed63dce175b58`). The package version remains 0.1.0, and the Python 3.13 and `fastpyxl==1.1.1` requirements are unchanged. This revision updates `pyproject.toml`, `uv.lock`, `src/lic_dsf/engine.py`, `poc/browser/build_wheels.py`, `poc/browser/runtime.py`, and `tests/test_library_defects.py`.

Within the generated library package, only `lic_dsf_2025_08_12/excel.py` changed from `b69de18`: blank-operand coercion in `compare_scalars`, 15-significant-digit normalization in `ROUND` and `ROUNDDOWN`, shared `AVERAGEIF`/`SUMIF`/`SUMIFS`/`SEARCH` and cached wildcard-regex helpers, and refined stored-error propagation and lazy range handling in `IF`, `IFERROR`, `IFNA`, `ISNA`, `CHOOSE`, `INDEX`, `VLOOKUP`, and `xl_at`. No application workarounds were added or needed.

On 29 December 2026 on CPython 3.13.5 (Windows AMD64) with `fastpyxl` 1.1.1 (`uv pip check` reporting all 17 installed packages compatible):

- `scripts/verify_official_example.py` passed both control and lower-growth regression cases against the unchanged `tests/fixtures/official-example-regression.json` (606 checked leaves each, tolerance `1e-6`, `computed_unverified`, 76 of 76 saved-cache probes matched; fresh Excel verification not performed).
- `tests/test_library_defects.py` passed all 8 checks.
- `tests/test_shifted_projection.py` passed: the 2025-shifted official workbook matched the 2024 official samples across all 72 chart points at the same offset within `1e-6`.
- `tests/test_shifted_projection_probes.py` passed all 76 probes against the 24 December public converter fixture (`2026-12-24_public-repro_converter-output.xlsm`, SHA-256 `477b37618aa240956fdc563bd68fcdeb652d285efdde35a26a20ee1f6987ddf5`) within `1e-6` (largest absolute numerical difference `1.1368683772161603e-13`, all four text sentinels exact).
- `tests/test_briefing_pack.py` and the remaining component suites (aside from the pre-existing sandbox-restricted `os.link` hardlink checks and the Windows `.venv` launcher `calculation_parent_unavailable` failure in `test_worker_encoding`) passed.
- `scripts/check_javascript.py` passed all 14 JavaScript suites, and `ruff check src tests scripts` passed.

The calculation identity changes (`engine_revision` `98e4edbfe5435918f3634a15f4b29de8e402e00d`, clean-build `core_sha256` `c439d5a43c79a545739dd69932ed5b1f78a023027c0e4d190dc661f66f2d26af`), invalidating earlier saved current-run matches. The regression fixture, locked tolerance `1e-6`, `exact_excel: pending` label, and the 9 November Excel receipt scope are unchanged.

## 29 December 2026: publish the merged public application

This publishes `main` at `ccf782c` (`lic-dsf-2025-08-12` at `98e4edbfe5435918f3634a15f4b29de8e402e00d` and `fastpyxl` 1.1.1 without `openpyxl`) to the private S3 origin for `https://d3iptw2fvdc3fp.cloudfront.net/`. The uploaded objects are `runtime.py`, `manifest.json`, `wheels/fastpyxl-1.1.1-py3-none-any.whl`, `wheels/lic_dsf_2025_08_12-0.1.0-py3-none-any.whl`, and `wheels/lic_dsf_scenario_tool-0.1.0a3-py3-none-any.whl`, each with `Cache-Control: no-store`. `workspace.html` (164,461 bytes, SHA-256 `3037ac5497a14ed918956a2584f301c3e9b74c3607496c19e3a08e4a2316babf`), `index.html` (9,505 bytes), `app-worker.js` (5,076 bytes), `worker.js` (3,106 bytes), `browser-bridge.js` (3,280 bytes), `session.py` (16,423 bytes), `wheels/et_xmlfile-2.0.0-py3-none-any.whl` (18,059 bytes), fonts, the checked official template, and the Pyodide 314.0.7 runtime objects already matched the exact bytes on `main` and were left in place. Obsolete `wheels/fastpyxl-1.1.0-py3-none-any.whl` and `wheels/openpyxl-3.1.5-py2.py3-none-any.whl` were deleted from the bucket.

Uploaded object sizes and SHA-256 digests:

- `/runtime.py`: 2,658 bytes, SHA-256 `ec57bb120288105b9e680d23ecdc2f09a619366f6a6e18b73fcd777a8d9bfa1c`
- `/manifest.json`: 422 bytes, SHA-256 `80c677ca9ea1b3f0ed3d2d43acf81733197214d3821c199a0bdf1a6fd11856f7` (lists the four wheels above, `/pyodide/v314.0.7/full/`, and `library_commit` `98e4edbfe5435918f3634a15f4b29de8e402e00d`)
- `/wheels/fastpyxl-1.1.1-py3-none-any.whl`: 293,950 bytes, SHA-256 `d37fca457ec6ca5f188ad763d85106758633c9337bdab52d92c5d739f5988775`
- `/wheels/lic_dsf_2025_08_12-0.1.0-py3-none-any.whl`: 1,829,476 bytes, SHA-256 `57fe25a52324e05f4fea56b03cdaada88a09eed241e942c9c7cea54d682cf22a` (with injected `direct_url.json` commit `98e4edbfe5435918f3634a15f4b29de8e402e00d`)
- `/wheels/lic_dsf_scenario_tool-0.1.0a3-py3-none-any.whl`: 699,494 bytes, SHA-256 `cf56ad8b0d16a65487a0d75c492c756b7920149733ec3406e818ac2bba5857d8` (built cleanly without removed workaround modules `baked_rows.py` or `projection_axis.py`)

Invalidation `IAAEJGJLO7QTY6NHD4BFIAHFCT` completed for `/*` on `E17B33HD6XO4KP`. The next request for `/` and each uploaded object returned `Miss from cloudfront` followed by `Hit from cloudfront` with exact byte-for-byte SHA-256 matches, `/app` returned the same 164,461 bytes as `workspace.html`, and the two deleted wheel paths returned HTTP 403. This check compared published bytes; it did not execute a calculation in a live browser. The result contract, evidence labels, absolute tolerance `1e-6`, and scoped 9 November Excel receipt are unchanged.

## 31 December 2026: calculation library revision b1e5dc3

The pinned `lic-dsf-2025-08-12` revision is now `b1e5dc3f73277e569ffc581526c9167badcf043a` (`excel-grapher` 25.11.2, deployed from `Teal-Insights/lic-dsf-extraction-pipeline@9595a201850cf970670d1beba1f349402dc25c0e`). The package version remains 0.1.0, and the Python 3.13 and `fastpyxl==1.1.1` requirements are unchanged. This revision updates `pyproject.toml`, `uv.lock`, `src/lic_dsf/engine.py`, `poc/browser/build_wheels.py`, `poc/browser/runtime.py`, and `tests/test_library_defects.py`.

Within the generated library package, `lic_dsf_2025_08_12/excel.py` is regenerated from `excel-grapher` 25.11.2 (including `NPV` returning `0.0` over non-numeric ranges, `YEAR`/`MONTH`/`DAY`, Excel custom `TEXT` format parsing, KB 78113 `SUM`/`AVERAGE` zero snapping, approximate lookup error-cell skipping and type isolation, and 15-significant-digit comparisons), `data.py`/`internals.py`/`labels.py`/`model.py` are regenerated, the unused `pv_base_ida_scale_short_name` binding/argument is removed, and the `constants-list-dsa` measure dtype changes from `float` to `string`. No application workarounds were added or needed.

On 31 December 2026 on CPython 3.13.5 (Windows AMD64) with `fastpyxl` 1.1.1 (`uv pip check` reporting all 17 installed packages compatible):

- `scripts/verify_official_example.py` passed both control and lower-growth regression cases against the unchanged `tests/fixtures/official-example-regression.json` (606 checked leaves each, tolerance `1e-6`, `computed_unverified`, 76 of 76 saved-cache probes matched; fresh Excel verification not performed).
- `tests/test_library_defects.py` passed all 8 checks.
- `tests/test_shifted_projection.py` passed: the 2025-shifted official workbook matched the 2024 official samples across all 72 chart points at the same offset within `1e-6`.
- `tests/test_shifted_projection_probes.py` passed all 76 probes against the 24 December public converter fixture (`2026-12-24_public-repro_converter-output.xlsm`, SHA-256 `477b37618aa240956fdc563bd68fcdeb652d285efdde35a26a20ee1f6987ddf5`) within `1e-6` (largest absolute numerical difference `1.1368683772161603e-13`, all four text sentinels exact).
- `tests/test_briefing_pack.py` (9 of 9) and the remaining component suites (aside from the pre-existing sandbox-restricted `os.link` hardlink checks) passed.
- `scripts/check_javascript.py` passed all 14 JavaScript suites, and `ruff check src tests scripts` passed.

The calculation identity changes (`engine_revision` `b1e5dc3f73277e569ffc581526c9167badcf043a`, `core_sha256` `4efce1ce7453c459c332b830b6ddd9ad096eaf307c72a886b2dd3b3fe891441f`), invalidating earlier saved current-run matches. The regression fixture, locked tolerance `1e-6`, `exact_excel: pending` label, and the 9 November Excel receipt scope are unchanged. The public in-browser application at `https://d3iptw2fvdc3fp.cloudfront.net/` was not republished by this source change.

## 31 December 2026: workbook saved-cache provenance

For [issue #42](https://github.com/Teal-Insights/lic-dsf-scenario-tool/issues/42), workbook intake inspects `docProps/app.xml` (`<Application>`) and `xl/workbook.xml` (`<calcPr fullCalcOnLoad="...">`) to classify the provenance of the workbook's saved cached values into a closed enum (`excel`, `dsa_converter_excel_grapher`, `full_calc_on_load_pending`, or `unknown`) without echoing arbitrary `<Application>` strings or relying on `docProps/custom.xml` (`DSALabel`). When an analyst opens, recalculates, and saves a `DSA-converter` workbook in Desktop Microsoft Excel, Excel overwrites `<Application>` to `Microsoft Excel` and clears `fullCalcOnLoad="1"` while `DSALabel` persists, so the provenance notice clears automatically.

Intake remains non-blocking so analysts can continue exploratory browser-only workflows without Excel. Non-Excel cache provenance adds a structured warning (`saved_cache_from_excel_grapher`, `saved_cache_full_calc_on_load`, or `saved_cache_writer_unverified`), records `saved_cache_source` (plus known `saved_cache_writer` and `saved_cache_full_calc_on_load`) in intake and calculation `evidence` while preserving `saved_cache: "matched"` for `comparison-v3` compatibility, and leaves Excel-saved workbooks (including the official illustrative template with `Microsoft Excel Online` and no `fullCalcOnLoad`) with the unchanged ten-key calculation `evidence` object and existing warnings.

Non-Excel saved-cache provenance is surfaced across the desktop/in-browser five-step UI (Step 2 notice, saved-baseline caption, Step 3 calculation status, Step 4 comparison evidence, and Step 5 chart status), the smaller in-browser calculation page (`poc/browser/index.html` and `poc/browser/runtime.py`), chart headers and footnotes (`verification_note`), PDF/Excel/text reading guides (`comparison_orientation`), CSV/Excel tables, `data-and-assumptions.json`, and `manifest.json`, advising analysts to open, recalculate, and save the workbook in Desktop Microsoft Excel before relying on results where certifiable correctness is required.

On 31 December 2026 on CPython 3.13.5 (Windows AMD64) with `fastpyxl` 1.1.1 and `lic-dsf-2025-08-12` at `b1e5dc3f73277e569ffc581526c9167badcf043a`:

- `scripts/verify_official_example.py` passed both control and lower-growth regression cases against the unchanged `tests/fixtures/official-example-regression.json` (606 checked leaves each, tolerance `1e-6`, `computed_unverified`, 76 of 76 saved-cache probes matched; fresh Excel verification not performed).
- `tests/test_cache_provenance.py` passed all 14 checks (archive detection across `Teal Insights DSA converter`, `fullCalcOnLoad`, `Microsoft Excel`/`Microsoft Excel Online`/`Microsoft Macintosh Excel` with persistent `DSALabel`, unknown-writer privacy check, calculation evidence, `comparison-v3` closed writer enum, conditional `fullCalcOnLoad` export orientation, chart/PDF/packet rendering with max-length headings and labels, browser `inspect_upload`, and an official-template metadata roundtrip).
- `tests/test_shifted_projection.py`, `tests/test_shifted_projection_probes.py` (76 of 76 probes on the 24 December converter fixture), `tests/test_library_defects.py`, `tests/test_charts.py`, `tests/test_briefing_pack.py`, and the remaining component suites (aside from the pre-existing Windows sandbox `os.link` hardlink errors and the Windows `.venv` launcher `calculation_parent_unavailable` failure in `test_worker_encoding`) passed.
- `scripts/check_javascript.py` passed all 15 JavaScript suites (including `tests/cache_provenance.js`), and `ruff check src tests scripts` passed.

The calculation identity changes (`engine_revision` `b1e5dc3f73277e569ffc581526c9167badcf043a`, `core_sha256` `a136641efcd6a10e0637624551e8048c5ff7df4c8291beb59e7bdec2be744c75`), invalidating earlier saved current-run matches. The regression fixture, locked tolerance `1e-6`, `exact_excel: pending` label, and scoped 9 November Excel receipt are unchanged. The public in-browser application at `https://d3iptw2fvdc3fp.cloudfront.net/` was not republished by this source change.
