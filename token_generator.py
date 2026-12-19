"""
THIS IS USED TO USED TO GENERATE TEMPORARY TOKENS FOR TESTING
- 30sec timer is good for security flow testing without long waits.
"""

import jwt
from datetime import datetime, timedelta, timezone

JWT_SECRET = "lso93hf9ah3n5nfa009u09u2n39nca04nikk"  # same as in your .env

payload = {
    "sub": "4",  # change the user/owner number as you need here
    "exp": datetime.now(timezone.utc) + timedelta(seconds=30), 
}

token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
print(token)


