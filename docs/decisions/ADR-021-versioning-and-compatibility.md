# ADR-021 — Versioning: SemVer per repository, build numbers, compatibility table

Status: ACCEPTED (owner, 2026-12-07: "each repo has its own versioning and build a compatibility table. adopt compatible formats of SemVer for each repo.")
Date: 2026-12-07
Authority: owner.

## Context

The owner wants one version format across OceanMail, written `x.x.x-build`. In Semantic Versioning 2.0.0 (semver.org) a hyphen marks a **pre-release**, which sorts *before* the release (`0.2.0-417` < `0.2.0`); build information goes after `+` and does not change ordering. Release targets also constrain the format: Windows executable versions and MSI upgrade versions use different fields, Apple platforms split version and build, Android needs an integer version code, Thunderbird extensions accept only dotted numbers.

## Decision

1. **Format.** Every repository, protocol and stored data format uses SemVer 2.0.0: `MAJOR.MINOR.PATCH`, plus `+BUILD` on built artifacts. Pre-releases use `-` only when they are real pre-releases: `0.2.0-rc.1+417`.
   - MAJOR: incompatible change. While MAJOR is 0 everything is a prototype; only the owner declares a `1.0.0`.
   - MINOR: new features or behaviour (for a protocol: any change on the wire).
   - PATCH: fixes only; same features, same wire and data formats.
   - BUILD: a plain integer that only increases, one counter per repository (the CI run number of the release workflow). It never resets when MAJOR/MINOR/PATCH change, so a BUILD alone identifies a build.
2. **Per repository.** Each repository versions independently and keeps one source of truth for its version (Cargo workspace `version`, `package.json`, or a `VERSION` file). Releases are tagged `vX.Y.Z`. Docs-only repositories (project, research, security, history) are not versioned; their documents carry dates.
3. **Protocols and formats.** Each protocol spec (OCP, the Station LAN API, the evidence-trail schema) and each stored data format (mail store, key files, logs) carries its own `x.y.z`, independent of the code that implements it.
   - On the wire, only MAJOR.MINOR is negotiated. PATCH means spec wording fixes that do not change bytes on the air.
   - OCP: the prototype is `0.1.0`; the poor-channel fix (receiver progress record) becomes `0.2.0`. The HELLO keeps its (major u8, minor u8) pairs.
4. **Platform mapping** of `X.Y.Z+B`:

   | Target | Field(s) | Value |
   |---|---|---|
   | Debian package | Version | `X.Y.Z+B` (`+` sorts after the plain release) |
   | Windows NSIS installer / executable | DisplayVersion and file version | `X.Y.Z.B` (each ≤ 65535) |
   | Windows MSI (if introduced) | [ProductVersion](https://learn.microsoft.com/en-us/windows/win32/msi/productversion) | `X.Y.B` (`X` and `Y` ≤ 255, `B` ≤ 65535). Keep `X.Y.Z+B` in release metadata and reject overflow. |
   | macOS / iOS | CFBundleShortVersionString / CFBundleVersion | `X.Y.Z` / `B` |
   | Android | versionName / versionCode | `X.Y.Z` / `B` |
   | Thunderbird extension | manifest `version` | `X.Y.Z.B` (numbers only) |
   | Rust crate / npm package | version | `X.Y.Z` (build in metadata, not the manifest) |
   | Git tag | — | `vX.Y.Z` |

5. **Compatibility table.** `docs/compatibility/COMPATIBILITY.md` (this repository) lists, per release, which component versions work together and which protocol/format versions each speaks. A release of any component updates the table in the same change set (a project PR linked from the release). Rule of thumb: components are compatible when they share a protocol MAJOR.MINOR (0.x: exact MINOR).

6. **Version history (owner, 2026-12-07: "the repos should be tracking version histories ... or releases").** Each versioned repository keeps a `CHANGELOG.md` in Keep a Changelog format. Every behaviour-changing PR adds a line under *Unreleased*. A release moves those lines under the new version, tags `vX.Y.Z`, publishes a GitHub Release with that changelog section and the built artifacts, and updates the compatibility table. Releases are cut only on the owner's instruction.

## Consequences

- Current versions are kept and continue from where they are (station 0.2.0, desktop 0.3.6, server 0.2.0); `CHANGELOG.md` baselines added in station #81, desktop #56, server #18; BUILD numbering starts at each repository's next release workflow run.
- Release workflows in station, desktop and server need a step that stamps `+BUILD` into artifacts and the platform fields above. Not done yet.
- OCP spec text moves from "0.1" to "0.1.0" wording when next edited; the wire format is unchanged.
