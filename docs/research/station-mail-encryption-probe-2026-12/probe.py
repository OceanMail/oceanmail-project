#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Lab probe for ADR-033: can Dovecot file mail for a person who is signed out?

Needs docker, openssl and Python 3. Makes throwaway keys in a temporary
directory, runs the pinned upstream Dovecot image on loopback ports 1143 and
1024, prints PASS or FAIL for each check, and removes everything. Never use it
with real mail.
"""
import base64
import imaplib
import pathlib
import smtplib
import subprocess
import sys
import tempfile
import time

IMAGE = ("dovecot/dovecot:2.4.1@sha256:"
         "1296e0f1029cdd95e6849fb82f5d142a6e2a46218451773316cea678de75254b")
NAME = "omail-adr033-probe"
MARKS = (b"SUBJECTMARK", b"SENDERMARK", b"BODYMARK")
CONF = """dovecot_config_version = 2.4.1
dovecot_storage_version = 2.4.1
listen = *
default_login_user = vmail
default_internal_user = vmail
default_internal_group = vmail
protocols = imap lmtp
log_path = /dev/stderr
ssl = no
auth_allow_cleartext = yes
mail_driver = maildir
mail_home = /srv/mail/%{user}
mail_path = ~/Maildir
mail_uid = 1000
mail_gid = 1000
INDEXLINE
crypt_write_algorithm = chacha20-poly1305-sha256
mail_plugins {
  mail_crypt = yes
}
mail_attribute {
  dict file {
    path = %{home}/dovecot-attributes
  }
}
passdb passwd-file {
  passwd_file_path = /etc/dovecot/passdb
}
userdb passwd-file {
  passwd_file_path = /etc/dovecot/userdb
}
namespace inbox {
  inbox = yes
  separator = /
}
service imap-login {
  inet_listener imap {
    port = 143
  }
}
service lmtp {
  inet_listener lmtp {
    port = 24
  }
}
"""
failed = []


def check(name, ok):
    print(("PASS" if ok else "FAIL"), name)
    if not ok:
        failed.append(name)


def sh(*args):
    return subprocess.run(args, capture_output=True, text=True)


def b64(path):
    return base64.b64encode(path.read_bytes()).decode()


class Lab:
    def __init__(self, root):
        self.root, self.conf, self.mail = root, root / "conf", root / "mail"
        self.conf.mkdir()
        self.mail.mkdir()
        self.mail.chmod(0o777)
        for who in ("bob1", "bob2", "alice1"):
            sh("openssl", "genpkey", "-algorithm", "X25519", "-out", str(root / f"{who}.key"))
            sh("openssl", "pkey", "-in", str(root / f"{who}.key"), "-pubout",
               "-out", str(root / f"{who}.pub"))

    def start(self, index_in_memory):
        line = "mail_index_path = MEMORY" if index_in_memory else ""
        (self.conf / "dovecot.conf").write_text(CONF.replace("INDEXLINE", line))
        sh("docker", "rm", "-f", NAME)
        run = sh("docker", "run", "-d", "--name", NAME, "-u", "0",
                 "--entrypoint", "/dovecot/sbin/dovecot",
                 "-p", "127.0.0.1:1143:143", "-p", "127.0.0.1:1024:24",
                 "-v", f"{self.conf}:/etc/dovecot", "-v", f"{self.mail}:/srv/mail", IMAGE, "-F")
        if run.returncode:
            sys.exit(run.stderr)
        time.sleep(4)

    def public(self, **keys):
        """What the Station always has: each person's public key only."""
        text = ""
        for user, key in keys.items():
            field = ""
            if key:
                value = b64(self.root / f"{key}.pub") if key != "broken" else "AAAA"
                field = f"userdb_crypt_global_public_key_file=inline:{value}"
            text += f"{user}::1000:1000::/srv/mail/{user}::{field}\n"
        (self.conf / "userdb").write_text(text)
        time.sleep(1.1)

    def private(self, **keys):
        """What a login answers: the password, plus the keys if 'unlocked'."""
        text = ""
        for user, names in keys.items():
            fields = ""
            if names:
                fields = "userdb_crypt_global_private_key=" + ",".join(names)
                for n in names:
                    fields += (f" userdb_crypt_global_private_key/{n}/crypt_private_key_file="
                               f"inline:{b64(self.root / f'{n}.key')}")
            text += f"{user}:{{PLAIN}}pw::::::{fields}\n"
        (self.conf / "passdb").write_text(text)
        time.sleep(1.1)

    def on_disk(self):
        out = sh("grep", "-rlE", b"|".join(MARKS).decode(), str(self.mail)).stdout.split()
        return [str(pathlib.Path(p).relative_to(self.mail)) for p in out]


def deliver(user, n):
    with smtplib.LMTP("127.0.0.1", 1024) as s:
        try:
            s.sendmail("joe@wkrp", [user],
                       f"From: SENDERMARK@wkrp\r\nTo: {user}\r\nSubject: SUBJECTMARK {n}\r\n"
                       f"Message-ID: <{n}@wkrp>\r\n\r\nBODYMARK {n}\r\n")
            return 250
        except (smtplib.SMTPDataError, smtplib.SMTPRecipientsRefused) as e:
            return getattr(e, "smtp_code", 0) or list(e.recipients.values())[0][0]


def login(user):
    """A selected IMAP session. A refused login stops the probe."""
    m = imaplib.IMAP4("127.0.0.1", 1143)
    m.login(user, "pw")
    m.select("INBOX")
    return m


def fetch(m, uids="1:*"):
    """The messages, or None when the login worked but Dovecot can't decrypt."""
    try:
        ok, data = m.uid("FETCH", uids, "(BODY.PEEK[])")
    except imaplib.IMAP4.error:
        return None
    return b"".join(d[1] for d in data if isinstance(d, tuple)) if ok == "OK" else None


def read(user, uids="1:*"):
    return fetch(login(user), uids)


def adm(*args):
    r = sh("docker", "exec", NAME, "/dovecot/bin/doveadm", "-f", "flow", *args)
    return r.stdout + r.stderr


def main():
    with tempfile.TemporaryDirectory() as tmp:
        lab = Lab(pathlib.Path(tmp))
        try:
            lab.public(bob="bob1", alice="alice1", carol=None, dave="broken")
            lab.private(bob=[], alice=[])
            lab.start(index_in_memory=True)
            check("1 mail is filed while nobody is signed in",
                  deliver("bob", "b1") == deliver("bob", "b2") == deliver("alice", "a1") == 250)
            check("2 no sender, subject or text readable on disk", lab.on_disk() == [])
            check("3 correct mail password without the key: nothing readable",
                  read("bob") is None)
            check("4 administrator tool can't decrypt",
                  "BODYMARK" not in adm("fetch", "-u", "bob", "text", "all"))
            check("5 administrator tool can still list and count by UID",
                  adm("fetch", "-u", "bob", "uid", "all").count("uid=") == 2)
            lab.private(bob=["bob1"], alice=["bob1"])
            got = read("bob") or b""
            check("6 signed in with the key: both messages open",
                  b"BODYMARK b1" in got and b"BODYMARK b2" in got)
            check("7 one person's key doesn't open another's mail", read("alice") is None)
            session = login("bob")
            before = fetch(session) or b""
            locked = adm("fetch", "-u", "bob", "text", "all")
            after = fetch(session) or b""
            session.logout()
            check("8 administrator tool stays locked while bob's session is open",
                  b"BODYMARK b1" in before and b"BODYMARK b1" in after
                  and "BODYMARK" not in locked and "no private key" in locked)
            check("9 no key or a bad public key: refused for now, not stored",
                  400 <= deliver("carol", "c1") < 500 and 400 <= deliver("dave", "d1") < 500
                  and lab.on_disk() == [])
            adm("expunge", "-u", "bob", "mailbox", "INBOX", "uid", "1")
            check("10 a message can be deleted while locked",
                  adm("fetch", "-u", "bob", "uid", "all").count("uid=") == 1)
            lab.public(bob="bob2")
            lab.private(bob=["bob2", "bob1"])
            deliver("bob", "b3")
            got = read("bob") or b""
            check("11 after a key change, old and new mail both open",
                  b"BODYMARK b2" in got and b"BODYMARK b3" in got)
            lab.private(bob=["bob1"])
            check("12 the old key alone opens old mail but not new mail",
                  b"BODYMARK b2" in (read("bob", "2") or b"") and read("bob", "3") is None)
            check("13 still nothing readable on disk", lab.on_disk() == [])
            lab.start(index_in_memory=False)
            lab.private(bob=["bob2", "bob1"])
            deliver("bob", "b4")
            read("bob")
            leak = lab.on_disk()
            check("14 default index on disk DOES leak headers (why decision 4 forbids it)",
                  leak == ["bob/Maildir/dovecot.index.cache"])
        finally:
            sh("docker", "rm", "-f", NAME)
    print("FAILED: " + ", ".join(failed) if failed else "all checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
