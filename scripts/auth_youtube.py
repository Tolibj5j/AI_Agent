#!/usr/bin/env python3
"""
One-time YouTube OAuth authorization script
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
import pickle


SCOPES = [
    'https://www.googleapis.com/auth/youtube.upload',
    'https://www.googleapis.com/auth/youtube',
    'https://www.googleapis.com/auth/yt-analytics.readonly'
]


def main():
    """Authorize YouTube API access"""
    
    client_secrets_file = os.getenv('YOUTUBE_CLIENT_SECRETS_FILE', 'client_secrets.json')
    
    if not os.path.exists(client_secrets_file):
        print(f"❌ Error: {client_secrets_file} not found!")
        print("   Please download it from Google Cloud Console")
        return 1
    
    creds = None
    token_file = 'youtube_token.pickle'
    
    # Try to load existing credentials
    if os.path.exists(token_file):
        with open(token_file, 'rb') as token:
            creds = pickle.load(token)
    
    # If no valid credentials, do OAuth flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing expired token...")
            creds.refresh(Request())
        else:
            print("Starting OAuth flow...")
            print("Your browser will open for authorization.")
            
            flow = InstalledAppFlow.from_client_secrets_file(
                client_secrets_file,
                SCOPES
            )
            creds = flow.run_local_server(port=8080)
        
        # Save credentials
        with open(token_file, 'wb') as token:
            pickle.dump(creds, token)
        
        print("✅ Authorization successful!")
        print(f"   Token saved to: {token_file}")
    else:
        print("✅ Valid credentials already exist")
    
    # Test the credentials
    from googleapiclient.discovery import build
    
    youtube = build('youtube', 'v3', credentials=creds)
    request = youtube.channels().list(part='snippet', mine=True)
    response = request.execute()
    
    if response.get('items'):
        channel = response['items'][0]['snippet']
        print(f"\n📺 Channel: {channel['title']}")
        print("   YouTube API access confirmed!")
    else:
        print("\n⚠️  Warning: Could not retrieve channel info")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
