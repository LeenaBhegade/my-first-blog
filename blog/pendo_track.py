import json
import logging
import time
from urllib.request import Request, urlopen
from urllib.error import URLError

logger = logging.getLogger(__name__)

PENDO_TRACK_URL = "https://data.pendo-dev.pendo-dev.com/data/track"
PENDO_INTEGRATION_KEY = "0e871132-c877-4e08-9591-3586095e7131"


def track(event, visitor_id="system", account_id="system", properties=None):
    """Send a track event to Pendo's server-side Track API."""
    payload = {
        "type": "track",
        "event": event,
        "visitorId": str(visitor_id),
        "accountId": str(account_id),
        "timestamp": int(time.time() * 1000),
        "properties": properties or {},
    }

    try:
        req = Request(
            PENDO_TRACK_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-pendo-integration-key": PENDO_INTEGRATION_KEY,
            },
            method="POST",
        )
        urlopen(req, timeout=5)
    except (URLError, Exception) as e:
        logger.warning("Pendo track event '%s' failed: %s", event, e)
