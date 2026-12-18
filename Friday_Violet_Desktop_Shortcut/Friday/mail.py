"""Gmail over IMAP: read unread and save DRAFTS. It can never send anything."""
import email
import imaplib
import time
from email.header import decode_header, make_header
from email.message import EmailMessage
from email.utils import parseaddr

import settings


def _login():
    addr, pw = settings.get("GMAIL_ADDRESS"), settings.get("GMAIL_APP_PASSWORD")
    if not (addr and pw):
        raise RuntimeError("no gmail")
    m = imaplib.IMAP4_SSL("imap.gmail.com")
    m.login(addr, pw)
    return m, addr


def unread(n=5):
    m, _ = _login()
    m.select("INBOX", readonly=True)
    ids = m.search(None, "UNSEEN")[1][0].split()
    if not ids:
        return "You have no unread emails."
    parts = []
    for i in ids[-n:][::-1]:
        msg = email.message_from_bytes(m.fetch(i, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT)])")[1][0][1])
        frm = str(make_header(decode_header(msg.get("From", ""))))
        subj = str(make_header(decode_header(msg.get("Subject", "(no subject)"))))
        parts.append(f"from {parseaddr(frm)[0] or frm}, {subj}")
    m.logout()
    return f"You have {len(ids)} unread. Latest: " + "; ".join(parts) + "."


def draft(to, body):
    m, addr = _login()
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = addr, to, " ".join(body.split()[:6]).capitalize()
    msg.set_content(body[:1].upper() + body[1:])
    m.append('"[Gmail]/Drafts"', "\\Draft", imaplib.Time2Internaldate(time.time()), msg.as_bytes())
    m.logout()
