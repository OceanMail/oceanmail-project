# Probe: can Dovecot file mail for someone who is signed out?

Date: 2027-01-01. Evidence class: INTEGRATION, local container only. Supports [ADR-033](../../decisions/ADR-033-station-storage-and-keys.md).

[`probe.py`](probe.py) runs the upstream image `dovecot/dovecot:2.4.1` (digest pinned in the script) with the `mail_crypt` plugin. Each person has an X25519 key pair. Dovecot always gets the public key. It gets the private key only as part of a successful login. Run it with `python3 probe.py`; it needs Docker.

## Result: all 14 checks passed

| Checks | Shown |
|---|---|
| 1, 2, 13 | Mail was filed with nobody signed in, and no sender, subject or text was readable in the mail directory. |
| 3, 4, 7, 8 | Without the person's key nothing opened: not with the correct mail password alone, not with Dovecot's administrator tool (even while the person's own mail session was open), and not with another person's key. |
| 6 | With the key, both messages opened over IMAP. |
| 9 | With no key, or a damaged public key, Dovecot refused the message with a temporary error. It did not store it in plaintext. |
| 5, 10 | While locked, messages could still be listed by number and deleted. |
| 11, 12 | After a key change, the old and new keys together opened everything, and the old key alone opened old mail but not new mail. |
| 14 | With Dovecot's default settings, its index cache **leaks** sender and subject in plaintext. `mail_index_path = MEMORY` stops that. |

## Also seen by hand, not in the script

- Dovecot's other mode, in which it creates and stores a key for each folder, behaved the same way. Dovecot's documentation says that mode "is not considered production quality, but global keys are fine", so the design uses the mode tested here: a global key setting with a different value for each person.
- With `userdb static`, Dovecot looked up the login database during delivery too, and the key reached the delivery process. The login database must answer with a key only for a real login.

## Not shown

Debian 13's own Dovecot package, arm64, speed with many messages, a power cut during filing, the real key service, the encrypted drive or a security chip.

Source: [Dovecot 2.4.1 mail_crypt](https://doc.dovecot.org/2.4.1/core/plugins/mail_crypt.html).
