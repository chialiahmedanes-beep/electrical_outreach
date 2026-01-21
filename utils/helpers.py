"""
Utility functions for the Electrical Outreach project.
Includes CSV handling, logging, and text formatting utilities.
"""

import csv
import logging
import os
import sys
from typing import List, Dict, Any
from datetime import datetime


def setup_logging(log_file: str, log_level: str = "INFO") -> logging.Logger:
    """
    Set up logging configuration for the project.
    
    Args:
        log_file: Path to the log file
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logger instance
    """
    # Create logs directory if it doesn't exist
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return logging.getLogger(__name__)


def read_csv(file_path: str) -> List[Dict[str, Any]]:
    """
    Read CSV file and return list of dictionaries.
    
    Args:
        file_path: Path to the CSV file
    
    Returns:
        List of dictionaries, where each dict represents a row
    
    Raises:
        FileNotFoundError: If the CSV file doesn't exist
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"CSV file not found: {file_path}")
    
    data = []
    with open(file_path, 'r', encoding='utf-8', newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            data.append(row)
    
    return data


def write_csv(data: List[Dict[str, Any]], file_path: str, fieldnames: List[str] = None) -> None:
    """
    Write list of dictionaries to CSV file.
    
    Args:
        data: List of dictionaries to write
        file_path: Path to the output CSV file
        fieldnames: Optional list of field names (column headers)
    """
    if not data:
        logging.warning("No data to write to CSV")
        return
    
    # Create directory if it doesn't exist
    directory = os.path.dirname(file_path)
    if directory and not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)
    
    # Use provided fieldnames or extract from first row
    if fieldnames is None:
        fieldnames = list(data[0].keys())
    
    with open(file_path, 'w', encoding='utf-8', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    
    logging.info(f"Successfully wrote {len(data)} rows to {file_path}")


def append_to_csv(row: Dict[str, Any], file_path: str) -> None:
    """
    Append a single row to an existing CSV file.
    
    Args:
        row: Dictionary representing the row to append
        file_path: Path to the CSV file
    """
    file_exists = os.path.exists(file_path)
    
    with open(file_path, 'a', encoding='utf-8', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=row.keys())
        
        # Write header if file is new
        if not file_exists:
            writer.writeheader()
        
        writer.writerow(row)


def format_email_prompt(template: str, contact_name: str, company: str, website: str = None) -> str:
    """
    Format the email generation prompt with company details.
    
    Args:
        template: Prompt template string
        contact_name: Name of the contact person
        company: Company name
        website: Optional company website
    
    Returns:
        Formatted prompt string
    """
    # Handle missing contact name
    if not contact_name or contact_name.strip() == "":
        contact_name = "the team"
    
    # Add website mention if available
    website_mention = ""
    if website and website.strip():
        website_mention = f"Mention their company website: {website}."
    
    # Format the template
    prompt = template.format(
        ContactName=contact_name,
        Company=company,
        website_mention=website_mention
    )
    
    return prompt


def sanitize_filename(filename: str) -> str:
    """
    Remove or replace characters that are invalid in filenames.
    
    Args:
        filename: Original filename
    
    Returns:
        Sanitized filename
    """
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename


def create_backup(file_path: str) -> str:
    """
    Create a backup copy of a file with timestamp.
    
    Args:
        file_path: Path to the file to backup
    
    Returns:
        Path to the backup file
    """
    if not os.path.exists(file_path):
        logging.warning(f"Cannot backup non-existent file: {file_path}")
        return None
    
    # Create backup filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = os.path.basename(file_path)
    name, ext = os.path.splitext(base_name)
    backup_name = f"{name}_backup_{timestamp}{ext}"
    backup_path = os.path.join(os.path.dirname(file_path), backup_name)
    
    # Copy file
    import shutil
    shutil.copy2(file_path, backup_path)
    logging.info(f"Created backup: {backup_path}")
    
    return backup_path


def validate_email(email: str) -> bool:
    """
    Basic email validation.
    
    Args:
        email: Email address to validate
    
    Returns:
        True if email appears valid, False otherwise
    """
    if not email or '@' not in email:
        return False
    
    parts = email.split('@')
    if len(parts) != 2:
        return False
    
    local, domain = parts
    if not local or not domain or '.' not in domain:
        return False
    
    return True


def clean_text(text: str) -> str:
    """
    Clean and normalize text (remove extra whitespace, etc.).
    
    Args:
        text: Text to clean
    
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text


def get_timestamp() -> str:
    """
    Get current timestamp as formatted string.
    
    Returns:
        Timestamp string in format: YYYY-MM-DD HH:MM:SS
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
