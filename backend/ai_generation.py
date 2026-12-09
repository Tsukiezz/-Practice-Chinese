"""Shared generation controls saved by the HanziGo AI administrator."""


def generation_settings(settings):
    """Every Gemini feature must use the saved temperature and output ceiling."""
    return {
        'temperature': float(settings['temperature']),
        'maxOutputTokens': int(settings['max_tokens']),
    }


def config_cache_scope(settings):
    """Invalidate derived AI responses when the administrator changes settings."""
    return {key: settings.get(key) for key in (
        'version', 'model', 'system_prompt', 'temperature', 'max_tokens',
    )}
