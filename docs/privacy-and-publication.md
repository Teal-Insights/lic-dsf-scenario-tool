# Privacy and publication boundary

The public software repository and users' analytical work are separate. Completed workbooks, analyst names and notes, saved collections, calculation caches, exports, logs and screenshots are local working material unless their owner deliberately reviews and shares a copy.

Do not attach workbooks or analytical records to public issues. A diagnostic should reveal only the minimum technical information needed, after review. A failed calculation in the local or in-browser workspace can show the engine message and worksheet cell on screen and in that job's local `error.json`. The text can include a value from the workbook. Review it before sharing. It is not included in a briefing export. A private full-workspace backup and a shareable chart/data export have different content. Backups include workbooks and private saved records; this preview has no internal-export button. Follow the [backup and recovery instructions](privacy-recovery.md). Neither a backup nor a shareable export makes economic data anonymous by itself.

Public releases are assembled from an explicit reviewed inventory, not a recursive copy of a working directory. File contents, names, symlinks, binary/embedded material, generated distributions and Git history must be checked. A deletion from the current tree does not remove historical disclosure. `.gitignore` is useful housekeeping but is not a publication security boundary.

Public admission requires known provenance, an appropriate rights basis, and review of the exact content being published. The release check must reject unknown or changed files and unexpected destinations. Changed content invalidates an earlier review. A public source link is not automatically a redistribution license for its downloaded asset.

Application code is MIT licensed. Required external template, dependency and font rights must be inventoried independently. Use the official template source record; do not silently substitute an unrelated workbook or a maintainer's edited copy.

## Shared content and release evidence

Deliberately shared driver explanations accompany comparison-v3 JSON and PDF annexes. Charts include shared labels and a workbook reference. An analyst can enter personal or confidential information in these fields. Field selection prevents automatic sharing of private journals; it cannot determine whether all remaining content is safe to disclose. Review the actual output.

The [release-control procedure](release-controls.md) distinguishes source admission, Git history, packaged files, local hooks and proposed hosted enforcement. Every materially changed source/documentation/package candidate needs fresh exact review. Reusing a version number, old approval or filename is insufficient.

The local preview has no public feed or automated content moderation. Project maintainers still need reporting and removal arrangements for public contributor/support surfaces. Any future hosted content feature must define operator responsibilities, retention and safe handling before launch. See the [DPG evidence register](dpg-evidence.md) and [security policy](../SECURITY.md).

The public in-browser application at `https://d3iptw2fvdc3fp.cloudfront.net/` serves the application files, the pinned Pyodide 314.0.7 runtime, and the checked official template from a private S3 bucket. Analyst workbooks, scenarios and notes remain in the visitor's browser profile for that address. Publishing the address does not publish a visitor's workbook. The template object and the Pyodide runtime are not part of the source repository. The runtime is Mozilla Public License 2.0, and its archive is recorded in the [decision record](decisions.md).

## Ministry-facing legal notices

Before production use, a ministry-facing page must link a Privacy Policy and Terms of Service on the same origin or an agreed institutional host. [Local calculation for ministries and IT](browser-local-calculation.md) lists what those documents must cover, who drafts and reviews them, and where the canonical URLs will be recorded. The legal text is not in this repository until a counsel-approved copy is linked from the drafting task. This requirement does not select a delivery architecture and is not a security certification.
