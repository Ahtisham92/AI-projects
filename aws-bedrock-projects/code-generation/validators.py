import re

SUPPORTED_LANGUAGES = {
    "python", "javascript", "typescript", "java", "c", "c++", "c#",
    "go", "rust", "ruby", "php", "swift", "kotlin", "scala", "sql",
    "bash", "shell", "html", "css", "r", "matlab"
}

ABUSIVE_WORDS = {
    "fuck", "shit", "ass", "bitch", "bastard", "damn", "crap",
    "piss", "dick", "cock", "pussy", "cunt", "whore", "slut"
}


def validate_language(language: str):
    if language.lower() not in SUPPORTED_LANGUAGES:
        supported = ", ".join(sorted(SUPPORTED_LANGUAGES))
        return False, f"Invalid language '{language}'. Supported languages: {supported}"
    return True, None


def validate_message(message: str):
    if len(message) < 5:
        return False, "Message too short. Please provide a meaningful instruction (min 5 characters)."
    if len(message) > 500:
        return False, "Message too long. Maximum 500 characters allowed."

    words = re.findall(r'\b\w+\b', message.lower())
    if [w for w in words if w in ABUSIVE_WORDS]:
        return False, "Message contains inappropriate language. Please keep it professional."

    if not re.match(r'^[a-zA-Z0-9\s\.,\-_\(\)\[\]\{\}\/\\\'\"\+\=\<\>\!\?\:\;\@\#\%\&\*]+$', message):
        return False, "Message contains invalid characters. Use letters, numbers, and standard punctuation only."

    return True, None
