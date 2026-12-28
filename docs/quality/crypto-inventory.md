# Crypto inventory: Station, Server and Desktop

Which cryptography OceanMail code uses, from which library, and for what. It records what the code does. It is **not** a security review and approves nothing: algorithms are decided in ADRs (ADR-022, ADR-026), dependencies under [ADR-028](../decisions/ADR-028-dependency-policy.md) rule 7.

Read from `main` on 2026-12-28: Station `c08aa4b`, Server `ba8d01a`, Desktop `1a29b00`. Versions are those in each `Cargo.lock`. Tests and fixtures are left out. A PR that adds or removes cryptography updates this file afterwards.

## Station

| Crate | Version | Used for |
|---|---|---|
| `rustls` (with `tokio-rustls`), on `aws-lc-rs` | 0.23.49, on 1.19.0 | TLS 1.3 only, for the listener that paired devices use on the boat's network (`src/lan_tls.rs`). Post-quantum hybrid key exchange is preferred. |
| `rcgen`, on `aws-lc-rs` | 0.14.12 | The Station's own CA and server certificate, ECDSA P-256 with SHA-256 (`src/lan_tls.rs`). |
| `ed25519-dalek` | 3.0.0 | Checking a paired device's signature when it logs in (`src/devices.rs`). |
| `x25519-dalek` | 3.0.0 | Key agreement in the handshake between two Stations, `Noise_KK_25519_ChaChaPoly_SHA256` (`ocp/src/auth.rs`, ADR-026), and checks of link keys (`ocp/src/keydir.rs`). |
| `chacha20poly1305` | 0.11.0 | The authentication tags of that handshake and of the session after it (`ocp/src/auth.rs`). It does not hide content there: the tags authenticate. |
| `sha2` | 0.10.9 | SHA-256: item fingerprints (`ocp/src/wire.rs`), certificate fingerprints, stored tokens and codes, approval records. HMAC and HKDF for the handshake are written out in `ocp/src/auth.rs` as Noise section 4.3 defines them. |
| `subtle` | 2.6.1 | Comparing tokens and challenges in constant time (`src/auth.rs`, `src/devices.rs`). |
| `getrandom` | 0.4.4 | Random bytes from the operating system for tokens, codes and challenges. |
| `zeroize` | 1.9.2 | Clearing handshake keys from memory. |

`sha2` 0.11.3 is there as well, only because `ed25519-dalek` uses it.

## Server

| Crate | Version | Used for |
|---|---|---|
| `rustls` (with `tokio-rustls`), on `aws-lc-rs` | 0.23.49, on 1.20.0 | Mutual TLS 1.3 with Stations (`stations/ca.rs`, `stations/tls.rs`). TLS 1.2 or 1.3 as a client of mailcow: IMAP, SMTP submission and the API. |
| `aws-lc-rs`, directly | 1.20.0 | AES-256-GCM for stored mail and for wrapping account keys, and HMAC-SHA256 for the mail key's ID (`mail/crypto.rs`). Ed25519 signatures of the Station key directory (`keys/signer.rs`). |
| `rcgen` | 0.14.12 | The Station CA, its client certificates and the server certificate, ECDSA P-256 with SHA-256 (`stations/ca.rs`). |
| `argon2` | 0.6.0 | Account passwords, Argon2id with the crate's default parameters (`accounts/password.rs`). |
| `hmac` and `sha1` | 0.13.0, 0.11.0 | One-time login codes, RFC 6238 TOTP (`accounts/totp.rs`). SHA-1 is what authenticator apps support, and is used for nothing else in our code. |
| `sha2` | 0.11.3 | SHA-256: certificate and key fingerprints, message hashes, stored session tokens and recovery codes. |
| `getrandom` | 0.4.4 | Random bytes from the operating system for keys, nonces, tokens and codes. |
| `zeroize` | 1.9.2 | Clearing passwords and key material from memory. |

`sqlx` brings `md-5`, `hkdf`, `hmac`, `rand` and `webpki-roots` for its PostgreSQL logins and TLS. Our code does not call them. `blake2` belongs to `argon2`.

## Desktop

No crypto library of its own. It uses Thunderbird's: WebCrypto for the device's Ed25519 key and signatures (`station/device-pairing.js`), and NSS for TLS to the Station and for trusting its CA (`experiment/station-trust.js`).

## Notes

- **`ring` 0.17.14 is in both lock files and in neither program.** It is an optional part of a dependency that nothing turns on. `cargo tree -i ring` prints nothing. `cargo audit` still sees it, because it reads the lock file.
- **Coming, not on `main`:** sealed OMail (ADR-022, station PR 802) and the pairing code exchange (SPAKE2, station issue 782). Each adds its lines here when it merges.
- **Mercury and Thunderbird** ship as separate programs with their own cryptography, which this file does not cover.

To check it again: `cargo tree --workspace -i <crate>` for who brings a crate in, and a search of `src` for its name.
