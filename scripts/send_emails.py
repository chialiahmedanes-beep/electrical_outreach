"""
Email sending script using Gmail SMTP.
Sends personalized emails to leads from the CSV file.
"""

import sys
import os
import time
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Optional

import pandas as pd

# Add parent directory to path to import config and utils
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import config
from utils import helpers


# Set up logging
logger = helpers.setup_logging(config.LOG_FILE, config.LOG_LEVEL)


def create_smtp_connection() -> Optional[smtplib.SMTP]:
    """
    Create and authenticate SMTP connection to Gmail.
    
    Returns:
        Authenticated SMTP connection, or None if failed
    """
    try:
        logger.info(f"Connecting to {config.SMTP_SERVER}:{config.SMTP_PORT}")
        
        # Create SMTP connection
        server = smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT)
        server.ehlo()
        server.starttls()
        server.ehlo()
        
        # Login
        logger.info(f"Authenticating as {config.EMAIL_ADDRESS}")
        server.login(config.EMAIL_ADDRESS, config.APP_PASSWORD)
        
        logger.info("Successfully connected and authenticated")
        return server
        
    except smtplib.SMTPAuthenticationError:
        logger.error("Authentication failed! Check your email and app password.")
        logger.error("Make sure you're using an App Password, not your regular Gmail password.")
        logger.error("Generate one at: https://myaccount.google.com/apppasswords")
        return None
        
    except Exception as e:
        logger.error(f"Failed to connect to SMTP server: {e}")
        return None


def send_email(
    server: smtplib.SMTP,
    to_email: str,
    subject: str,
    body: str,
    to_name: str = None
) -> bool:
    """
    Send a single email via SMTP.
    
    Args:
        server: Authenticated SMTP connection
        to_email: Recipient email address
        subject: Email subject
        body: Email body text
        to_name: Optional recipient name
    
    Returns:
        True if sent successfully, False otherwise
    """
    try:
        # Validate email
        if not helpers.validate_email(to_email):
            logger.warning(f"Invalid email address: {to_email}")
            return False
        
        # Create message
        msg = MIMEMultipart('alternative')
        msg['From'] = f"{config.SENDER_NAME} <{config.EMAIL_ADDRESS}>"
        msg['To'] = f"{to_name} <{to_email}>" if to_name else to_email
        msg['Subject'] = subject
        
        # Add body
        text_part = MIMEText(body, 'plain', 'utf-8')
        msg.attach(text_part)
        
        # Send email
        logger.info(f"Sending email to {to_email}")
        server.send_message(msg)
        
        logger.info(f"[OK] Successfully sent email to {to_email}")
        return True
        
    except Exception as e:
        logger.error(f"[FAILED] Failed to send email to {to_email}: {e}")
        return False


def send_emails_from_csv(csv_path: str, max_emails: int = None) -> Dict[str, int]:
    """
    Send emails to all leads in CSV file.
    
    Args:
        csv_path: Path to CSV file with leads and generated emails
        max_emails: Maximum number of emails to send (safety limit)
    
    Returns:
        Dictionary with statistics (sent, failed, skipped)
    """
    stats = {
        'sent': 0,
        'failed': 0,
        'skipped': 0,
        'no_email': 0,
        'no_generated': 0
    }
    
    # Apply safety limit
    if max_emails is None:
        max_emails = config.MAX_EMAILS_PER_SESSION
    
    # Read CSV
    logger.info(f"Reading leads from: {csv_path}")
    
    try:
        df = pd.read_csv(csv_path, encoding='utf-8')
    except FileNotFoundError:
        logger.error(f"CSV file not found: {csv_path}")
        raise
    
    logger.info(f"Found {len(df)} leads in CSV")
    
    # Add EmailSent column if it doesn't exist
    if 'EmailSent' not in df.columns:
        df['EmailSent'] = False
    
    if 'SentTimestamp' not in df.columns:
        df['SentTimestamp'] = ''
    
    # Connect to SMTP server
    server = create_smtp_connection()
    if not server:
        logger.error("Failed to connect to SMTP server. Aborting.")
        return stats
    
    try:
        # Process each lead
        for index, row in df.iterrows():
            # Check if we've hit the limit
            if stats['sent'] >= max_emails:
                logger.warning(f"Reached maximum email limit ({max_emails}). Stopping.")
                break
            
            company = row.get('Company', 'Unknown')
            email = row.get('Email', '').strip()
            generated_email = row.get('GeneratedEmail', '').strip()
            contact_name = row.get('ContactName', '')
            
            # Skip if already sent
            if row.get('EmailSent') == True or row.get('EmailSent') == 'True':
                logger.info(f"Skipping {company} - email already sent")
                stats['skipped'] += 1
                continue
            
            # Skip if no email address
            if not email:
                logger.warning(f"Skipping {company} - no email address")
                stats['no_email'] += 1
                continue
            
            # Skip if no generated email
            if not generated_email:
                logger.warning(f"Skipping {company} - no generated email content")
                stats['no_generated'] += 1
                continue
            
            # Create subject line
            subject = config.EMAIL_SUBJECT_TEMPLATE.format(Company=company)
            
            # Send email
            success = send_email(
                server,
                email,
                subject,
                generated_email,
                contact_name
            )
            
            if success:
                stats['sent'] += 1
                df.at[index, 'EmailSent'] = True
                df.at[index, 'SentTimestamp'] = helpers.get_timestamp()
                
                # Save progress after each send
                df.to_csv(csv_path, index=False, encoding='utf-8')
                
                logger.info(f"Progress: {stats['sent']}/{max_emails} emails sent")
                
                # Rate limiting delay
                if stats['sent'] < max_emails:
                    logger.info(f"Waiting {config.EMAIL_SEND_DELAY} seconds before next email...")
                    time.sleep(config.EMAIL_SEND_DELAY)
            else:
                stats['failed'] += 1
        
    finally:
        # Close SMTP connection
        logger.info("Closing SMTP connection")
        server.quit()
    
    # Final save
    df.to_csv(csv_path, index=False, encoding='utf-8')
    
    return stats


def main():
    """
    Main function to run email sending.
    """
    logger.info("="*60)
    logger.info("ELECTRICAL OUTREACH - EMAIL SENDER")
    logger.info("="*60)
    
    # Check if credentials are configured
    if config.EMAIL_ADDRESS == "your.email@gmail.com":
        logger.error("ERROR: Gmail credentials not configured!")
        logger.error("Please update EMAIL_ADDRESS and APP_PASSWORD in config/config.py")
        return
    
    if config.APP_PASSWORD == "your_app_password_here":
        logger.error("ERROR: Gmail App Password not configured!")
        logger.error("Please update APP_PASSWORD in config/config.py")
        logger.error("Generate one at: https://myaccount.google.com/apppasswords")
        return
    
    # Confirm before sending
    logger.info("\n" + "="*60)
    logger.info("IMPORTANT: You are about to send emails!")
    logger.info("="*60)
    logger.info(f"CSV file: {config.LEADS_CSV_PATH}")
    logger.info(f"From: {config.EMAIL_ADDRESS}")
    logger.info(f"Max emails per session: {config.MAX_EMAILS_PER_SESSION}")
    logger.info("="*60)
    
    response = input("\nDo you want to proceed? (yes/no): ").strip().lower()
    
    if response not in ['yes', 'y']:
        logger.info("Email sending cancelled by user.")
        return
    
    try:
        # Send emails
        stats = send_emails_from_csv(config.LEADS_CSV_PATH)
        
        # Print summary
        logger.info("\n" + "="*60)
        logger.info("EMAIL SENDING SUMMARY")
        logger.info("="*60)
        logger.info(f"Emails sent successfully: {stats['sent']}")
        logger.info(f"Failed to send: {stats['failed']}")
        logger.info(f"Skipped (already sent): {stats['skipped']}")
        logger.info(f"Skipped (no email address): {stats['no_email']}")
        logger.info(f"Skipped (no generated email): {stats['no_generated']}")
        logger.info(f"Updated CSV saved to: {config.LEADS_CSV_PATH}")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"Error in email sending: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
