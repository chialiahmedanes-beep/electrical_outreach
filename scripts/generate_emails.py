"""
Email generation script using Hugging Face Inference API.
Generates personalized emails for each lead in the CSV file.
"""

import sys
import os
import time
import logging
from typing import Dict, Optional

import pandas as pd
import requests
import urllib3

# Disable SSL warnings for corporate proxies
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Add parent directory to path to import config and utils
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import config
from utils import helpers


# Set up logging
logger = helpers.setup_logging(config.LOG_FILE, config.LOG_LEVEL)


def generate_email_with_hf(prompt: str, max_retries: int = 3) -> Optional[str]:
    """
    Generate email text using Hugging Face Inference API.
    
    Args:
        prompt: The prompt to send to the model
        max_retries: Number of retry attempts on failure
    
    Returns:
        Generated email text, or None if failed
    """
    headers = {
        "Authorization": f"Bearer {config.HF_API_TOKEN}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": config.MAX_EMAIL_TOKENS,
            "temperature": config.GENERATION_TEMPERATURE,
            "top_p": 0.9,
            "do_sample": True,
            "return_full_text": False
        }
    }
    
    for attempt in range(max_retries):
        try:
            logger.info(f"Calling Hugging Face API (attempt {attempt + 1}/{max_retries})")
            
            response = requests.post(
                config.HF_API_URL,
                headers=headers,
                json=payload,
                timeout=30,
                verify=False  # Disable SSL verification for corporate proxies
            )
            
            # Handle model loading (503 error)
            if response.status_code == 503:
                error_data = response.json()
                if "estimated_time" in error_data:
                    wait_time = error_data["estimated_time"]
                    logger.info(f"Model is loading, waiting {wait_time} seconds...")
                    time.sleep(wait_time + 2)
                    continue
            
            response.raise_for_status()
            
            result = response.json()
            
            # Extract generated text
            if isinstance(result, list) and len(result) > 0:
                generated_text = result[0].get("generated_text", "")
            elif isinstance(result, dict):
                generated_text = result.get("generated_text", "")
            else:
                generated_text = str(result)
            
            # Clean up the generated text
            generated_text = helpers.clean_text(generated_text)
            
            logger.info("Successfully generated email")
            return generated_text
            
        except requests.exceptions.RequestException as e:
            logger.warning(f"Error calling Hugging Face API: {e}")
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 3
                logger.info(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                logger.error(f"Failed to generate email after {max_retries} attempts")
                return None
        
        except Exception as e:
            logger.error(f"Unexpected error: {e}", exc_info=True)
            return None
    
    return None


def generate_email_for_lead(lead: Dict[str, str]) -> str:
    """
    Generate a personalized email for a single lead.
    
    Args:
        lead: Dictionary containing lead information
    
    Returns:
        Generated email text
    """
    company = lead.get('Company', 'your company')
    contact_name = lead.get('ContactName', '')
    website = lead.get('Website', '')
    
    # Format the prompt
    prompt = helpers.format_email_prompt(
        config.EMAIL_PROMPT_TEMPLATE,
        contact_name,
        company,
        website
    )
    
    logger.info(f"Generating email for: {company}")
    logger.debug(f"Prompt: {prompt}")
    
    # Generate email
    email_text = generate_email_with_hf(prompt)
    
    if not email_text:
        # Fallback to a simple template if generation fails
        logger.warning(f"Using fallback template for {company}")
        email_text = create_fallback_email(contact_name, company, website)
    
    return email_text


def create_fallback_email(contact_name: str, company: str, website: str = None) -> str:
    """
    Create a simple fallback email template when AI generation fails.
    
    Args:
        contact_name: Name of the contact
        company: Company name
        website: Optional website URL
    
    Returns:
        Fallback email text
    """
    greeting = f"Dear {contact_name}," if contact_name else "Dear Team,"
    
    website_line = ""
    if website:
        website_line = f"\n\nI came across {company}'s website ({website}) and was impressed by your work."
    
    email = f"""{greeting}

I hope this message finds you well.{website_line}

I wanted to reach out to introduce our service: automation of electrical studies. Our solution helps engineering firms like {company} save time, reduce errors, and improve accuracy in their electrical design processes.

Would you be interested in a brief 15-minute demo call to see how we can help streamline your workflow?

Looking forward to hearing from you.

Best regards,
{config.SENDER_NAME}
{config.SENDER_COMPANY}"""
    
    return email


def process_leads_csv(input_path: str, output_path: str = None) -> None:
    """
    Process all leads in CSV and generate emails for each.
    
    Args:
        input_path: Path to input CSV file
        output_path: Path to output CSV file (defaults to same as input)
    """
    if output_path is None:
        output_path = input_path
    
    # Create backup of original file
    if os.path.exists(input_path):
        helpers.create_backup(input_path)
    
    # Read CSV
    logger.info(f"Reading leads from: {input_path}")
    
    try:
        df = pd.read_csv(input_path, encoding='utf-8')
    except FileNotFoundError:
        logger.error(f"CSV file not found: {input_path}")
        raise
    
    logger.info(f"Found {len(df)} leads to process")
    
    # Add GeneratedEmail column if it doesn't exist
    if 'GeneratedEmail' not in df.columns:
        df['GeneratedEmail'] = ''
    
    # Process each lead
    successful = 0
    failed = 0
    
    for index, row in df.iterrows():
        # Skip if email already generated
        if pd.notna(row.get('GeneratedEmail')) and row.get('GeneratedEmail').strip():
            logger.info(f"Skipping {row.get('Company')} - email already generated")
            continue
        
        try:
            # Generate email
            email_text = generate_email_for_lead(row.to_dict())
            
            # Update dataframe
            df.at[index, 'GeneratedEmail'] = email_text
            successful += 1
            
            logger.info(f"[OK] Generated email for {row.get('Company')} ({successful}/{len(df)})")
            
            # Save progress after each generation (in case of interruption)
            df.to_csv(output_path, index=False, encoding='utf-8')
            
            # Small delay between API calls
            time.sleep(1)
            
        except Exception as e:
            logger.error(f"[FAILED] Failed to generate email for {row.get('Company')}: {e}")
            failed += 1
            continue
    
    # Final save
    df.to_csv(output_path, index=False, encoding='utf-8')
    
    # Print summary
    logger.info("\n" + "="*60)
    logger.info("EMAIL GENERATION SUMMARY")
    logger.info("="*60)
    logger.info(f"Total leads processed: {len(df)}")
    logger.info(f"Emails generated successfully: {successful}")
    logger.info(f"Failed generations: {failed}")
    logger.info(f"Updated CSV saved to: {output_path}")
    logger.info("="*60)


def main():
    """
    Main function to run email generation.
    """
    logger.info("="*60)
    logger.info("ELECTRICAL OUTREACH - EMAIL GENERATOR")
    logger.info("="*60)
    
    # Check if API token is configured
    if config.HF_API_TOKEN == "YOUR_HUGGING_FACE_API_TOKEN_HERE":
        logger.error("ERROR: Hugging Face API token not configured!")
        logger.error("Please update HF_API_TOKEN in config/config.py")
        return
    
    try:
        process_leads_csv(config.LEADS_CSV_PATH)
        
    except Exception as e:
        logger.error(f"Error in email generation: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
