# Quick Start Guide - Electrical Outreach

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies (2 minutes)

```bash
cd C:\Users\lmontes\.gemini\antigravity\scratch\electrical_outreach
pip install -r requirements.txt
```

### Step 2: Configure Credentials (5 minutes)

Open `config/config.py` and update:

1. **Hugging Face Token** → Get from https://huggingface.co/settings/tokens
2. **Gmail Address** → Your Gmail email
3. **App Password** → Generate at https://myaccount.google.com/apppasswords
4. **Your Name** → For email signature
5. **Company Name** → For email signature

### Step 3: Run the Scripts (10 minutes)

```bash
cd scripts

# 1. Scrape companies
python scrape_leads.py

# 2. Generate emails
python generate_emails.py

# 3. Send emails
python send_emails.py
```

---

## 📋 What You Need

- [ ] Python 3.7+ installed
- [ ] Free Hugging Face account
- [ ] Gmail account with 2-Step Verification enabled
- [ ] Internet connection

---

## 🎯 What Each Script Does

| Script | Purpose | Output |
|--------|---------|--------|
| `scrape_leads.py` | Finds electrical companies in Algeria | `data/leads.csv` |
| `generate_emails.py` | Creates personalized emails with AI | Updates CSV with emails |
| `send_emails.py` | Sends emails via Gmail | Tracks sent status |

---

## ⚠️ Important Notes

- **First time?** Start with the sample data in `data/leads.csv` to test
- **Credentials missing?** Check `CONFIGURATION_CHECKLIST.md`
- **Errors?** Look at `logs/outreach.log` for details
- **Free tier limits:** ~500 emails/day with Gmail

---

## 📚 Full Documentation

- **Detailed Guide:** [README.md](file:///C:/Users/lmontes/.gemini/antigravity/scratch/electrical_outreach/README.md)
- **Configuration Help:** [CONFIGURATION_CHECKLIST.md](file:///C:/Users/lmontes/.gemini/antigravity/brain/44d34e58-e24f-4670-abe8-bf5bd8781fc7/CONFIGURATION_CHECKLIST.md)
- **Project Overview:** [walkthrough.md](file:///C:/Users/lmontes/.gemini/antigravity/brain/44d34e58-e24f-4670-abe8-bf5bd8781fc7/walkthrough.md)

---

**Ready to go!** Just configure your credentials and run the scripts. 🎉
