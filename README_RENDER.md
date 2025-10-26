
# Cosqool Telegram Bot - Ready for Render.com

This package contains a ready-to-deploy Telegram bot for Cosqool that supports Arabic + English replies,
smart fuzzy course matching, inline buttons, spam filtering, and welcome messages.

## Files
- `bot.py` - Main bot code (loads TELEGRAM_TOKEN from environment variable)
- `course_titles.json` - Course title -> link mapping (already included)
- `requirements.txt` - Python dependencies

## Deployment on Render.com (recommended)
1. Push this project to a GitHub repository.
2. Create a Render account and connect GitHub.
3. Create a **New Web Service** on Render:
   - Environment: Python 3
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python bot.py`
4. Add an environment variable in Render settings:
   - `TELEGRAM_TOKEN` = your_new_bot_token_here
5. Deploy. The bot will start and run 24/7.

## Local testing
Install requirements and run locally:
```
pip install -r requirements.txt
python bot.py
```
Make sure to set `TELEGRAM_TOKEN` in your environment before running locally.

## Important
- Do NOT put your Telegram token into the repo or share it publicly.
- To update courses: edit `course_titles.json` or run your scraping script locally and upload the new file.
