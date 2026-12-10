"""
YouTube Agent: Uploads videos to YouTube with scheduling
"""
import os
import pickle
from pathlib import Path
from typing import Dict, Optional
from datetime import datetime, timedelta

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload


class YouTubeAgent:
    """
    Responsible for uploading videos to YouTube.
    Handles OAuth, metadata, thumbnails, and scheduling.
    """
    
    def __init__(self, db, config: dict):
        self.db = db
        self.config = config
        
        # OAuth token file
        self.token_file = 'youtube_token.pickle'
        self.youtube = None
        
        # Try to authenticate
        try:
            self._authenticate()
        except Exception as e:
            self.db.log_event('WARNING', 'youtube_agent', f'Authentication failed: {e}')
    
    def _authenticate(self):
        """Authenticate with YouTube API"""
        
        creds = None
        
        # Load existing credentials
        if os.path.exists(self.token_file):
            with open(self.token_file, 'rb') as token:
                creds = pickle.load(token)
        
        # Refresh if expired
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            with open(self.token_file, 'wb') as token:
                pickle.dump(creds, token)
        
        if creds and creds.valid:
            self.youtube = build('youtube', 'v3', credentials=creds)
            self.db.log_event('INFO', 'youtube_agent', 'YouTube authenticated')
        else:
            self.db.log_event('ERROR', 'youtube_agent', 'No valid YouTube credentials')
    
    def upload_video(
        self,
        video_id: int,
        video_path: str,
        thumbnail_path: Optional[str] = None
    ) -> Optional[str]:
        """
        Upload video to YouTube with scheduling.
        Returns YouTube video ID if successful.
        """
        
        if not self.youtube:
            self.db.log_event('ERROR', 'youtube_agent', 'YouTube not authenticated')
            return None
        
        video = self.db.get_video(video_id)
        
        # Prepare metadata
        audience = os.getenv('AUDIENCE', 'kids')
        
        body = {
            'snippet': {
                'title': video['title'],
                'description': video['description'],
                'tags': video['tags'].split(',') if video['tags'] else [],
                'categoryId': self.config['youtube']['category_id'],
                'defaultLanguage': self.config['youtube']['default_language'],
            },
            'status': {
                'privacyStatus': 'private',  # Will schedule for publishing
                'selfDeclaredMadeForKids': (audience == 'kids'),
                'containsSyntheticMedia': True,  # AI-generated content
            }
        }
        
        # Set publish time
        publish_time = self._calculate_publish_time(video['format'])
        body['status']['publishAt'] = publish_time
        
        self.db.log_event('INFO', 'youtube_agent', f'Uploading video {video_id} to YouTube')
        
        try:
            # Create media upload
            media = MediaFileUpload(
                video_path,
                chunksize=self.config['youtube']['upload']['chunk_size'],
                resumable=True,
                mimetype='video/mp4'
            )
            
            # Upload video
            request = self.youtube.videos().insert(
                part='snippet,status',
                body=body,
                media_body=media
            )
            
            response = None
            while response is None:
                status, response = request.next_chunk()
                if status:
                    progress = int(status.progress() * 100)
                    self.db.log_event('INFO', 'youtube_agent', f'Upload {progress}%')
            
            youtube_id = response['id']
            
            # Upload thumbnail if provided
            if thumbnail_path and os.path.exists(thumbnail_path):
                self._upload_thumbnail(youtube_id, thumbnail_path)
            
            self.db.log_event('INFO', 'youtube_agent', f'Video uploaded: {youtube_id}')
            
            return youtube_id
        
        except Exception as e:
            self.db.log_event('ERROR', 'youtube_agent', f'Upload failed: {e}')
            return None
    
    def _upload_thumbnail(self, youtube_id: str, thumbnail_path: str):
        """Upload thumbnail for video"""
        
        try:
            self.youtube.thumbnails().set(
                videoId=youtube_id,
                media_body=MediaFileUpload(thumbnail_path)
            ).execute()
            
            self.db.log_event('INFO', 'youtube_agent', f'Thumbnail uploaded for {youtube_id}')
        
        except Exception as e:
            self.db.log_event('WARNING', 'youtube_agent', f'Thumbnail upload failed: {e}')
    
    def _calculate_publish_time(self, format: str) -> str:
        """Calculate when to publish video"""
        
        # Get configured publish time
        publish_time_str = os.getenv('PUBLISH_TIME_UTC', '15:00')
        hour, minute = map(int, publish_time_str.split(':'))
        
        # Find next available slot
        now = datetime.utcnow()
        publish_date = now + timedelta(days=3)  # 3 days buffer
        
        publish_datetime = datetime(
            publish_date.year,
            publish_date.month,
            publish_date.day,
            hour,
            minute,
            0
        )
        
        # Format for YouTube API (RFC 3339)
        return publish_datetime.strftime('%Y-%m-%dT%H:%M:%S.000Z')
    
    def verify_upload(self, youtube_id: str) -> Dict:
        """Verify video was uploaded successfully"""
        
        try:
            response = self.youtube.videos().list(
                part='status,snippet',
                id=youtube_id
            ).execute()
            
            if not response['items']:
                return {'success': False, 'reason': 'Video not found'}
            
            video = response['items'][0]
            upload_status = video['status']['uploadStatus']
            
            if upload_status == 'processed':
                return {
                    'success': True,
                    'status': upload_status,
                    'privacy': video['status']['privacyStatus']
                }
            else:
                return {
                    'success': False,
                    'reason': f'Upload status: {upload_status}'
                }
        
        except Exception as e:
            return {'success': False, 'reason': str(e)}
