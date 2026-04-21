import time
import random

def add_random_delay(min_delay=1.0, max_delay=3.0):
    """Add a human-like random delay between requests."""
    time.sleep(random.uniform(min_delay, max_delay))

def exponential_backoff(attempt):
    """Exponential backoff for retries."""
    return min(300, (2 ** attempt) + random.uniform(0, 1))

def fixed_delay(seconds=2):
    """Fixed delay."""
    time.sleep(seconds)
