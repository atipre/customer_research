# Google Sheets Setup Instructions

## 1. Enable Google Sheets API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the Google Sheets API:
   - Go to **APIs & Services** > **Library**
   - Search for "Google Sheets API"
   - Click **Enable**

## 2. Create Service Account Credentials

1. Go to **APIs & Services** > **Credentials**
2. Click **Create Credentials** > **Service Account**
3. Fill in service account details:
   - Name: `pharmacy-scraper`
   - Description: `MCP agent for pharmacy data scraping`
4. Click **Create and Continue**
5. Skip role assignment (click **Continue**)
6. Click **Done**

## 3. Generate JSON Key

1. Find your service account in the credentials list
2. Click the email address to open details
3. Go to **Keys** tab
4. Click **Add Key** > **Create New Key**
5. Select **JSON** format
6. Click **Create**
7. Save the downloaded file as `credentials.json` in your project root

## 4. Test Authentication

Run the test script to verify setup:

```bash
cd /Users/adityatipre/Desktop/agent
source venv/bin/activate
python3 test_google_sheets.py
```

## 5. Usage Examples

### Create New Sheet
```json
{
  "tool": "create_pharmacy_sheet",
  "arguments": {
    "sheet_name": "Pharmacy Prospects 2024"
  }
}
```

### Scrape Single Pharmacy
```json
{
  "tool": "scrape_pharmacy_to_sheet", 
  "arguments": {
    "website_url": "https://savewaypharmacy.com/",
    "spreadsheet_id": "your-sheet-id-here"
  }
}
```

### Bulk Scrape Multiple Pharmacies
```json
{
  "tool": "bulk_scrape_pharmacies",
  "arguments": {
    "website_urls": [
      "https://savewaypharmacy.com/",
      "https://highcreekpharmacy.com/",
      "https://bremorx.com/"
    ],
    "sheet_name": "Bulk Pharmacy Scraping"
  }
}
```

## Troubleshooting

- **File not found error**: Ensure `credentials.json` is in project root
- **Permission denied**: Make sure the Google Sheets API is enabled
- **Authentication error**: Delete `token.json` and re-authenticate 