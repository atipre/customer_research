import os
import json
from typing import List, Dict, Any, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import logging

logger = logging.getLogger(__name__)

class GoogleSheetsClient:
    """Google Sheets API client for pharmacy data management"""
    
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    
    def __init__(self, credentials_file: str = "credentials.json", token_file: str = "token.json"):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Sheets API"""
        creds = None
        
        # Load existing token
        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(self.token_file, self.SCOPES)
        
        # If no valid credentials, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_file):
                    raise FileNotFoundError(
                        f"Google credentials file '{self.credentials_file}' not found. "
                        "Please download it from Google Cloud Console."
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save credentials for next run
            with open(self.token_file, 'w') as token:
                token.write(creds.to_json())
        
        self.service = build('sheets', 'v4', credentials=creds)
    
    def create_pharmacy_sheet(self, sheet_name: str = "Pharmacy Prospects") -> str:
        """Create a new Google Sheet with pharmacy data headers"""
        
        headers = [
            "Name",
            "Website", 
            "Number of locations",
            "Location",
            "Store",
            "Store Hours",
            "Treatments/Therapeutic",
            "Services Offered", 
            "States",
            "Additional Notes",
            "People"
        ]
        
        # Create new spreadsheet
        spreadsheet = {
            'properties': {
                'title': sheet_name
            },
            'sheets': [{
                'properties': {
                    'title': 'Potential Clients',
                    'gridProperties': {
                        'rowCount': 1000,
                        'columnCount': len(headers)
                    }
                }
            }]
        }
        
        result = self.service.spreadsheets().create(body=spreadsheet).execute()
        spreadsheet_id = result['spreadsheetId']
        
        # Add headers
        self.update_range(
            spreadsheet_id,
            'Potential Clients!A1:K1',
            [headers]
        )
        
        # Format headers
        self._format_headers(spreadsheet_id, len(headers))
        
        logger.info(f"Created new sheet: {sheet_name} with ID: {spreadsheet_id}")
        return spreadsheet_id
    
    def _format_headers(self, spreadsheet_id: str, num_columns: int):
        """Format header row with bold text and background color"""
        
        requests = [{
            'repeatCell': {
                'range': {
                    'sheetId': 0,
                    'startRowIndex': 0,
                    'endRowIndex': 1,
                    'startColumnIndex': 0,
                    'endColumnIndex': num_columns
                },
                'cell': {
                    'userEnteredFormat': {
                        'backgroundColor': {
                            'red': 0.9,
                            'green': 0.9,
                            'blue': 0.9
                        },
                        'textFormat': {
                            'bold': True
                        }
                    }
                },
                'fields': 'userEnteredFormat(backgroundColor,textFormat)'
            }
        }]
        
        body = {'requests': requests}
        self.service.spreadsheets().batchUpdate(
            spreadsheetId=spreadsheet_id,
            body=body
        ).execute()
    
    def append_pharmacy_data(self, spreadsheet_id: str, pharmacy_data: Dict[str, Any]) -> bool:
        """Append pharmacy data to the sheet"""
        
        # Convert pharmacy data to row format matching CSV structure
        row = [
            pharmacy_data.get('name', ''),
            pharmacy_data.get('website', ''),
            str(pharmacy_data.get('num_locations', '')),
            pharmacy_data.get('locations', ''),
            pharmacy_data.get('store_type', ''),
            pharmacy_data.get('hours', ''),
            pharmacy_data.get('treatments', ''),
            pharmacy_data.get('services', ''),
            pharmacy_data.get('states', ''),
            pharmacy_data.get('additional_notes', ''),
            pharmacy_data.get('people', '')
        ]
        
        try:
            result = self.service.spreadsheets().values().append(
                spreadsheetId=spreadsheet_id,
                range='Potential Clients!A:K',
                valueInputOption='USER_ENTERED',
                body={'values': [row]}
            ).execute()
            
            logger.info(f"Added pharmacy: {pharmacy_data.get('name', 'Unknown')}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding pharmacy data: {e}")
            return False
    
    def update_range(self, spreadsheet_id: str, range_name: str, values: List[List]) -> bool:
        """Update specific range in the sheet"""
        try:
            result = self.service.spreadsheets().values().update(
                spreadsheetId=spreadsheet_id,
                range=range_name,
                valueInputOption='USER_ENTERED',
                body={'values': values}
            ).execute()
            
            return True
            
        except Exception as e:
            logger.error(f"Error updating range {range_name}: {e}")
            return False
    
    def get_sheet_data(self, spreadsheet_id: str, range_name: str = 'Potential Clients!A:K') -> List[List]:
        """Get existing data from sheet"""
        try:
            result = self.service.spreadsheets().values().get(
                spreadsheetId=spreadsheet_id,
                range=range_name
            ).execute()
            
            return result.get('values', [])
            
        except Exception as e:
            logger.error(f"Error getting sheet data: {e}")
            return [] 