"""
THIS IS USED TO USED TO GENERATE TEMPORARY TOKENS FOR TESTING
"""

import jwt
from datetime import datetime, timedelta, timezone

JWT_SECRET = "lso93hf9ah3n5nfa009u09u2n39nca04nikk"  # same as in your .env

payload = {
    "sub": "6",  # change the user/owner number as you need here
    "exp": datetime.now(timezone.utc) + timedelta(seconds=30),
}

token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
print(token)


