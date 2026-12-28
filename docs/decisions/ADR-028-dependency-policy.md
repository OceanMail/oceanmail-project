# ADR-028 — Dependency and third-party code policy

Status: **ACCEPTED** 2026-12-11 (owner answer Q39, 17:45Z, relayed by Primary on squad-ops #2, comment 7629348512; text in [`docs/history/squad-ops-record.md`](../history/squad-ops-record.md) R4). Proposed 2026-12-11.
Date: 2026-12-11
Related: owner task of 2026-12-11 06:20Z, given to the drafter on squad-ops #24 (a private operations repository, now retired; comments 7612017328 and 7612019118, text in [`docs/history/squad-ops-record.md`](../history/squad-ops-record.md) R5); [`LICENSING.md`](../../LICENSING.md); [patent register](../research/patent-risk-and-design-around-register.md); [oceanmail-research #13](https://github.com/OceanMail/oceanmail-research/issues/13) (HERMES broadcast and compression brief); project issue [#97](https://github.com/OceanMail/oceanmail-project/issues/97) (RaptorQ review trigger).
Builds on: ADR-002 (HERMES/Mercury upstream-first), ADR-012 (Linux, Windows and macOS gate), ADR-014 (OCP on Mercury ARQ), ADR-020 (Rust OCP crate in Station), ADR-022 (sealed-object cryptography).

## Context

OceanMail code is AGPL-3.0-only (`LICENSING.md`). Station and Server are Rust workspaces with committed `Cargo.lock` files; Desktop is a Thunderbird MailExtension with a committed `package-lock.json`. Until now there has been no written rule for which third-party code may come in, how it is pinned, how it is screened for patents, or who approves it. Three things make that gap matter now:

- OCP 0.3 broadcast and compression (research #13) put codec and FEC choices on the table, and RaptorQ already carries a patent review trigger (#97).
- The HERMES broadcast and compression code was reviewed for reuse (research #13 §1) and found unsuitable in several parts, but nothing stops a later change from pulling it in.
- Many agents add dependencies in parallel. Approval has to be explicit and checkable by CI rather than remembered.

This ADR sets that policy. It covers every OceanMail repository that ships code: Station, Server, Desktop, and Infrastructure where it builds software.

## Decision (proposed)

### 1. Licences

Only licences compatible with AGPL-3.0-only are accepted. The allowed set, by SPDX identifier:

| Group | Allowed |
|---|---|
| Permissive | `MIT`, `MIT-0`, `Apache-2.0` (also `WITH LLVM-exception`), `BSD-2-Clause`, `BSD-3-Clause`, `ISC`, `Zlib`, `Unicode-3.0`, `CDLA-Permissive-2.0` (the last two added by the owner, Q39) |
| File-level copyleft | `MPL-2.0`, unless marked "Incompatible With Secondary Licenses". MPL-covered files stay under MPL-2.0; changes to those files are published under it. |
| GPL family | `AGPL-3.0-only`, `AGPL-3.0-or-later`, `GPL-3.0-only`, `GPL-3.0-or-later`, `GPL-2.0-or-later`, `LGPL-2.1-only`, `LGPL-2.1-or-later`, `LGPL-3.0-only`, `LGPL-3.0-or-later` |

A dual-licensed package is accepted when at least one of its options is in this set (for example `MIT OR Apache-2.0`).

**Everything else is refused by default.** That includes `GPL-2.0-only` and `LGPL-2.0-only` (not compatible with GPLv3/AGPLv3), the original OpenSSL/SSLeay licence, source-available licences (for example BUSL, SSPL, Commons Clause), non-commercial licences, and code with no licence at all. A package not in the set needs an owner exception under rule 7, recorded by name and version in the `cargo-deny` config (appendix A) or the repository's equivalent list.

A licence being compatible does not clear patents (rule 3) and does not clear separate binary redistribution duties (`LICENSING.md`).

### 2. Pinning

- **Exact versions.** Direct dependencies are declared at an exact version: `=x.y.z` in `Cargo.toml`, and no `^` or `~` in `package.json`.
- **Lockfiles committed.** `Cargo.lock` and `package-lock.json` are committed in every repository that ships code, libraries included. CI builds with `--locked` (Cargo) or `npm ci` (npm), so a build never resolves new versions.
- **Git dependencies** name a full 40-character commit SHA (`rev = "<sha>"`). A branch or tag is not enough.
- **GitHub Actions** are pinned to a full commit SHA, with the release tag in a trailing comment (`uses: actions/checkout@<sha> # v7.0.1`).
- **Toolchains** stay pinned in `rust-toolchain.toml` (already the case in Station and Server).

Upgrades are ordinary PRs that change the pin and the lockfile together, and they pass the same checks.

### 3. Patent screening for codec, crypto and FEC

A new dependency, or new OceanMail code, that implements a **codec** (compression, audio or image), **cryptography**, or **forward error correction / erasure coding** needs a written patent check before it is adopted. The check:

1. names the exact algorithm, standard and variant that would ship, and the component that implements it;
2. lists known patents and standards-body IPR declarations, with holders, expiry dates and licence terms, each with a source link;
3. states the outcome: **clear**, **expired**, **encumbered** or **unclear**, with the reasoning; and
4. is recorded in the [patent register](../research/patent-risk-and-design-around-register.md), and linked from the PR that adds the dependency.

Only **clear** or **expired** may be adopted without the owner. **Unclear** and **encumbered** go to the owner, who may also ask for counsel. The check is research, not legal advice, and a copyright licence is never treated as a patent clearance.

Algorithms already decided by an accepted ADR (for example ADR-022's X25519, Ed25519, HKDF-SHA256 and ChaCha20-Poly1305) are covered by that ADR; a new library implementing them still goes through rules 1, 5 and 7.

**Worked example: RaptorQ.** The register's RaptorQ entry (#97) is the model for this rule:

- *Variant named:* the HERMES broadcast wire format, a RaptorQ (RFC 6330) fountain carousel with an 8-byte OTI, 3-byte tag and 16-bit ESI, i.e. not a full RFC 6330 implementation (research #13 §2).
- *Declarations listed with sources:* Qualcomm IETF IPR declaration [#2554](https://datatracker.ietf.org/ipr/2554/) (updating #1958): non-assertion only for non-wireless devices that fully implement the RFC, reciprocal, licensing terms for wireless wide-area use.
- *Outcome:* **unclear** (HF radio may fit neither branch, and the variant is a partial implementation), so the register says "needs owner/counsel review" and bars RaptorQ, the HERMES fountain format and RaptorQ crates from Station and OCP code until it is resolved.
- *Alternatives screened before adoption:* the owner asked on 2026-12-11 for research into RaptorQ replacements (RFC 5053 Raptor, LT, Online codes, Reed-Solomon erasure, LDPC-Staircase/Triangle per RFC 5170, RLNC, Wirehair and others), split into patents and licences, technical fit for HF, and OCP/Mercury integration. Those notes are in progress; whichever code is chosen enters through this rule with its own register entry.

### 4. HERMES ban list

The following HERMES components are **never reused** in OceanMail code, by linking, vendoring, embedding or shelling out:

| Component | Why (research #13 §1) |
|---|---|
| hermes-broadcast `broadcast_daemon` | Linux-only (inotify, `-march=x86-64-v2`), fails ADR-012; its file-spool interface has no place for OCP evidence, bands, announcements or signature checks; its vendored nanorq tree lacks its MIT licence file. |
| Mercury `bcast_aead` | One network-wide group key: anyone holding it can forge objects, so it proves neither sender nor recipient (conflicts with ADR-009 and ADR-022). |
| hermes-net `uuxcomp` | Bound to Postfix, UUCP and NNCP spools with no library interface; lossy media transcoding changes what the user sent; header stripping drops DKIM and Authentication-Results. Already removed from Station on 2026-12-08. |

Where OceanMail needs to interoperate with a HERMES wire format, the format is **reimplemented in Rust** from its specification and checked byte for byte against the upstream tools in S0. The HERMES code may still be run unmodified as a **test comparator** in S0 and CI, never shipped.

The **Mercury broadcast port** (`datalink_broadcast/`, KISS over TCP, default port 8100) is reused **unmodified**, as part of the pinned Mercury build (ADR-002, ADR-014). OceanMail talks to it over its TCP interface and does not patch, fork or vendor it.

### 5. Supply chain checks

`cargo-deny` runs as a **required CI check** on every PR and on the default branch in **Station** and **Server**, and in **Desktop** once it has Rust code, with four checks:

- **licenses:** the allowed set of rule 1, plus owner exceptions by crate;
- **advisories:** the RustSec advisory database; known vulnerabilities and yanked crates fail the check; an ignored advisory needs a reason and an approver in the config;
- **bans:** wildcard version requirements fail; crates banned by this ADR or later rulings are listed by name;
- **sources:** only the crates.io index is allowed; any other registry or git source must be added by name with a pinned SHA (rule 2).

The shared configuration is appendix A. Each repository keeps a copy as `deny.toml` at its workspace root; local additions are allowed only in `exceptions`, `ignore`, `deny` and `allow-git`, each with a comment naming the approver.

Desktop has no Cargo workspace today. The check becomes required there in the PR that adds the first `Cargo.toml`. Until then, see "Open points".

### 6. Vendoring

Vendoring (copying third-party source into an OceanMail repository) is a last resort, used only when the code cannot be taken as a pinned dependency, for example when there is no package, or a needed fix is not yet released upstream. When it happens:

- the import is recorded with its **upstream URL**, **full commit SHA** and **SPDX licence**;
- the unmodified upstream code lands in **its own commit**, and any OceanMail change to it follows in separate commits, so the diff against upstream stays visible;
- the upstream licence and copyright files are kept with the code; and
- the repository's **`THIRD_PARTY`** file at the root gains an entry: name, upstream URL, SHA, licence, path in the repository, and the reason for vendoring.

Rules 1, 3 and 7 apply to vendored code exactly as to a dependency. Vendored code with a missing licence file (as with hermes-broadcast's nanorq tree) is not imported until the notice is restored.

### 7. Approval

| Change | Who approves |
|---|---|
| A new **direct** dependency, or a vendored import | The **ship captain**, plus a **clean pool review** that names the licence (rule 1) and the patent result (rule 3, or "not codec/crypto/FEC") |
| Anything new to **crypto, FEC, codec or network** code (a new dependency or a new algorithm) | As above, then **Primary** |
| A **licence exception** (any licence outside rule 1) | The **owner** |
| A patent outcome of **unclear** or **encumbered** | The **owner** |

Version upgrades of an existing dependency need only the normal review, unless they change its licence, or a transitive change adds a crate that fails `cargo-deny`. New transitive dependencies are covered by the `cargo-deny` check rather than by a separate approval.

### 8. Open-source preference

When options are evaluated (in an ADR, a brief, or a PR that picks a dependency, tool or service), **open-source software with an OSI-approved licence and a public repository gets explicit extra weight** over proprietary, closed or source-available options. A closed option is chosen only when no open option meets the requirement, and the ADR or PR records that reason.

## Consequences

- Station, Server and Desktop each need a follow-up PR: add `deny.toml` and the required `cargo-deny` job (Desktop when it gains Rust code), and move direct dependencies to exact versions. The drafter's run (appendix A) showed that only `Unicode-3.0` and `CDLA-Permissive-2.0` crates failed; the owner added both to rule 1 (Q39), and the appendix allow list now includes them. The follow-up PRs re-run `cargo-deny` against current `main`.
- GitHub Actions are already pinned to SHAs in Station, Server and Desktop; Station has some pins without a tag comment, which the follow-up adds.
- RaptorQ, the HERMES fountain format and RaptorQ crates stay out of OCP until the register entry changes (rule 3 adds nothing new there; it makes the existing practice the rule).
- HERMES `broadcast_daemon`, `bcast_aead` and `uuxcomp` can no longer be proposed for reuse; OCP 0.3 reimplements any needed format in Rust.
- Pool reviews of a PR that adds a dependency must state the licence and patent result, or the review is not clean.

## Open points (listed, not decided)

- **Desktop npm dependencies.** Rule 5 names `cargo-deny`, which covers only Rust. Desktop's dependencies today are npm packages (`web-ext`, dev only). Whether Desktop gets an equivalent npm licence and advisory check now, and which tool, is open.
- **Infrastructure and container images.** Pinning of base images by digest and of system packages is not covered here.
- **Decided (owner, Q39, 2026-12-11 17:45Z): `Unicode-3.0` and `CDLA-Permissive-2.0`** are added to the allowed set in rule 1 (option (a)). They were the only licences Station and Server dependencies failed on (appendix A).
- **Existing dependencies.** Whether the follow-up PRs must also bring every existing transitive licence into rule 1 before the check becomes required, or start with owner exceptions for what fails, is for the owner.

## Appendix A — `cargo-deny` configuration

Tested by the drafter with cargo-deny 0.22.3 on 2026-12-11 against Station `main` (`5e022eb`) and Server `main` (`272b3f2`), with `exceptions` empty. In both, **advisories, bans and sources pass**; **licenses failed** only on two permissive licences then outside rule 1's set, which the owner has since allowed (Q39) and the `allow` list below includes:

- `Unicode-3.0`: Station `unicode-ident`; Server `unicode-ident`, `unicode-normalization`, `unicode-properties` and the ICU4X crates pulled in through `sqlx` (`icu_*`, `litemap`, `potential_utf`, `tinystr`, `writeable`, `yoke`, `yoke-derive`, `zerofrom`, `zerofrom-derive`, `zerotrie`, `zerovec`, `zerovec-derive`).
- `CDLA-Permissive-2.0`: Server `webpki-roots` (the Mozilla root certificate data).

Both are permissive and OSI-approved. They need an owner decision (see "Open points") before the check can be required. `aws-lc-rs` and `aws-lc-sys` pass: their current licence expressions no longer include the OpenSSL licence.

```toml
# ADR-028 appendix A: cargo-deny configuration for OceanMail Rust workspaces.
# Copy to deny.toml at the workspace root. Changes to [licenses] allow or
# exceptions need the owner (ADR-028 rule 7); other changes need Primary.

[graph]
all-features = true

[advisories]
version = 2
db-urls = ["https://github.com/rustsec/advisory-db"]
yanked = "deny"
ignore = [
    # Each entry: { id = "RUSTSEC-YYYY-NNNN", reason = "<why, who approved, issue>" }
]

[licenses]
version = 2
confidence-threshold = 0.93
unused-allowed-license = "allow"
allow = [
    "AGPL-3.0-only",
    "AGPL-3.0-or-later",
    "GPL-2.0-or-later",
    "GPL-3.0-only",
    "GPL-3.0-or-later",
    "LGPL-2.1-only",
    "LGPL-2.1-or-later",
    "LGPL-3.0-only",
    "LGPL-3.0-or-later",
    "MIT",
    "MIT-0",
    "Apache-2.0",
    "Apache-2.0 WITH LLVM-exception",
    "BSD-2-Clause",
    "BSD-3-Clause",
    "ISC",
    "Zlib",
    "MPL-2.0",
    "Unicode-3.0",          # owner Q39, 2026-12-11
    "CDLA-Permissive-2.0",  # owner Q39, 2026-12-11
]
exceptions = [
    # Owner-approved per-crate licence exceptions (ADR-028 rule 7), e.g.
    # { allow = ["Unicode-3.0"], crate = "unicode-ident" },  # owner, <date>, <link>
]

[licenses.private]
ignore = true

[bans]
multiple-versions = "warn"
wildcards = "deny"
allow-wildcard-paths = true
highlight = "all"
deny = [
    # Copyleft-incompatible or policy-banned crates go here with a reason.
]

[sources]
unknown-registry = "deny"
unknown-git = "deny"
allow-registry = ["https://github.com/rust-lang/crates.io-index"]
allow-git = []
```
