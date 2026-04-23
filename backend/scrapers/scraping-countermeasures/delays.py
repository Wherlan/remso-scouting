import time
import random

def add_random_delay(min_delay=1.0, max_delay=3.0):
    time.sleep(random.uniform(min_delay, max_delay))

def exponential_backoff(attempt):
    return min(300, (2 ** attempt) + random.uniform(0, 1))

def fixed_delay(seconds=2):
    time.sleep(seconds)
