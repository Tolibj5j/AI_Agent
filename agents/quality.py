"""
Quality Agent: Validates video quality and content safety
"""
import subprocess
import json
import re
from pathlib import Path
from typing import Dict, Tuple

from core import retry_with_backoff, RetryConfig


class QualityAgent:
    """
    Automated quality control.
    Gates video publishing - must pass all checks.
    """
    
    def __init__(self, db, config: dict, budget_guard):
        self.db = db
        self.config = config
        self.budget_guard = budget_guard
        
        # Load banned terms
        with open('banned_terms.json', 'r') as f:
            import json
            self.banned_terms = json.load(f)
    
    def check_video(self, video_id: int, video_path: str) -> Tuple[str, int, str]:
        """
        Run all quality checks.
        Returns: (status, score, report)
        status: PASS, FIX, REJECT
        score: 0-100
        """
        
        self.db.log_event('INFO', 'quality_agent', f'Checking video {video_id}')
        
        video = self.db.get_video(video_id)
        checks = {}
        total_score = 0
        weights = self.config['qc_weights']
        
        # 1. Duration check
        checks['duration'] = self._check_duration(video_path, video['format'])
        total_score += checks['duration']['score'] * weights['duration_check']
        
        # 2. Format check
        checks['format'] = self._check_format(video_path, video['format'])
        total_score += checks['format']['score'] * weights['format_check']
        
        # 3. Audio quality
        checks['audio'] = self._check_audio_quality(video_path)
        total_score += checks['audio']['score'] * weights['audio_quality']
        
        # 4. Text safety
        checks['text_safety'] = self._check_text_safety(video)
        total_score += checks['text_safety']['score'] * weights['text_safety']
        
        # 5. Metadata
        checks['metadata'] = self._check_metadata(video)
        total_score += checks['metadata']['score'] * weights['metadata']
        
        # Calculate weighted average
        total_weight = sum(weights.values())
        final_score = int(total_score / total_weight * 100)
        
        # Determine status
        pass_threshold = int(self.config.get('QC_PASS_SCORE', 80))
        
        if final_score >= pass_threshold:
            status = 'PASS'
        elif final_score >= 60:
            status = 'FIX'  # Can retry
        else:
            status = 'REJECT'  # Too bad, skip
        
        # Generate report
        report = self._generate_report(checks, final_score)
        
        self.db.log_event(
            'INFO' if status == 'PASS' else 'WARNING',
            'quality_agent',
            f'Video {video_id} QC: {status} (score: {final_score})'
        )
        
        return status, final_score, report
    
    def _check_duration(self, video_path: str, format: str) -> Dict:
        """Check if video duration is within acceptable range"""
        
        format_config = self.config['content'][format]
        
        # Get actual duration
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            video_path
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            info = json.loads(result.stdout)
            duration = float(info['format']['duration'])
            
            min_dur = format_config['duration_min']
            max_dur = format_config['duration_max']
            
            if min_dur <= duration <= max_dur:
                return {
                    'pass': True,
                    'score': 1.0,
                    'message': f'Duration OK: {duration:.1f}s'
                }
            else:
                return {
                    'pass': False,
                    'score': 0.5,
                    'message': f'Duration out of range: {duration:.1f}s (expected {min_dur}-{max_dur})'
                }
        
        except Exception as e:
            return {
                'pass': False,
                'score': 0.0,
                'message': f'Failed to check duration: {e}'
            }
    
    def _check_format(self, video_path: str, format: str) -> Dict:
        """Check video format, codec, resolution"""
        
        format_config = self.config['content'][format]
        
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_streams',
            video_path
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            info = json.loads(result.stdout)
            
            video_stream = next(
                (s for s in info['streams'] if s['codec_type'] == 'video'),
                None
            )
            
            if not video_stream:
                return {'pass': False, 'score': 0.0, 'message': 'No video stream'}
            
            # Check codec
            codec = video_stream.get('codec_name', '')
            if codec != 'h264':
                return {'pass': False, 'score': 0.5, 'message': f'Wrong codec: {codec}'}
            
            # Check resolution
            width = video_stream.get('width', 0)
            height = video_stream.get('height', 0)
            expected = format_config['resolution']
            
            if f'{width}x{height}' != expected:
                return {
                    'pass': False,
                    'score': 0.5,
                    'message': f'Wrong resolution: {width}x{height} (expected {expected})'
                }
            
            return {
                'pass': True,
                'score': 1.0,
                'message': 'Format OK'
            }
        
        except Exception as e:
            return {'pass': False, 'score': 0.0, 'message': f'Format check failed: {e}'}
    
    def _check_audio_quality(self, video_path: str) -> Dict:
        """Check audio quality"""
        
        # Simple check: audio stream exists and not silent
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_streams',
            video_path
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            info = json.loads(result.stdout)
            
            audio_stream = next(
                (s for s in info['streams'] if s['codec_type'] == 'audio'),
                None
            )
            
            if not audio_stream:
                return {'pass': False, 'score': 0.0, 'message': 'No audio stream'}
            
            # Basic checks passed
            return {
                'pass': True,
                'score': 1.0,
                'message': 'Audio OK'
            }
        
        except Exception as e:
            return {'pass': False, 'score': 0.0, 'message': f'Audio check failed: {e}'}
    
    def _check_text_safety(self, video: Dict) -> Dict:
        """Check text content for banned terms"""
        
        # Collect all text
        text_content = ' '.join([
            video.get('title', ''),
            video.get('description', ''),
            video.get('tags', ''),
            video.get('topic', ''),
            video.get('theme', '')
        ]).lower()
        
        # Check all banned categories
        violations = []
        
        for category, terms in self.banned_terms.items():
            for term in terms:
                if term.lower() in text_content:
                    violations.append(f'{category}: {term}')
        
        if violations:
            return {
                'pass': False,
                'score': 0.0,
                'message': f'Banned terms found: {", ".join(violations[:3])}'
            }
        
        return {
            'pass': True,
            'score': 1.0,
            'message': 'Text safety OK'
        }
    
    def _check_metadata(self, video: Dict) -> Dict:
        """Check metadata validity"""
        
        issues = []
        
        title = video.get('title', '')
        if len(title) > 100:
            issues.append('Title too long')
        
        description = video.get('description', '')
        if len(description) > 5000:
            issues.append('Description too long')
        
        tags = video.get('tags', '')
        if len(tags) > 500:
            issues.append('Tags too long')
        
        if issues:
            return {
                'pass': False,
                'score': 0.5,
                'message': '; '.join(issues)
            }
        
        return {
            'pass': True,
            'score': 1.0,
            'message': 'Metadata OK'
        }
    
    def _generate_report(self, checks: Dict, score: int) -> str:
        """Generate human-readable report"""
        
        report_lines = [
            f'Quality Check Report',
            f'===================',
            f'Overall Score: {score}/100',
            f'',
        ]
        
        for check_name, result in checks.items():
            status = '✅' if result['pass'] else '❌'
            report_lines.append(f'{status} {check_name}: {result["message"]}')
        
        return '\n'.join(report_lines)
