"""Agents package - lazy imports to avoid import errors"""

def __getattr__(name):
    """Lazy import agents to avoid early failures"""
    if name == 'TopicAgent':
        from .topic import TopicAgent
        return TopicAgent
    elif name == 'ScriptAgent':
        from .script import ScriptAgent
        return ScriptAgent
    elif name == 'CharacterAgent':
        from .character import CharacterAgent
        return CharacterAgent
    elif name == 'VoiceAgent':
        from .voice import VoiceAgent
        return VoiceAgent
    elif name == 'VideoAgent':
        from .video import VideoAgent
        return VideoAgent
    elif name == 'QualityAgent':
        from .quality import QualityAgent
        return QualityAgent
    elif name == 'YouTubeAgent':
        from .youtube import YouTubeAgent
        return YouTubeAgent
    elif name == 'AnalyticsAgent':
        from .analytics import AnalyticsAgent
        return AnalyticsAgent
    raise AttributeError(f"module 'agents' has no attribute '{name}'")

__all__ = [
    'TopicAgent',
    'ScriptAgent',
    'CharacterAgent',
    'VoiceAgent',
    'VideoAgent',
    'QualityAgent',
    'YouTubeAgent',
    'AnalyticsAgent'
]
