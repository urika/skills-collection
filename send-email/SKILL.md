---
name: send-email
description: Send and receive emails via SMTP/IMAP with attachment support. Use when user wants to send emails, check inbox, list emails, or manage email through QQ Mail, Gmail, Outlook, 163, or other providers. Triggers include "send email", "send mail", "email this", "check email", "查看邮件", "收邮件", "发邮件", or any request to send/receive emails with or without attachments.
---

# Email Client

Send and receive emails via SMTP/IMAP with support for attachments, filtering, and multiple providers.

## Quick Start

### Send Email
```bash
# Quick send to work email
sendmail "Subject"

# With attachment
sendmail "Report" "Please find attached" "wangjinsong@cebbank.com" "C:\file.pdf"
```

### Receive Email
```bash
# List latest 20 emails
receivemail

# Today's unread emails
receivemail -u -t

# Search by sender
receivemail -f "boss@company.com"

# Search by subject
receivemail -s "Invoice"
```

## Supported Providers

| Provider | SMTP | IMAP | Notes |
|----------|------|------|-------|
| QQ Mail | smtp.qq.com:465 | imap.qq.com:993 | Use Authorization Code |
| Gmail | smtp.gmail.com:465 | imap.gmail.com:993 | Use App Password |
| 163 | smtp.163.com:465 | imap.163.com:993 | Use Authorization Code |
| Outlook | smtp.office365.com:587 | outlook.office365.com:993 | Use TLS |
| Yahoo | smtp.mail.yahoo.com:465 | imap.mail.yahoo.com:993 | Use App Password |

## Configuration

See [user-config.md](references/user-config.md) for pre-configured accounts.

Default account:
- **QQ Mail**: 29012498@qq.com (Authorization Code: vwmswugjfexfcbch)
- **Work Email**: wangjinsong@cebbank.com (receiving only)

---

## SENDING EMAILS

### Basic Email (QQ Mail)

```bash
python ~/.kimi/skills/send-email/scripts/send_email.py \
  --from your_qq@qq.com \
  --password your_authorization_code \
  --to recipient@example.com \
  --subject "Hello" \
  --body "This is the email content" \
  --provider qq
```

### Email with Attachments

```bash
python ~/.kimi/skills/send-email/scripts/send_email.py \
  --from your_qq@qq.com \
  --password your_auth_code \
  --to recipient@example.com \
  --subject "Report" \
  --body "Please find the attached report." \
  --provider qq \
  --attachment /path/to/file1.pdf \
  --attachment /path/to/file2.xlsx
```

### PowerShell Quick Send

```powershell
# Using configured account
sendmail "Subject"
sendmail "Report" "Please find attached" -a "C:\file.pdf"
```

### Send Options

| Option | Short | Required | Description |
|--------|-------|----------|-------------|
| --from | -f | Yes | Sender email address |
| --password | -p | Yes | Password or authorization code |
| --to | -t | Yes | Recipient email address |
| --subject | -s | Yes | Email subject |
| --body | -b | Yes | Email body content |
| --provider | | No | Provider preset (qq/gmail/163/outlook/yahoo) |
| --attachment | -a | No | File to attach (repeatable) |

---

## RECEIVING EMAILS

### List Latest Emails

```bash
python ~/.kimi/skills/send-email/scripts/receive_email.py \
  --email 29012498@qq.com \
  --password your_auth_code \
  --provider qq \
  --limit 10
```

### Filter Unread Today's Emails

```bash
python ~/.kimi/skills/send-email/scripts/receive_email.py \
  --email 29012498@qq.com \
  --password your_auth_code \
  --provider qq \
  --unread \
  --today
```

### Search by Sender

```bash
python ~/.kimi/skills/send-email/scripts/receive_email.py \
  --email 29012498@qq.com \
  --password your_auth_code \
  --provider qq \
  --from "boss@company.com"
```

### Search by Subject

```bash
python ~/.kimi/skills/send-email/scripts/receive_email.py \
  --email 29012498@qq.com \
  --password your_auth_code \
  --provider qq \
  --subject "Invoice"
```

### PowerShell Quick Receive

```powershell
# List 20 latest emails
receivemail

# Today's unread
receivemail -u -t

# From specific sender
receivemail -f "boss@company.com" -n 10

# Subject search
receivemail -s "Meeting"

# Combined filters
receivemail -u -t -s "Urgent"
```

### Receive Options

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| --email | -e | Yes | Email address |
| --password | -p | Yes | Password or authorization code |
| --provider | | No | Provider preset |
| --folder | -f | inbox | Mailbox folder |
| --limit | -n | 20 | Max emails to fetch |
| --unread | -u | | Show only unread |
| --today | -t | | Show only today's |
| --from | | | Filter by sender |
| --subject | -s | | Filter by subject |

---

## GETTING AUTHORIZATION CODES

### QQ Mail
1. Login to QQ Mail web (mail.qq.com)
2. Go to Settings → Accounts → POP3/IMAP/SMTP
3. Enable IMAP/SMTP service
4. Generate Authorization Code (16 characters)

### Gmail
1. Go to Google Account → Security
2. Enable 2-Step Verification
3. Generate App Password for "Mail"

---

## COMMON ISSUES

**Authentication failed**: Use Authorization Code/App Password instead of login password.

**Connection timeout**: Check firewall/antivirus settings, ensure port 465/587/993 is open.

**SSL/TLS errors**: Verify correct port - QQ/Gmail use 465 (SMTP SSL) / 993 (IMAP SSL), Outlook uses 587 (SMTP TLS).

**IMAP not enabled**: For QQ Mail, must enable IMAP service in settings.

---

## SCRIPTS REFERENCE

| Script | Purpose | Usage |
|--------|---------|-------|
| send_email.py | Core send functionality | Python script with full options |
| receive_email.py | Core receive functionality | Python script with filters |
| sendmail.ps1 | PowerShell quick send | `sendmail "Subject" -a file.pdf` |
| receivemail.ps1 | PowerShell quick receive | `receivemail -u -t` |
| sendmail.bat | Windows CMD send | `sendmail "Subject" body recipient file` |
| receivemail.bat | Windows CMD receive | `receivemail -u -t` |
