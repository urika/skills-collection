#!/usr/bin/env python3
"""
Send email via SMTP with attachment support.
Supports QQ Mail, Gmail, Outlook, and other SMTP providers.
"""

import argparse
import os
import smtplib
import sys
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email import encoders
from pathlib import Path


# SMTP server configurations for common providers
SMTP_CONFIGS = {
    "qq": {
        "server": "smtp.qq.com",
        "port": 465,
        "use_ssl": True,
    },
    "gmail": {
        "server": "smtp.gmail.com",
        "port": 465,
        "use_ssl": True,
    },
    "163": {
        "server": "smtp.163.com",
        "port": 465,
        "use_ssl": True,
    },
    "outlook": {
        "server": "smtp.office365.com",
        "port": 587,
        "use_ssl": False,
        "use_tls": True,
    },
    "yahoo": {
        "server": "smtp.mail.yahoo.com",
        "port": 465,
        "use_ssl": True,
    },
}


def create_message(sender, recipient, subject, body, attachments=None):
    """Create email message with optional attachments."""
    msg = MIMEMultipart()
    msg["From"] = sender
    msg["To"] = recipient
    msg["Subject"] = subject
    
    # Add body as plain text
    msg.attach(MIMEText(body, "plain", "utf-8"))
    
    # Add attachments
    if attachments:
        for filepath in attachments:
            filepath = Path(filepath)
            if not filepath.exists():
                print(f"Warning: Attachment not found: {filepath}")
                continue
            
            # Read attachment
            with open(filepath, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())
            
            # Encode and add header
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f'attachment; filename="{filepath.name}"',
            )
            msg.attach(part)
    
    return msg


def send_email(sender, password, recipient, subject, body, 
               smtp_server=None, smtp_port=None, provider=None, attachments=None):
    """Send email via SMTP."""
    
    # Determine SMTP configuration
    if provider and provider in SMTP_CONFIGS:
        config = SMTP_CONFIGS[provider]
        smtp_server = smtp_server or config["server"]
        smtp_port = smtp_port or config["port"]
        use_ssl = config.get("use_ssl", False)
        use_tls = config.get("use_tls", False)
    else:
        # Default to SSL on port 465
        smtp_server = smtp_server or "smtp.qq.com"
        smtp_port = smtp_port or 465
        use_ssl = True
        use_tls = False
    
    # Create message
    msg = create_message(sender, recipient, subject, body, attachments)
    
    # Connect and send
    try:
        if use_ssl:
            server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=30)
        else:
            server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
        
        if use_tls:
            server.starttls()
        
        server.login(sender, password)
        server.send_message(msg)
        server.quit()
        
        print(f"Email sent successfully to {recipient}")
        return True
        
    except smtplib.SMTPAuthenticationError:
        print("Error: Authentication failed. Check your email and password/app password.")
        print("Note: For QQ Mail, use 'Authorization Code' instead of login password.")
        return False
    except smtplib.SMTPException as e:
        print(f"SMTP Error: {e}")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Send email via SMTP")
    parser.add_argument("--from", "-f", dest="sender", required=True, 
                        help="Sender email address")
    parser.add_argument("--password", "-p", required=True,
                        help="Email password or app password")
    parser.add_argument("--to", "-t", dest="recipient", required=True,
                        help="Recipient email address")
    parser.add_argument("--subject", "-s", required=True,
                        help="Email subject")
    parser.add_argument("--body", "-b", required=True,
                        help="Email body content")
    parser.add_argument("--provider", choices=list(SMTP_CONFIGS.keys()),
                        help="Email provider (qq, gmail, 163, outlook, yahoo)")
    parser.add_argument("--smtp-server",
                        help="SMTP server address (overrides provider setting)")
    parser.add_argument("--smtp-port", type=int,
                        help="SMTP server port (overrides provider setting)")
    parser.add_argument("--attachment", "-a", action="append", dest="attachments",
                        help="File to attach (can be specified multiple times)")
    
    args = parser.parse_args()
    
    success = send_email(
        sender=args.sender,
        password=args.password,
        recipient=args.recipient,
        subject=args.subject,
        body=args.body,
        smtp_server=args.smtp_server,
        smtp_port=args.smtp_port,
        provider=args.provider,
        attachments=args.attachments,
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
