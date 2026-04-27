# User Email Configuration

## Personal Email (QQ Mail)

**Sending (SMTP)**
- **Address**: `29012498@qq.com`
- **Authorization Code**: `vwmswugjfexfcbch`
- **SMTP Server**: smtp.qq.com:465 (SSL)
- **Script**: `sendmail`

**Receiving (IMAP)**
- **Address**: `29012498@qq.com`
- **Authorization Code**: `vwmswugjfexfcbch`
- **IMAP Server**: imap.qq.com:993 (SSL)
- **Script**: `receivemail`

## Work Email (CEB Bank)

**Receiving Only**
- **Address**: `wangjinsong@cebbank.com`
- **IMAP**: To be configured if needed

## Quick Commands

### Send Email
```powershell
# To work email (default)
sendmail "Subject" "Body"

# With attachment
sendmail "Report" "Please find attached" -a "C:\file.pdf"

# To other recipient
sendmail "Hello" "Message" -To "other@example.com"
```

### Receive Email
```powershell
# Latest 20 emails
receivemail

# Today's unread only
receivemail -u -t

# Search by sender
receivemail -f "boss@company.com"

# Search by subject
receivemail -s "Meeting"

# Last 5 emails
receivemail -n 5

# Combined search
receivemail -u -t -s "Urgent" -n 10
```

## Usage Keywords

When user mentions:
- "send to my work email" / "发送到工作邮箱" → Use `wangjinsong@cebbank.com`
- "send from my QQ mail" / "用我的QQ邮箱发" → Use `29012498@qq.com`
- "check email" / "查看邮件" / "收邮件" → Use `receivemail`
- "today's emails" / "今天的邮件" → Use `receivemail -t`
- "unread emails" / "未读邮件" → Use `receivemail -u`
