"""
Test script to send a single test email to verify Gmail SMTP configuration.
"""

import sys
import os

# Add parent directory to path to import config and utils
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import config
from utils import helpers
from scripts.send_emails import create_smtp_connection, send_email

# Set up logging
logger = helpers.setup_logging(config.LOG_FILE, config.LOG_LEVEL)


def send_test_email():
    """Send a test email to verify configuration."""
    
    logger.info("="*60)
    logger.info("SENDING TEST EMAIL")
    logger.info("="*60)
    
    # Test email details
    test_email = "ahmedanes774@gmail.com"
    test_subject = "Test: Electrical Outreach System Working!"
    test_body = """Dear Ahmed Anes Chiali,

This is a TEST EMAIL to verify that your electrical outreach automation system is working correctly!

If you're reading this, it means:
✓ Your Gmail SMTP configuration is correct
✓ Your App Password is working
✓ The email sending system is functional

You can now proceed to send emails to real leads!

Best regards,
Ahmed Anes Chiali
Electrical Automation Specialist

---
This is an automated test email from your Electrical Outreach system.
"""
    
    logger.info(f"Connecting to Gmail SMTP...")
    server = create_smtp_connection()
    
    if not server:
        logger.error("Failed to connect to Gmail. Please check your credentials.")
        return False
    
    try:
        logger.info(f"Sending test email to: {test_email}")
        success = send_email(server, test_email, test_subject, test_body, "Ahmed Anes Chiali")
        
        if success:
            logger.info("="*60)
            logger.info("SUCCESS! Test email sent successfully!")
            logger.info("="*60)
            logger.info(f"Check your inbox at: {test_email}")
            logger.info("(Check spam folder if you don't see it)")
            logger.info("="*60)
        else:
            logger.error("Failed to send test email")
            
        return success
        
    finally:
        logger.info("Closing SMTP connection")
        server.quit()


if __name__ == "__main__":
    send_test_email()
