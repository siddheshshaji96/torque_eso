----------------------------------------------------
# IX Automation – README
---

---

IX Automation is a proof‑of‑concept automation tool that uses Python, Playwright, and optional Docker to process email templates from CSV files and automate UI workflows.  
This project is not intended for production use.

---

## Features

---

• CSV‑driven automation workflows  
• Playwright browser automation  
• Python backend (FastAPI-compatible)  
• React + Vite + Tailwind frontend  
• Supports both Docker and local development  
• Handles multiple languages and template IDs

---

## Project Structure

---

```
NextGen-Torque-OM-Automation/
├── Dockerfile
├── README.md
├── docker-compose.yml
├── main.py
├── mapper
│   └── language_mapper.py
├── model
│   ├── campaign.py
├── package-lock.json
├── package.json
├── pages
│   ├── base_page.py
├── repository
│   └── event_repository.py
├── requirements.txt
├── resources
│   ├── config.yaml
│   ├── csv_mapping.csv
│   ├── locales.json
├── service.py
├── services
│   └── workflow_service.py
├── ui
│   ├── README.md
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.cjs
│   ├── public
│   │   └── vite.svg
│   ├── src
│   │   ├── App.css
│   │   ├── App.jsx
│   │   ├── assets
│   │   │   ├── Logo_BMW_Group_2021.svg
│   │   ├── components
│   │   │   ├── FileUpload.jsx
│   │   ├── constants
│   │   │   └── defaults.js
│   │   ├── helpers
│   │   │   └── csvUtils.js
│   │   ├── index.css
│   │   └── main.jsx
│   ├── tailwind.config.cjs
│   └── vite.config.js
└── utils
    ├── config_manager.py
    └── progress.py
```

**Directories**  
• pages/ – UI automation logic (campaign page, content editor)  
• mapper/ – Maps language codes (EN → English, etc.)  
• services/ – login_service, workflow_service  
• utils/ – custom logger, progress tracker  
• resources/ – CSV files used by automation  
• ui/ – React + Vite frontend application

---

## Environment Variables

---

Create a `.env` file in the project root with the information in which Emarsys Instance the automation should be used (e.g. bmw_sandbox, bmw_eso_int):

```
SANDBOX=your_account_name_here
```

---

# Development Guide

Below are the two supported development workflows:

1. Local Development (Python + Node)
2. Docker Development

You can choose whichever fits your needs.

====================================================

# OPTION 1 — Local Development (Run Without Docker)

====================================================

This method runs Python, Playwright, and React directly on your system.

---

## Prerequisites

---

• Python 3.11+  
• Node.js 20+   
• Linux users: curl, wget, gnupg, vim

---

## Backend Setup (Python + Playwright)

---

1. Create and activate virtual environment  
   macOS / Linux:

```
python -m venv venv
source venv/bin/activate
```

Windows:

```
python -m venv venv
venv\Scripts\activate
```

2. Install Python dependencies

```
pip install --upgrade pip
pip install -r requirements.txt
```

3. Install Playwright browsers

```
playwright install
```

Linux users may need:

```
playwright install-deps
```

4. Start backend server

macOS / Linux:

```
uvicorn service:app --reload
```

Windows:

```
uvicorn service:app
```

Backend runs at:  
http://localhost:8000

---

## Frontend Setup (React + Vite + Tailwind)

---

1. Go to the UI directory

```
cd ui
```

2. Install dependencies

```
npm install
```

3. Start development server

```
npm run dev
```

Frontend runs at:  
http://localhost:5173

Ensure backend is already running.

---

## Configuration

---

Please don't change in the following list of configs

```
* base_url: url to start page.
* login_url: url to login page.
* sso_enabled: true if sso ogin is enabled for the account, otherwise false.
* campaign_page_url: the url to campaign page.
* timeouts:
*   "refresh_wait": refresh waiting time for translations
* retry_attempts: 100
* headless: False: true to start playwright in headless mode, not to be used when sso is enabled
* db_source: path to local db
* default_language_profile: used for AI translations
* provider: "playwright" # or "api"
* csv_mapping_file: Campaign mapping
```

Use the following configs to control the automation

```
* data_source: the path to csv file for translation
* csv_delimiter: ","
* locale_mapper: the path to the locale mapping data
* debug: true if in debug mode (No UI), otherwise false
* overwrite_existing_translations: true to overwite existing content for a translation, otherwise false to add only non existing translations

```

---

## Running Automation Scripts Locally

---

Execute CSV automation:
Go to config.yaml and change "debug" to true

```
python main.py --csv_file resources/csv_mapping.csv --ids en_master_template_name --languages de-DE
```

Parameters can be repeated:

```
--languages EN --languages DE --ids TEMPLATE_1 --ids TEMPLATE_2
```

====================================================

# OPTION 2 — Docker Development

====================================================

This method uses Docker for isolated development.

---

## Prerequisites

---

• Docker installed  
• Docker Compose installed

---

## Build the Docker image

---

```
docker build -t ix-automation:latest .
```

---

## Start the application

---

```
docker-compose up --build
```

---

## Run a custom CSV automation

---

```
docker-compose run ix-automation python main.py --csv_path /resources/csv_mapping.csv
```

---

## Run container interactively

---

```
docker run -it --rm ix-automation
```

---

## Docker Usage Examples

---

Run default CSV:

```
docker run -v /absolute/path/resources:/csv ix-automation python main.py --csv_file /csv/email_templates.csv
```

Run with custom parameters:

```
docker run -v /absolute/path/resources:/csv ix-automation python main.py \
  --csv_file /csv/email_templates.csv \
  --languages EN --languages DE \
  --ids TEMPLATE_ID_1 --ids TEMPLATE_ID_2
```

---

## Docker Cleanup Commands

---

Remove all containers:

```
docker rm -f $(docker ps -aq)
```

Clean build cache and unused data:

```
docker builder prune -af
docker system prune -af
```

---

# Usage Summary

---

Backend:
http://localhost:8000

Frontend:
http://localhost:5173

Automation script:

```
python main.py --csv_file <path> --languages <code> --ids <template>
```

---

# Architecture Overview

---

Automation Flow:

1. CSV file loaded
2. main.py parses file
3. Playwright launches browser (headless or visible)
4. Login service authenticates
5. Workflow service updates templates
6. Logger records progress
7. SQLite3 stores the status of each event

Frontend Flow:

1. User uploads CSV
2. API call to backend
3. Backend processes CSV
4. Frontend displays job status

---

# Final Notes

---

• This project is a POC and not production‑ready  
• Playwright installation is required for local development  
• Docker workflow isolates all dependencies for easier setup
