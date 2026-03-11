import time
import logging


logger = logging.getLogger(__name__)

def retry(func, attempts=3, delay=1.0):
    last_error = None
    for attempt in range(1, attempts+1):
        try:
            return func()
        except Exception as e:
            last_error = e
            logger.warning(f"Attempt {attempt}/{attempts} failed: {type(e).__name__}: {e}")
            if attempt < attempts:
                time.sleep(delay)
    raise last_error