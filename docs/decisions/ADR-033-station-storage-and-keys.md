# ADR-033 — Station storage and keys

Status: PROPOSED. The owner's answer Q90 (2026-12-29) is accepted; everything else here needs the owner's acceptance. No code before that. Nothing here is implemented.
Date: 2027-01-01
Authority requested: owner.
Builds on: ADR-009 (the own Station may process plaintext), ADR-013 (pairing, device keys, admin PIN), ADR-015 (leave, purge), ADR-016 and ADR-022 (sealed objects), ADR-017 (Station web app), ADR-024 (security chip), ADR-029 (sign-in through the Wharf).
Related: [station #12](https://github.com/OceanMail/oceanmail-station/issues/12) (this gate), [station #6](https://github.com/OceanMail/oceanmail-station/issues/6) and [desktop #231](https://github.com/OceanMail/oceanmail-desktop/issues/231) (Available, blocked by it), Station `docs/PHASE4_STORAGE_SECURITY.md` (the requirements), [Dovecot probe](../research/station-mail-encryption-probe-2026-12/README.md).

## Context

Today a Station stores everything in plaintext: its database, the mail queue, the OCP spool and the mailboxes. No release may ship like that. Two owner rules pull in opposite directions:

- Stations run unattended (2026-12-29). Mail must move with nobody aboard.
- Nobody, the admin included, reads another person's mail (ADR-015 section 6).

Owner, Q90: after a power cut the Station unlocks its encrypted drive by itself, or waits for a passphrase. This is a Station admin setting.

Analogy: the boat's post office has a front door and a wall of private letterboxes. The front door is the encrypted drive. Q90 decides whether it opens by itself in the morning or waits for the postmaster. Each letterbox has a slot and its own lock. The post office can drop letters through the slot all day, but only the box holder's key opens it. Letters still on the sorting table are in neither.

## Proposed decision

### 1. Two locks

| Lock | Protects against | Opens |
|---|---|---|
| **Drive lock**: one encrypted data volume (LUKS2) | a stolen or discarded drive, or a stolen Station | at start-up, by itself or with the passphrase |
| **Personal lock**: one key pair for each person | the admin, other crew, and whoever gets past the drive lock | when that person signs in, and only for them |

The data volume holds everything that changes: mailboxes, mail queue, OCP spool, database, logs, and the Station's own keys. The operating system and programs stay outside it, so that the Station can start and ask for a passphrase. There is no swap on unencrypted storage, temporary files stay in memory, and core dumps are off.

### 2. The drive lock has two modes

| | **Automatic** (default) | **Passphrase** |
|---|---|---|
| After a power cut | starts and carries mail with nobody aboard | starts, shows "Locked", and waits |
| Key held by | the Station's security chip (TPM 2.0), which releases it only to the approved software | a person's memory |
| While locked | does not apply | no mail, no relaying, no answers to calls, **no Emergency alarm at the helm** (ADR-030) |
| Best for | boats and every shore gateway | boats where theft matters more than staying reachable |

1. **The default is automatic.** Setup shows both choices, and states the last two rows in plain words.
2. **Every Station also gets a drive recovery key** at setup, in both modes. It is long, random and shown once, to be kept on paper off the boat. It opens the drive when the chip, the board or the passphrase is lost. It does not open anyone's personal lock.
3. **Changing the mode** needs an admin device and the PIN (ADR-013 section D). Going to automatic also needs the current passphrase. The Station adds the new way in, tests it, and only then removes the old one, so a power cut in the middle never locks the owner out. Mail is not re-encrypted.
4. **Typing the passphrase:** at the Station's screen or keyboard, or from a paired admin device over the boat network. The network way uses a separate unlock certificate that admin devices learn at pairing, because the Station's normal certificate key is on the locked drive. Wrong entries make the Station wait longer each time.
5. **The chip's approval must survive updates.** It is tied to signed software, not to one exact version, so an ordinary update does not lock the drive. An update that would change the approval is refused until the new approval is stored.
6. **A Station with no chip** (self-built, or a laptop) can use passphrase mode at full strength. In automatic mode its key has to sit in an ordinary file outside the data volume, so a thief with the whole Station can read the drive. The setup page and the storage status say so. Whether to allow it is question 1 below. The Internet Station (ADR-029) is a rented server, so how its drive unlocks is decided with Server key custody.
7. **The passphrase has to be strong**, because someone who copies the drive can guess without limit. Setup offers a random one made of six words, and LUKS2 makes each guess slow (Argon2id).

### 3. Each person has one key pair, and the Station keeps only the open half

1. At a person's first sign-in on a Station, the Station makes a random **personal secret**. Two key pairs come from it, one for mail files and one for private database entries.
2. The **public** halves are stored openly on the Station. They can only lock. The Station uses them to file mail while the person is signed out.
3. The personal secret is stored only in locked form, once for each of that person's devices. Each device has its own random **device secret**, kept in the best protected storage the device has, which opens its copy. A browser's storage is weaker than a phone's or laptop's key store, so a lost phone must be removed promptly. This is separate for each account on a shared device.
4. **Signing in** is two proofs at once: the device key (ADR-013) and the device secret, both inside the encrypted connection. Neither is a password the person knows or uses elsewhere, as ADR-023 decision 6 requires.
5. The Station then holds the personal secret in memory, in a small separate key service with no network access. It is never written to disk, a log or a command line.
6. **It locks again** when the person signs out, when the last of their devices' access tokens runs out (1 hour after the last contact, ADR-013), when the device is removed, or when the Station restarts. Locking also ends open mail connections.
7. **No account is granted on a Station before its key pair exists.** If the key is missing or damaged, the mail is refused for now and retried. It is never stored in plaintext.

### 4. Mail files: Dovecot's own encryption, with a key for each person

- Dovecot's `mail_crypt` plugin encrypts each message with the person's public key as it is filed. Dovecot gets the private key from the key service at login, for that connection only. Delivery and administrator tools never get it. The web app opens mail through the same login.
- In the [probe](../research/station-mail-encryption-probe-2026-12/README.md) this worked with Dovecot 2.4.1, including filing while signed out.
- **Dovecot's indexes stay in memory** (`mail_index_path = MEMORY`), because its default index on disk leaks sender and subject. Full-text search on the Station is off. Desktop searches its own copy.
- **All mail is filed through Dovecot.** The Station must not write mailbox files itself, as the object store in [station PR 860](https://github.com/OceanMail/oceanmail-station/pull/860) does in the lab, because those files would be plaintext. Dovecot picks its own file names, so filing exactly once after a crash needs a new check. *Proposed:* the Station notes the mailbox's next message number before filing, and compares it after a restart.

### 5. Three kinds of data

| Kind | Examples | Protection | Readable while the person is signed out? |
|---|---|---|---|
| **Personal** | filed mail, Drafts, Sent, Trash, contact names and notes, subjects, history of finished messages | personal lock and drive lock | no, by nobody |
| **Working** | mail in transit before it is filed or sealed, sender and size of an undecided Available item, retrieval choices, the addresses on the auto-approve list, recipients of mail still in the queue, mail logs | drive lock | by the Station's own programs, not through any admin screen |
| **Station** | settings, budgets, airtime, radio state, public keys, item fingerprints, counts | drive lock | yes, by permission |

1. **Working data is as small and short-lived as possible.** Each piece is deleted, or moved under the personal lock, once its job is done.
2. **The database stays ordinary SQLite** on the encrypted drive. Personal fields are sealed one by one with the person's public key, with ADR-022's method (HPKE). Each is bound to its account, table and row, so it can't be moved to another. No new algorithm is added.
3. **Admin screens show no one's correspondents.** The vessel-wide queue view shows the account, size, state and next Station, but not the far address or subject. This narrows what `outbound_evidence_read` returns today.
4. **Mail logs** from Postfix and Dovecot contain addresses. They stay on the encrypted drive and are deleted after 14 days (tunable). The transport and contact logs of ADR-029 (1 year) identify people by account and message fingerprint, not by far address.

### 6. What happens with nobody signed in

| Work | How |
|---|---|
| **Mail arrives** | The Station opens the sealed object with its own key, files the message with the recipient's public key, then deletes the sealed object and the working copy. |
| **Accepted mail goes out** | It is sealed to the Wharf and the destination Stations when it is accepted, so the Station can send it but not read it. If it can't be sealed yet, it waits as working data. The Sent copy goes under the sender's personal lock. Retries and route changes reuse the sealed object. |
| **Relaying** | Relay mail is sealed to others. The Station never could open it. |
| **Available** | The Station stores the item and applies the auto-approve rules. It fetches what is already approved. Everything else waits for the person. |
| **Delete notices and read marks** | Done by message number, without opening the message. A small table links message ids to numbers. |
| **Mail for someone aboard** | Filed with the recipient's public key, as above. |

Until sealing is in the packaged Station, outgoing mail in the OCP spool is readable working data. The storage gate can't pass before that.

### 7. Devices, recovery and leaving

1. **Adding a device:** the person approves it on a device that is signed in, or types their recovery code. Signing in through the Wharf proves who they are, but does not open old mail.
2. **Personal recovery code:** shown once at the first sign-in, 26 characters, to be written down. It works like a device secret. The person may skip it.
3. **All devices and the code lost:** the person signs in through the Wharf and starts with a new key. Recent mail is filled in again from the Server, which has the permanent copy. Mail that was only on this Station and has not reached the Server is lost to them. There is no master key, and the admin can't help. See question 2.
4. **Removing or losing a device:** its locked copy is deleted at once. If it was lost or stolen, the personal secret is also changed at the next sign-in. New mail then uses the new key. The old one is kept under the new one until the old mail is gone.
5. **Leaving the boat** (ADR-015): at the leave date the person's locked copies are disabled, not deleted, so that a return within the grace period works at once. Sealed outgoing mail keeps going. At purge the Station deletes the locked copies first and the mail after that, so any leftover mail files can't be opened.
6. **Replacing a Station:** the new one gets its own keys and fills from the Server. The old one is revoked. Station keys and personal secrets are never in a settings backup. A full copy of the data volume stays encrypted and opens only with the recovery key or the passphrase.
7. **Selling or discarding a Station:** the owner releases it in Harbormaster, and the Station destroys every key to the data volume. That makes the drive unreadable without overwriting it.

### 8. What this protects, stated honestly

"Filed mail" is under the personal lock. "Working data" is section 5's second row.

| Someone has | Automatic, with chip | Automatic, no chip | Passphrase |
|---|---|---|---|
| The drive alone | nothing | nothing, unless the key file is on the same drive | nothing |
| The whole Station, switched off | It starts as usual. Filed mail stays locked. Working data is exposed only if they break into the running system or the chip. | working data, **not** filed mail | nothing |
| The admin role | no filed mail, no correspondents | the same | the same |
| Full control (root) of the running Station | working data, all new mail, and filed mail of anyone who signs in from then on. Not the filed mail of someone who stays signed out. | the same | the same |
| A crew member's unlocked device | that person's mail, until the device is removed | the same | the same |

Two limits apply in every column:

- **Recorded radio traffic.** Whoever gets the Station's own sealing key can open recordings of mail that was sealed to it. ADR-016 section 7 limits this by changing the key on a schedule and destroying the old one. Passphrase mode or the chip protects the current one.
- **Deleted working data** can linger on flash storage inside the locked drive.

Product text must not claim more than this. In particular it must not say that OceanMail or the Station can never read mail: both process it in plaintext (ADR-009).

**Sources.** [systemd-cryptenroll, Debian 13](https://manpages.debian.org/trixie/systemd-cryptsetup/systemd-cryptenroll.1.en.html): chip, passphrase and recovery key as separate ways into one drive, approval tied to signed software, and a new way in is added before an old one is removed. [Dovecot 2.4.1 mail_crypt](https://doc.dovecot.org/2.4.1/core/plugins/mail_crypt.html). The drive lock has not been tried on any Station yet.

## Options not chosen

| Option | Why not |
|---|---|
| Drive lock only | Once the Station is running, the admin and every program can read everyone's mail. |
| Sealing mail to the person's devices only | The owner withdrew this on 2026-12-05 (ADR-015). |
| One mail key for the Station | The admin's Station would hold the key to everyone's mail. |
| Dovecot's folder keys | They worked in a hand test, but Dovecot calls them not production quality. |
| Encrypting the whole database (SQLCipher) | One key for everyone, so it adds nothing to the drive lock. |
| A second key for working data | It would sit on the same drive as the data, so it stops none of the people in section 8. |
| A copy of each personal secret at the Server | It would make recovery easier, but gives the Server a key to every Station's mail. |
| Relaying while the drive is locked | It needs the radio, the link keys and a spool outside the lock. It may be looked at again after 1.0. |

## Changes to accepted documents, once this is accepted

- **ADR-015 section 6** says each account's content key is "wrapped so the Station can do unattended transport work". Under this design the Station needs only the public half for that, and can't unwrap the private half at all.
- **ADR-013's** exception for the certificate key (`ca.key`) ends: the key moves onto the encrypted drive.
- **Station** `docs/PHASE4_STORAGE_SECURITY.md` and [the implementation gates](../specifications/station-client-implementation-gates.md) point here for the key model.

## Hardware needed

A security chip (already on ADR-024's list), and a board whose start-up software checks signatures and reports to the chip what it started. Without the second part, the chip also releases the drive key to an attacker's own system started on the same board. Support on ARM boards varies, so the board choice has to include a test of it.

## Build order, after acceptance

1. Data volume, both unlock modes, recovery key, locked screen (packaging).
2. Key service, personal and device secrets, sign-in and locking.
3. Filing through Dovecot, with the once-only check.
4. Sealed database fields, and the working-data rules for Available. This unblocks station #6, and then desktop #231.
5. Recovery code, key change, leave and purge, selling.
6. Acceptance tests. Only then may the storage flags become true.

Steps 1 and 2 are independent. Lab data is not converted. Lab Stations are set up again, because deleted plaintext can't be reliably erased from flash storage.

## Acceptance tests

Each maps to `PHASE4_STORAGE_SECURITY.md`, "Acceptance requirement".

1. A powered-off drive shows no planted sender, subject, text or key (1).
2. With every Station permission, and with Dovecot's administrator tools, no other person's filed mail opens (2).
3. After a restart with nobody signed in, mail arrives, is filed, goes out and is relayed, in automatic mode (3).
4. Signing in opens the mail in Desktop and the web app. Signing out, token expiry, device removal and restart each close it (4, 5).
5. Power cut at every step of a mode change, filing, key change and purge: no lockout, no loss, no duplicate, no plaintext left (6).
6. Recovery key, recovery code, all devices lost, board replaced, restored drive copy (6).
7. Passphrase mode: nothing is sent or answered before unlock, and the helm says why.
8. A Station with no chip reports its weaker protection, and the storage flags stay false until tests 1 to 7 pass (7).

## Questions for the owner

1. **Automatic unlock on a Station with no security chip: allow it, with a plain warning?** Recommended: yes. Otherwise self-built Stations can't run unattended. Filed mail stays under the personal lock even then. Mounted OceanMail hardware has the chip.
2. **If a person loses every device and the recovery code, is it acceptable that mail held only on that Station is lost to them?** Recommended: yes. Anything that reached the Server comes back. The alternative is a key at the Server that opens Station mail.
3. **Should the admin's queue view hide who the crew write to?** Recommended: yes. The admin still sees whose mail it is, its size and its state.
