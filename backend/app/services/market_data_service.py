from datetime import datetime, timedelta, timezone

TAIPEI_TZ = timezone(timedelta(hours=8))


def get_market_snapshot() -> dict[str, str]:
    return {
        "market": "TW Market",
        "updatedAt": datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d %H:%M"),
    }
