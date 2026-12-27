"""EarthWitness daily geography game."""

import os

# Malformed bypass lists can prevent HTTPX from constructing a client.
# Leave the outbound proxy settings intact.
os.environ.pop("no_proxy", None)
os.environ.pop("NO_PROXY", None)

__version__ = "1.0.0"
