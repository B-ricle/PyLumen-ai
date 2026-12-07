import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("ANTHROPIC_API_KEY")
MODEL = "claude-haiku-5-5"

# Haiku 5.5 thinks by default, and thinking tokens count against MAX_TOKENS.
# "low" keeps answers fast and cheap; the baseline run decides if it holds up.
EFFORT = "low"

MAX_TOKENS = 4096
MAX_ATTEMPTS = 3
CALL_TIMEOUT_SECONDS = 60
TOTAL_TIME_LIMIT_SECONDS = 180

# Longest question a student can submit, to keep input cost bounded.
MAX_QUESTION_CHARS = 2000

# Docker sandbox for untrusted code (student answers, reference solutions, examples).
SANDBOX_IMAGE = "python:3.12-slim"
SANDBOX_TIMEOUT_SECONDS = 5        # how long the code itself may run
SANDBOX_MEMORY = "128m"
SANDBOX_OUTPUT_LIMIT_BYTES = 65536

# Optional: if set, the app asks for this password before showing anything.
# Set it in .env on any server that is reachable from the internet.
APP_PASSWORD = os.getenv("APP_PASSWORD")
# The server's systemd service sets this, so a public server refuses to run without a password.
REQUIRE_PASSWORD = os.getenv("PYLUMEN_REQUIRE_PASSWORD") == "1"

INPUT_TOKEN_PRICE_PER_MILLION = 0.10
OUTPUT_TOKEN_PRICE_PER_MILLION = 0.50
