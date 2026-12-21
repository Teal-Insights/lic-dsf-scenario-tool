# Information for IT departments

The LIC-DSF Scenario Analysis Tool is an MIT-licensed local application for comparing alternative macroeconomic and financing assumptions in a supported debt-sustainability workbook. It saves scenarios and produces charts, reports and underlying data. It does not use AI inference or send workbooks to a hosted calculator.

**Version scope: `0.1.0a3`.** At package assembly, Windows-side signature confirmation, Windows execution and a complete desktop walkthrough were unverified; the Mac package remains the alpha.2 build, whose downloaded approval was also unverified. The [release evidence](release-notes-0.1.0a3.md#release-evidence) explains how to check later results for the exact archive. This is information for an institution's assessment, not a security certification or a claim of universal policy compliance. Consult the release's asset fingerprints and evidence before evaluating a download. Source checks, package inspection and actual desktop execution are distinct evidence; the limitations below remain relevant.

For this version, forward this page or use your browser's print-to-PDF function. The Windows package also carries **IT-NOTE.txt**, a one-page summary of what is signed, how to check it and how to allow the tool under application control. See the [release notes](release-notes-0.1.0a3.md) for package scope and evidence limits. The two-page PDF attached to alpha.1 describes that earlier release; it is not the IT summary for this version.

## At a glance

| Question | Answer |
| --- | --- |
| Publisher and source | Teal Insights; Windows code-signing identity TEAL EMERY INC.; [public source repository](https://github.com/Teal-Insights/lic-dsf-scenario-tool) |
| Intended environment | A trusted single-user desktop for the installed application. No public proxy, shared server or untrusted concurrent local users/processes for that local service. |
| Public in-browser application | [https://d3iptw2fvdc3fp.cloudfront.net/](https://d3iptw2fvdc3fp.cloudfront.net/). Calculation runs in the visitor's browser. CloudFront serves the page, scripts, wheels, fonts, the pinned Pyodide runtime, and the checked official template from a private S3 bucket. |
| Runtime | Bundled CPython and pinned dependencies; the interface opens in the default browser. No Python or Excel installation is needed for desktop-package calculations. |
| Privileges | Extraction and execution under the user's account; no administrator installer, system service or scheduled task is part of the package. Institutional application controls may still restrict execution. |
| Local listener | HTTP on `127.0.0.1`, an operating-system-selected port. The launcher prints/opens the address. |
| Signing | Windows: only `Start LIC-DSF.exe` is Authenticode-signed, by TEAL EMERY INC. through Microsoft's Artifact Signing service, with an RFC 3161 timestamp. The bundled runtime files keep their upstream bytes: some carry Python Software Foundation or Microsoft signatures and the rest are unsigned. The alpha.2 Mac wrapper is unsigned and unnotarized. No universal SmartScreen or Gatekeeper acceptance claim; a new publisher identity has no SmartScreen reputation at first. |
| Updates and support | Manual release replacement, best-effort support, no guaranteed response time or automatic updater. |

The [installation guide](installation.md) gives extraction, startup, stopping and removal instructions. Technical users can inspect or install the [source](source-installation.md). This page is designed to be forwarded directly; IT consultation is not an extra application onboarding step for every user.

[Local calculation for ministries and IT](browser-local-calculation.md) is the forwardable note on workbook confidentiality for the browser-based calculator. It separates that claim from the question of whether software at a public address can change after review. It also states what a Privacy Policy and Terms of Service must cover before production use. It does not replace the package, signing, or network statements on this page, and it does not select a delivery architecture.

## Data flow and storage

![A workbook is copied into a local workspace. A local browser talks to the application, which runs a bounded calculation worker and creates local exports. The analyst separately reviews and chooses whether to share them.](../assets/local-data-flow.svg)

The diagram shows the local analytical workflow. A separate, user-triggered input route downloads the fixed official example from the World Bank over HTTPS and verifies its exact size and fingerprint before retaining a local copy. The publisher receives ordinary connection metadata; no analytical workbook, scenario inputs, results or notes are included in that request. A verified cached copy is reused without a new publisher download. See the network table below for this boundary and the limits of its test evidence.

The selected original workbook is preserved. The app stores a separate copy, saved assumptions, revisions, private journals, calculation requests/results and worker logs in the workspace. Browser-only unsaved edits can be lost. Exported files go to the browser's download location or a location the user chooses.

| Platform | Application data location |
| --- | --- |
| Windows | `%LOCALAPPDATA%\Teal Insights\LIC-DSF Scenario Tool\workspace` |
| Mac | `~/Library/Application Support/Teal Insights/LIC-DSF Scenario Tool/workspace` |

Adjacent cache directories hold plotting/runtime caches; a calculation lock coordinates work. The application provides no workspace encryption, remote wipe or secure erasure. Operating-system permissions, disk encryption, backups, cloud-folder sync and endpoint controls remain relevant. A folder labelled local may still be synced or backed up by other software.

Briefing packets deliberately contain numerical assumptions, results, selected labels and shared explanations. They exclude the original workbook, private journals and internal workspace names. A user can nevertheless type confidential information into a shared explanation. Review before sending. A scenario file contains reusable inputs for the exact same workbook; a private backup contains substantially more data. See [privacy and recovery](privacy-recovery.md).

## Processes and local access

The Mac app opens Terminal and starts its bundled interpreter; the Windows command launcher starts its bundled interpreter in a command window. The Python application serves the browser interface and starts one bounded calculation worker. Worker requests, results and errors use explicit UTF-8 encoding. The worker has a parent/lifetime guard and a calculation deadline capped at ten minutes.

The service binds to loopback and checks Host, request Origin and a per-run token. It sends no-store, content-security and anti-framing headers. These protect parts of the browser-request boundary. **They do not authenticate operating-system users.** Any process that can reach the computer's loopback service can obtain the boot token and call its APIs, including a process under another local account. Do not use this alpha on a shared host with untrusted concurrent local users or processes.

The app's workspace is separate from the software bundle. Before starting, the launcher runs `start_local.py`, which checks every package file against `FILE-MANIFEST.json` and checks the calculation identity. These checks detect damaged or incomplete copies; they are not proof against tampering, because `FILE-MANIFEST.json` and `start_local.py` are not signed. To anchor them, first confirm the ZIP's SHA-256 against the release page (or that the SHA-256 of `FILE-MANIFEST.json` equals `inner_file_manifest_sha256` in the published release manifest).

## Workbook handling

The supported file is an `.xlsx` or `.xlsm` ZIP package. Browser uploads are limited to 25 MiB. The lower-level intake independently checks the compressed size (32 MiB), expanded size (256 MiB), member size (64 MiB), member count (4,000), compression ratio and member paths. It refuses encrypted entries and links. Declaration-aware XML parsing rejects DTDs and entities across encodings and part names before downstream workbook reading.

Workbook intake does not execute VBA or refresh external workbook links. Calculation uses the pinned generated library for the supported template geometry, not every Excel feature. Original files and numerical evidence remain distinct. See [methods](methodology.md), [input contracts](workbooks-inputs-outputs.md) and [verification](verification.md).

## Network behavior and dependencies

Alpha.2 adds the one-click example route. Its verified cache supports reuse without another publisher download; the three teaching-case definitions are bundled locally. Alpha.2 requires its own source and package checks. Representative offline analysis and observation of connected outbound traffic remain separate evidence work. The table describes the application's behavior, not a completed network audit. Cached workbooks remain outside the application archive.

| Activity | Network use and boundary |
| --- | --- |
| Get the desktop package | Browser connects to GitHub and its release-asset delivery infrastructure. |
| Get the reference workbook | On the built-in example action, the local app downloads the pinned HTTPS World Bank file, checks its identity and caches it. No private workbook or scenario inputs are sent. The publisher sees ordinary connection information, such as IP address. The workbook is not bundled. Older builds use the browser download route. |
| Install from source | Python tooling fetches the pinned calculation library from GitHub and dependencies from package repositories. The desktop ZIP avoids this installation step. |
| Use the local interface | Browser connects to loopback. Interface fonts and chart resources are bundled. |
| Use the public in-browser application | The browser loads the page from CloudFront over HTTPS. The first visit also downloads the pinned Python runtime from this site. Application routes stay in the browser. The official-example action reads the checked template stored with the site. Saved work remains in the browser profile for that hostname. CloudFront reads a private S3 bucket. Application responses carry `Cache-Control: no-store` and CloudFront keeps them for at least one day. The versioned runtime allows the browser to keep it for one year. |
| Calculate and export | Local Python processing for the desktop application, and in-browser processing for the public address. No hosted calculation API or telemetry service is required by the application. |
| Follow help links or send feedback | The user deliberately opens external documentation/GitHub/World Bank/IMF links or an email application. |

These statements describe the application and intended workflow. Browser extensions, operating-system services, cloud sync and endpoint software have their own network behavior. Representative offline analysis and observation of connected outbound attempts, including errors and diagnostics, remain distinct acceptance evidence. Do not interpret the table as an unconditional no-egress guarantee.

A 13 September 2026 `pip-audit` 2.10.1 query of the PyPI vulnerability service reported no known vulnerabilities for the 22 pinned Python dependency versions inspected across the two package runtimes. It queried public names and versions, not workbook contents. That finding is time-limited and does not cover all bundled native libraries, unknown vulnerabilities, the correctness of a pinned source revision or the application itself. It also does not cover the generated library `lic-dsf-2025-08-12` or the `fastpyxl` 1.1.0 pin adopted with that library (`openpyxl` was subsequently removed in favor of `fastpyxl` 1.1.0); no new audit was run for these dependency changes. Inspect the [machine-readable advisory lookup](dependency-audit.json). Dependency/license inventories and exact package integrity remain separate checks.

## What has and has not been tested

A prior application build completed a Windows Server 2022 x64, Administrator-account pilot with Python 3.13.15 and no Excel. It exercised startup, workbook upload, two calculations, both chart views, packet download, scenario re-import and restart. Its 1,212 comparison fields agreed with a Mac reference within the fixed `1e-6` tolerance. This is not final-alpha, ordinary-user or managed Windows 11 laptop acceptance.

The Mac packaging work uses Apple Silicon and a fresh relocatable CPython 3.11.16 runtime. Its selected NumPy dependency requires macOS 14 or later. Intel Mac and older macOS coverage are not claimed. Final downloaded/quarantined Finder launch is a separate check from a local terminal calculation. Source installation now requires Python 3.13 because the generated library requires it. The earlier Mac 3.11 package and the Windows Server 2022 pilot were not rebuilt or rerun against this library.

The alpha.2 source checks and their limits are listed in [verification](verification.md). Rebuilt artifacts require independent review. Desktop launch checks were unverified at package assembly; later results must identify the tested archive. Earlier locale and XML intake regressions reproduced failures before their fixes. This is bounded testing, not penetration testing, WCAG certification, formal DPG recognition or independent fresh Excel verification. [Platform status](accessibility-platforms.md) records historical evidence separately.

## Updates, removal and reporting

Stop the application with Control-C, make a private backup and review release notes before updating. Extract the new package separately; do not mix files or run two versions against the same workspace. The package installs no background service or automatic updater. Removing the app leaves analytical data intact; deliberate data removal and backups need separate attention.

Use [private vulnerability reporting](../SECURITY.md) for suspected security problems. Teal Insights owns triage on a best-effort basis without a guaranteed response time. Do not put private workbooks, logs, credentials or exploit details into public issues. General feedback goes to [lte@tealinsights.com](mailto:lte@tealinsights.com).

If institutional controls block execution, use the approved review or software-distribution process. We do not ask users to disable endpoint protection, remove quarantine or bypass organisational controls.
