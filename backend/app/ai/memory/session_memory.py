def summarize_recent_messages(messages: list[str]) -> str:
    if not messages:
        return ""
    return " | ".join(messages[-3:])
