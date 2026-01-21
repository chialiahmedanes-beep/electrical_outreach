# Electrical Outreach - Automated Email Campaign System

[![Python](https://img.shields.io/badge/Python-3.7%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-success.svg)]()

A complete Python automation project for collecting Algerian electrical engineering companies, generating personalized emails using AI, and sending them via Gmail.

## 🎯 Project Overview

This project automates the entire outreach workflow:
1. **Scrape** electrical engineering companies from PagesJaunes DZ
2. **Generate** personalized emails using Hugging Face AI
3. **Send** emails via Gmail SMTP

**💰 Cost:** $0 - Completely free to run!

## ✨ Features

- ✅ **Modular Architecture** - Clean, maintainable code structure
- ✅ **Production Ready** - Comprehensive error handling and logging
- ✅ **AI-Powered** - Personalized emails using Hugging Face models
- ✅ **Safe & Respectful** - Rate limiting, backups, duplicate prevention
- ✅ **Well Documented** - Extensive documentation and examples
- ✅ **Free Tier** - Uses only free APIs (Hugging Face + Gmail)

## 📁 Project Structure

```
electrical_outreach/
│
├── data/
│   └── leads.csv              # Company data and generated emails
│
├── scripts/
│   ├── scrape_leads.py        # Web scraper for company data
│   ├── generate_emails.py     # AI email generator
│   └── send_emails.py         # Gmail email sender
│
├── config/
│   └── config.py              # Configuration and credentials
│
├── utils/
│   └── helpers.py             # Utility functions
│
├── requirements.txt           # Python dependencies
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.7 or higher
- Free Hugging Face account
- Gmail account with 2-Step Verification enabled

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/electrical_outreach.git
cd electrical_outreach
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Credentials

**⚠️ IMPORTANT:** Before running any scripts, update `config/config.py` with your credentials:

#### Required Configuration:

1. **Hugging Face API Token**
   - Sign up at [Hugging Face](https://huggingface.co/)
   - Go to [Settings > Access Tokens](https://huggingface.co/settings/tokens)
   - Create a new token (read access is sufficient)
   - Update `HF_API_TOKEN` in `config/config.py`

2. **Gmail Credentials**
   - Use your Gmail address for `EMAIL_ADDRESS`
   - Generate an App Password (NOT your regular password):
     - Go to [Google Account > Security](https://myaccount.google.com/security)
     - Enable 2-Step Verification if not already enabled
     - Go to [App Passwords](https://myaccount.google.com/apppasswords)
     - Generate a new app password for "Mail"
     - Update `APP_PASSWORD` in `config/config.py`

3. **Sender Information**
   - Update `SENDER_NAME` with your name
   - Update `SENDER_COMPANY` with your company name

### 4. Run the Workflow

```bash
cd scripts

# Step 1: Scrape company data
python scrape_leads.py

# Step 2: Generate personalized emails
python generate_emails.py

# Step 3: Send emails via Gmail
python send_emails.py
```

## 📊 CSV Structure

The `leads.csv` file contains the following columns:

| Column | Description |
|--------|-------------|
| Company | Company name |
| ContactName | Contact person name (if available) |
| Email | Company email address |
| Phone | Phone number |
| Website | Company website |
| LinkedIn | LinkedIn profile URL |
| GeneratedEmail | AI-generated personalized email |
| EmailSent | Boolean flag (True if email was sent) |
| SentTimestamp | Timestamp when email was sent |

## ⚙️ Configuration Options

Edit `config/config.py` to customize:

### Scraping Settings
- `MAX_PAGES`: Maximum pages to scrape (default: 10)
- `MIN_DELAY` / `MAX_DELAY`: Delay between requests (default: 2-5 seconds)
- `REQUEST_TIMEOUT`: HTTP request timeout

### Email Generation
- `HF_MODEL`: Hugging Face model to use
- `EMAIL_PROMPT_TEMPLATE`: Customize email prompt
- `MAX_EMAIL_TOKENS`: Maximum email length
- `GENERATION_TEMPERATURE`: Creativity level (0.0-1.0)

### Email Sending
- `EMAIL_SUBJECT_TEMPLATE`: Subject line template
- `EMAIL_SEND_DELAY`: Delay between sends (default: 5 seconds)
- `MAX_EMAILS_PER_SESSION`: Safety limit per run (default: 50)

## 🛡️ Best Practices

### Web Scraping Ethics
- Respectful delays (2-5 seconds) between requests
- Follows robots.txt guidelines
- Appropriate User-Agent headers
- Error handling and retry logic

### Email Sending Safety
- Confirmation prompt before sending
- Rate limiting to avoid spam flags
- Maximum emails per session limit
- Tracks sent emails to prevent duplicates
- Uses Gmail App Passwords (more secure)

### Data Privacy
- Never commit `config/config.py` with real credentials
- Keep API tokens and passwords secure
- Respect GDPR and data protection regulations

## 🔧 Troubleshooting

### Scraping Issues
- **No companies found:** Website structure may have changed. Update CSS selectors in `scrape_leads.py`
- **Connection errors:** Check internet connection and increase `REQUEST_TIMEOUT`

### Email Generation Issues
- **503 errors:** Hugging Face model is loading. Script will wait automatically
- **Authentication errors:** Verify your `HF_API_TOKEN` is correct
- **Fallback emails:** If AI generation fails, script uses a simple template

### Email Sending Issues
- **Authentication failed:** Use an App Password, not regular Gmail password
- **SMTP errors:** Ensure 2-Step Verification is enabled on Google account
- **Emails not arriving:** Check spam folder, verify email addresses are valid

## 📝 Example Usage

```bash
# Complete workflow example
cd scripts

# 1. Scrape companies
python scrape_leads.py
# Output: Found 50 companies, saved to data/leads.csv

# 2. Generate emails
python generate_emails.py
# Output: Generated 50 personalized emails

# 3. Send emails
python send_emails.py
# Confirmation prompt appears
# Output: Sent 50 emails successfully
```

## 🆓 Cost Information

This project is designed to be **completely free**:
- **Hugging Face:** Free Inference API (rate-limited but sufficient)
- **Gmail:** Free SMTP service (daily sending limits apply)
- **Web Scraping:** No API costs

### Gmail Sending Limits
- Free Gmail accounts: ~500 emails/day
- Google Workspace: ~2,000 emails/day

## 🔄 Future Enhancements

- [ ] Add Selenium support for JavaScript-heavy pages
- [ ] Implement Google Sheets integration for tracking
- [ ] Add email templates with HTML formatting
- [ ] Create web dashboard for monitoring
- [ ] Add A/B testing for email variations
- [ ] Implement CRM integration

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

- Always comply with anti-spam laws (CAN-SPAM, GDPR, etc.)
- Obtain proper consent before sending marketing emails
- Respect website terms of service when scraping
- Use responsibly and ethically

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📧 Contact

For questions or support, please open an issue on GitHub.

## 🎓 Learning Resources

- [Hugging Face Documentation](https://huggingface.co/docs)
- [Gmail SMTP Guide](https://support.google.com/mail/answer/7126229)
- [BeautifulSoup Tutorial](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)

---

**Made with ❤️ for automating outreach workflows**
