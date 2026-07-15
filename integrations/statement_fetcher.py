import json
import io
import csv
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

TOKEN_PATH = r'E:\Downloads\--ANTIGRAVITY store\pro-0001_Legal-DevOps_Infrastructure\PROJECT\LEGAL_DEVOPS\scripts\token.json'
SPREADSHEET_ID = '16iCL2yyEV2ar1oTckp9VMpM8f59cLc0G7hVHMajA2ug'

def fetch_statement_as_json():
    """Fetches bank statement from Google Sheets and converts to AccounIDE JSON format."""
    try:
        with open(TOKEN_PATH, 'r') as f:
            token_data = json.load(f)
    except FileNotFoundError:
        print(f"Error: Token file not found at {TOKEN_PATH}")
        return []

    creds = Credentials(
        token=token_data['token'],
        refresh_token=token_data.get('refresh_token'),
        token_uri=token_data.get('token_uri'),
        client_id=token_data.get('client_id'),
        client_secret=token_data.get('client_secret'),
        scopes=token_data.get('scopes')
    )
    
    drive_service = build('drive', 'v3', credentials=creds)
    
    # Export as CSV
    request = drive_service.files().export_media(fileId=SPREADSHEET_ID, mimeType='text/csv')
    fh = io.BytesIO()
    downloader = MediaIoBaseDownload(fh, request)
    done = False
    while not done:
        status, done = downloader.next_chunk()
    
    csv_content = fh.getvalue().decode('utf-8')
    reader = csv.DictReader(io.StringIO(csv_content))
    
    transactions = []
    for row in reader:
        # Assuming the CSV has columns: Date, Description, Amount, Counterparty
        try:
            tx = {
                "id": row.get("ID", ""),
                "date": row.get("Date", ""),
                "amount": float(row.get("Amount", 0)),
                "type": row.get("Type", "receipt"), # 'receipt' or 'payment'
                "counterparty": row.get("Counterparty", ""),
                "description": row.get("Description", "")
            }
            if tx["id"]:
                transactions.append(tx)
        except ValueError:
            pass # Skip invalid rows
            
    return transactions

if __name__ == '__main__':
    data = fetch_statement_as_json()
    print(json.dumps(data, indent=2, ensure_ascii=False))
