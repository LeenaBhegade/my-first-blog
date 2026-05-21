import json
import logging
import time
import threading
from urllib.request import Request, urlopen
from urllib.error import URLError

logger = logging.getLogger(__name__)

PENDO_TRACK_URL = "https://data.pendo-dev.pendo-dev.com/data/track"
PENDO_INTEGRATION_KEY = "171f34bc-1d91-4034-859e-2076c57cfa30"


def track(event, visitor_id="system", account_id="system", properties=None):
    """Send a track event to Pendo. Runs in a background thread to avoid blocking."""
    payload = {
        "type": "track",
        "event": event,
        "visitorId": str(visitor_id),
        "accountId": str(account_id),
        "timestamp": int(time.time() * 1000),
        "properties": properties or {},
    }

    def _send():
        try:
            data = json.dumps(payload).encode("utf-8")
            req = Request(
                PENDO_TRACK_URL,
                data=data,
                headers={
                    "Content-Type": "application/json",
                    "x-pendo-integration-key": PENDO_INTEGRATION_KEY,
                },
                method="POST",
            )
            urlopen(req, timeout=5)
        except (URLError, OSError) as e:
            logger.warning("Pendo track event '%s' failed: %s", event, e)

    threading.Thread(target=_send, daemon=True).start()
