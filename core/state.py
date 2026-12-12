"""
State machine for video processing workflow
"""
from enum import Enum
from typing import Optional, Callable, Dict
from datetime import datetime


class VideoStatus(Enum):
    """Video processing states"""
    PLANNED = "PLANNED"
    TOPIC_OK = "TOPIC_OK"
    SCRIPT_OK = "SCRIPT_OK"
    IMAGES_OK = "IMAGES_OK"
    VOICE_OK = "VOICE_OK"
    VIDEO_OK = "VIDEO_OK"
    QC_PASS = "QC_PASS"
    QC_FIX = "QC_FIX"
    UPLOADED = "UPLOADED"
    SCHEDULED = "SCHEDULED"
    PUBLISHED = "PUBLISHED"
    ANALYZED = "ANALYZED"
    FAILED = "FAILED"
    REJECTED = "REJECTED"
    SKIPPED = "SKIPPED"
    ARCHIVED = "ARCHIVED"  # Soft-deleted failed videos


class StateMachine:
    """
    State machine that orchestrates video processing workflow.
    Ensures idempotent operations and proper state transitions.
    """
    
    # Define valid state transitions
    TRANSITIONS = {
        VideoStatus.PLANNED: [VideoStatus.TOPIC_OK, VideoStatus.FAILED],
        VideoStatus.TOPIC_OK: [VideoStatus.SCRIPT_OK, VideoStatus.FAILED],
        VideoStatus.SCRIPT_OK: [VideoStatus.IMAGES_OK, VideoStatus.FAILED],
        VideoStatus.IMAGES_OK: [VideoStatus.VOICE_OK, VideoStatus.FAILED],
        VideoStatus.VOICE_OK: [VideoStatus.VIDEO_OK, VideoStatus.FAILED],
        VideoStatus.VIDEO_OK: [VideoStatus.QC_PASS, VideoStatus.QC_FIX, VideoStatus.REJECTED],
        VideoStatus.QC_FIX: [VideoStatus.IMAGES_OK, VideoStatus.REJECTED],  # retry from images
        VideoStatus.QC_PASS: [VideoStatus.UPLOADED, VideoStatus.FAILED],
        VideoStatus.UPLOADED: [VideoStatus.SCHEDULED, VideoStatus.FAILED],
        VideoStatus.SCHEDULED: [VideoStatus.PUBLISHED, VideoStatus.FAILED],
        VideoStatus.PUBLISHED: [VideoStatus.ANALYZED],
        VideoStatus.ANALYZED: [],  # terminal state
        VideoStatus.FAILED: [VideoStatus.PLANNED],  # can retry from beginning
        VideoStatus.REJECTED: [],  # terminal state
        VideoStatus.SKIPPED: []  # terminal state
    }
    
    def __init__(self, db):
        self.db = db
    
    def can_transition(self, current_status: str, next_status: str) -> bool:
        """Check if transition is valid"""
        try:
            current = VideoStatus(current_status)
            next_state = VideoStatus(next_status)
            return next_state in self.TRANSITIONS.get(current, [])
        except ValueError:
            return False
    
    def transition(self, video_id: int, next_status: str, error: Optional[str] = None) -> bool:
        """
        Transition video to next status.
        Returns True if transition was successful.
        """
        video = self.db.get_video(video_id)
        if not video:
            return False
        
        current_status = video['status']
        
        if not self.can_transition(current_status, next_status):
            self.db.log_event(
                'ERROR',
                'state_machine',
                f'Invalid transition for video {video_id}: {current_status} -> {next_status}'
            )
            return False
        
        # Update video status
        update_data = {
            'status': next_status,
            'updated_at': datetime.utcnow().isoformat()
        }
        
        if error:
            update_data['last_error'] = error
            update_data['attempts'] = video.get('attempts', 0) + 1
        
        self.db.update_video(video_id, **update_data)
        
        self.db.log_event(
            'INFO',
            'state_machine',
            f'Video {video_id} transitioned: {current_status} -> {next_status}'
        )
        
        return True
    
    def get_next_pending_video(self) -> Optional[int]:
        """Get the next video that needs processing (excluding FAILED and ARCHIVED)"""
        
        # Priority order of statuses to process
        priority_statuses = [
            VideoStatus.PLANNED.value,
            VideoStatus.TOPIC_OK.value,
            VideoStatus.SCRIPT_OK.value,
            VideoStatus.IMAGES_OK.value,
            VideoStatus.VOICE_OK.value,
            VideoStatus.VIDEO_OK.value,
            VideoStatus.QC_FIX.value,
            VideoStatus.QC_PASS.value,
            VideoStatus.UPLOADED.value,
        ]
        
        conn = self.db.connect()
        
        for status in priority_statuses:
            # Find oldest video with this status (excluding archived)
            video = conn.execute('''
                SELECT id, created_at FROM videos
                WHERE status = ?
                AND status NOT IN ('FAILED', 'ARCHIVED')
                ORDER BY created_at ASC
                LIMIT 1
            ''', (status,)).fetchone()
            
            if video:
                return video['id']
        
        return None
    
    def reset_zombie_videos(self, timeout_hours: int = 2):
        """
        Reset videos that have been 'in progress' for too long.
        This handles cases where the orchestrator crashed.
        """
        conn = self.db.connect()
        
        cutoff_time = datetime.utcnow().isoformat()
        
        # Find videos stuck in processing states
        stuck_videos = conn.execute('''
            SELECT id, status, updated_at
            FROM videos
            WHERE status NOT IN ('SCHEDULED', 'PUBLISHED', 'ANALYZED', 'REJECTED', 'SKIPPED')
            AND datetime(updated_at, '+' || ? || ' hours') < datetime(?)
        ''', (timeout_hours, cutoff_time)).fetchall()
        
        for video in stuck_videos:
            video_id = video['id']
            self.db.log_event(
                'WARNING',
                'state_machine',
                f'Resetting zombie video {video_id} (stuck in {video["status"]})'
            )
            
            # Reset to previous stable state or FAILED
            self.db.update_video(
                video_id,
                status=VideoStatus.FAILED.value,
                last_error=f'Timeout: stuck in {video["status"]} for {timeout_hours}h'
            )
        
        return len(stuck_videos)
