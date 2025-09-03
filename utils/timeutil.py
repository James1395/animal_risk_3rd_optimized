
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

def list_base_dates(days: int = 30, tz: str = "Asia/Tokyo"):
    """List base dates from yesterday to the past specified number of days in ISO format."""
    now = datetime.now(ZoneInfo(tz))
    yest = (now - timedelta(days=1)).date()
    return [(yest - timedelta(days=i)).isoformat() for i in range(days)]