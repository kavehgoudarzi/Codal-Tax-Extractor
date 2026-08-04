# 📊 Codal Tax Extractor & Financial ETL Pipeline

An automated data pipeline designed to scrape, render, parse, and rank financial statement figures (specifically corporate tax contributions) from **Codal** (the financial reporting system of the Iranian Stock Market).

## 🚀 Key Features

- **WAF & Bot-Detection Evasion:** Uses `playwright-stealth` with realistic user fingerprints and dynamic delays to bypass aggressive rate-limiting and Web Application Firewalls.
- **Robust Local Storage:** Downloads and caches fully rendered HTML files locally to prevent server overloads and handle single-page application (SPA) rendering.
- **Direct Data Extraction:** Targeted JSON parsing (`var datasource = {...}`) embedded inside document structures, avoiding fragile HTML DOM selectors.
- **Automated Data Cleaning:** Normalizes Persian/Arabic character variations, converts parentheses/strings into integers, and scales values to **Billion Tomans**.
- **n8n Orchestration Ready:** Easily automated locally via n8n workflows using local Docker containers.

## 🛠️ Tech Stack & Dependencies

- **Language:** Python 3.9+
- **Browser Automation:** Playwright, Playwright-Stealth
- **Data Manipulation:** Pandas
- **Orchestration (Optional):** n8n (Docker-hosted)

## 📁 Repository Structure

```text
├── download_codal.py       # Playwright stealth crawler for Codal statements
├── extract_taxes.py        # JSON target parser for tax figures
├── format_csv.py           # Unit conversion & top-down ranking engine
├── Companies.csv           # Input target list of companies
└── Companies_Billion_Toman.csv  # Final output ranked by highest tax figures
