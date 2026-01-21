# Configuration Template

# IMPORTANT: This is a template file. Copy this to config.py and fill in your credentials.
# DO NOT commit config.py with real credentials to version control!

# See CONFIGURATION_CHECKLIST.md for detailed setup instructions.

import os

# ============================================================================
# HUGGING FACE API CONFIGURATION
# ============================================================================
HF_API_TOKEN = "YOUR_HUGGING_FACE_API_TOKEN_HERE"
HF_MODEL = "mistralai/Mistral-7B-Instruct-v0.2"
HF_API_URL = f"https://api-inference.huggingface.co/models/{HF_MODEL}"

# ============================================================================
# GMAIL CONFIGURATION
# ============================================================================
EMAIL_ADDRESS = "your.email@gmail.com"
APP_PASSWORD = "your_app_password_here"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# ============================================================================
# SENDER INFORMATION
# ============================================================================
SENDER_NAME = "Your Name"
SENDER_COMPANY = "Your Company"

# ============================================================================
# FILE PATHS
# ============================================================================
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
LEADS_CSV_PATH = os.path.join(DATA_DIR, "leads.csv")

# ============================================================================
# SCRAPING CONFIGURATION
# ============================================================================
BASE_URL = "https://www.pagesjaunes-dz.com"
SEARCH_QUERY = "bureau d'étude électrique"
MIN_DELAY = 2
MAX_DELAY = 5
MAX_PAGES = 10
REQUEST_TIMEOUT = 10
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# ============================================================================
# EMAIL GENERATION CONFIGURATION
# ============================================================================
EMAIL_PROMPT_TEMPLATE = """Write a short, professional, friendly email for {ContactName} at {Company}.
Introduce our service: automation of electrical studies.
Highlight benefits: saving time, reducing errors, and improving accuracy.
{website_mention}
End with a polite invitation for a 15-minute demo call.

Keep the email concise (under 150 words) and professional."""

MAX_EMAIL_TOKENS = 300
GENERATION_TEMPERATURE = 0.7

# ============================================================================
# EMAIL SENDING CONFIGURATION
# ============================================================================
EMAIL_SUBJECT_TEMPLATE = "Automate Electrical Studies for {Company}"
EMAIL_SEND_DELAY = 5
MAX_EMAILS_PER_SESSION = 50

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================
LOG_DIR = os.path.join(PROJECT_ROOT, "logs")
LOG_FILE = os.path.join(LOG_DIR, "outreach.log")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_LEVEL = "INFO"
