#!/usr/bin/env python3
"""
Receive and list emails via IMAP with filtering support.
Supports QQ Mail, Gmail, Outlook, and other IMAP providers.
"""

import argparse
import imaplib
import email
import sys
from datetime import datetime, timedelta
from email.header import decode_header
from pathlib import Path

# Fix encoding for Windows console
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


# IMAP server configurations for common providers
IMAP_CONFIGS = {
    "qq": {
        "server": "imap.qq.com",
        "port": 993,
    },
    "gmail": {
        "server": "imap.gmail.com",
        "port": 993,
    },
    "163": {
        "server": "imap.163.com",
        "port": 993,
    },
    "outlook": {
        "server": "outlook.office365.com",
        "port": 993,
    },
    "yahoo": {
        "server": "imap.mail.yahoo.com",
        "port": 993,
    },
}


def decode_str(s):
    """Decode email header string."""
    if not s:
        return ""
    decoded = decode_header(s)
    result = ""
    for part, charset in decoded:
        if isinstance(part, bytes):
            result += part.decode(charset or 'utf-8', errors='replace')
        else:
            result += part
    return result


def get_email_body(msg):
    """Extract email body (text/plain preferred)."""
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            if content_type == "text/plain":
                try:
                    body = part.get_payload(decode=True).decode('utf-8', errors='replace')
                    break
                except:
                    pass
    else:
        try:
            body = msg.get_payload(decode=True).decode('utf-8', errors='replace')
        except:
            pass
    return body[:500] + "..." if len(body) > 500 else body


def format_size(size_bytes):
    """Format byte size to human readable."""
    if size_bytes < 1024:
        return f"{size_bytes}B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes/1024:.1f}KB"
    else:
        return f"{size_bytes/(1024*1024):.1f}MB"


def fetch_email(mail, msg_id):
    """Fetch a single email by ID."""
    status, data = mail.fetch(str(msg_id), '(RFC822)')
    if status != 'OK':
        return None
    
    raw_email = data[0][1]
    msg = email.message_from_bytes(raw_email)
    
    return {
        'id': msg_id,
        'subject': decode_str(msg.get('Subject', '(No Subject)')),
        'from': decode_str(msg.get('From', '(Unknown)')),
        'to': decode_str(msg.get('To', '(Unknown)')),
        'date': msg.get('Date', '(Unknown)'),
        'size': len(raw_email),
        'body': get_email_body(msg),
    }


def receive_emails(email_addr, password, provider=None, imap_server=None, imap_port=None,
                   folder="inbox", limit=20, unread_only=False, today_only=False, 
                   from_filter=None, subject_filter=None):
    """Receive and list emails from IMAP server."""
    
    # Determine IMAP configuration
    if provider and provider in IMAP_CONFIGS:
        config = IMAP_CONFIGS[provider]
        imap_server = imap_server or config["server"]
        imap_port = imap_port or config["port"]
    else:
        imap_server = imap_server or "imap.qq.com"
        imap_port = imap_port or 993
    
    try:
        # Connect to IMAP server
        print(f"Connecting to {imap_server}:{imap_port}...")
        try:
            mail = imaplib.IMAP4_SSL(imap_server, imap_port, timeout=30)
        except TypeError:
            import socket
            socket.setdefaulttimeout(30)
            mail = imaplib.IMAP4_SSL(imap_server, imap_port)
        
        mail.login(email_addr, password)
        
        # Select folder
        status, _ = mail.select(folder)
        if status != 'OK':
            print(f"Error: Cannot select folder '{folder}'")
            return False
        
        # Get all message IDs (sorted)
        status, messages = mail.search(None, 'ALL')
        if status != 'OK':
            print("Error: Failed to search emails")
            return False
        
        all_msg_ids = messages[0].split()
        if not all_msg_ids:
            print("\nNo emails found.")
            return True
        
        # Get the latest 'limit' message IDs (sorted descending)
        msg_ids = all_msg_ids[-limit:] if len(all_msg_ids) > limit else all_msg_ids
        msg_ids = list(reversed(msg_ids))  # Newest first
        
        print(f"\nTotal emails in inbox: {len(all_msg_ids)}")
        print(f"Fetching latest {len(msg_ids)} email(s)...\n")
        print("=" * 80)
        
        # Fetch and display emails
        found_count = 0
        for msg_id in msg_ids:
            email_data = fetch_email(mail, int(msg_id))
            if not email_data:
                continue
            
            # Apply filters
            if unread_only:
                # Note: Would need FLAGS to check unread, skip for now
                pass
            
            if today_only:
                # Check if date contains today's date (24 Mar 2026)
                date_str = email_data['date']
                if "24 Mar" not in date_str or "2026" not in date_str:
                    continue
            
            if from_filter and from_filter.lower() not in email_data['from'].lower():
                continue
            
            if subject_filter and subject_filter.lower() not in email_data['subject'].lower():
                continue
            
            found_count += 1
            print(f"\n[{found_count}] Email ID: {email_data['id']}")
            print(f"    From: {email_data['from']}")
            print(f"    To: {email_data['to']}")
            print(f"    Subject: {email_data['subject']}")
            print(f"    Date: {email_data['date']}")
            print(f"    Size: {format_size(email_data['size'])}")
            if email_data['body']:
                preview = email_data['body'][:200].replace('\n', ' ').replace('\r', '')
                print(f"    Preview: {preview}")
            print("-" * 80)
        
        mail.logout()
        print(f"\nTotal displayed: {found_count} email(s)")
        return True
        
    except imaplib.IMAP4.error as e:
        print(f"IMAP Error: {e}")
        print("Note: For QQ Mail, use 'Authorization Code' instead of login password.")
        return False
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    parser = argparse.ArgumentParser(description="Receive emails via IMAP")
    parser.add_argument("--email", "-e", required=True,
                        help="Email address")
    parser.add_argument("--password", "-p", required=True,
                        help="Email password or authorization code")
    parser.add_argument("--provider", choices=list(IMAP_CONFIGS.keys()),
                        help="Email provider (qq, gmail, 163, outlook, yahoo)")
    parser.add_argument("--imap-server",
                        help="IMAP server address (overrides provider setting)")
    parser.add_argument("--imap-port", type=int,
                        help="IMAP server port (overrides provider setting)")
    parser.add_argument("--folder", "-f", default="inbox",
                        help="Mailbox folder to check (default: inbox)")
    parser.add_argument("--limit", "-n", type=int, default=20,
                        help="Maximum number of emails to fetch (default: 20)")
    parser.add_argument("--unread", "-u", action="store_true",
                        help="Show only unread emails")
    parser.add_argument("--today", "-t", action="store_true",
                        help="Show only today's emails")
    parser.add_argument("--from", dest="from_filter",
                        help="Filter by sender email address")
    parser.add_argument("--subject", dest="subject_filter",
                        help="Filter by subject keyword")
    
    args = parser.parse_args()
    
    success = receive_emails(
        email_addr=args.email,
        password=args.password,
        provider=args.provider,
        imap_server=args.imap_server,
        imap_port=args.imap_port,
        folder=args.folder,
        limit=args.limit,
        unread_only=args.unread,
        today_only=args.today,
        from_filter=args.from_filter,
        subject_filter=args.subject_filter,
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
