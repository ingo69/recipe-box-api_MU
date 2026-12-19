# CURRENT UPDATES TO COMMIT
1- reformatted .env and JWT connection
2- modularized authentication


# TEST TOOLS ##################################

# ----------- TOKEN GENERATOR ----------

python token_generator.py  #30sec tester

#To generate a token with sub = "4", you just need to change one line in token_generator.py and run it again:
	
	Python
	payload = {
	    "sub": "5", #change the user number as you need here
	    "exp": ...
	}
	Change "5" to "4":
	
	Python
	payload = {
	    "sub": "4",
	    "exp": ...  # leave the exp logic as-is
	}


# ---------- PATCH TEST---------------------

curl -i -X PATCH "http://127.0.0.1:5000/recipes/7" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer token-here" \
  -d '{"title": "patch 4"}'



# ---------- POST TEST ------------------------------

curl -X POST http://127.0.0.1:5000/recipes \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer token-here" \
  -d '{
    "title": "Ownership test 1",
    "ingredients": "test ingredients",
    "instructions": "test instructions",
    "is_public": true
  }'


# ---------- DELETE TEST -----------------------

curl -i -X DELETE "http://127.0.0.1:5000/recipes/7" \
  -H "Authorization: Bearer token-here"



# NOTES ##################################

users:

id  username   email              password_hash                                                 role
--  ---------  -----------------  ------------------------------------------------------------  -----
2   user4      user4@example.com  scrypt:32768:8:1$papMvzDCmWk5oNOp$05ee93aeda236f4a3275e6319b  user
                                  8de36bd908aa77073e599ce449924ad581b4f3ba173c4665fe02809d0c49
                                  a9424511b6d73ab28e60bae1c15360ba9358dcc621

3   testuser1  test1@example.com  scrypt:32768:8:1$zvaU0kUUwtrebvek$521a3c2815c8e6f1ef01203a31  user
                                  88772e45324b187df8bee113a116c54f35f3a01671fdd6fa8822d0f93658
                                  b713998783e18d86f36ed86a34b4e09c1ef18c1078

4   alice      alice@example.com  scrypt:32768:8:1$lk1sck6xUhPBm0lY$faf7ec7a2908484614f3fe761d  user
                                  d91e3d9061de0cffdf8c3702ba73b47751241dfae5fb74b3115b09d7ef58
                                  8d59407543f4443158667dba565ac288453637b0e7

5   user7      user7@example.com  scrypt:32768:8:1$6tnarsbZX2mVujxI$d87294dfd3a857456ef05c1b8f  user
                                  7201a6aecd7ba9f8cff55495f47da2a7d68cd95d514acd062a72f5e18d22
                                  df03f18feac86da9131a815100e8b0bcd987f18bed

6   ingo1      ingo1@example.com  scrypt:32768:8:1$WQxxZHgHKCDaFN9P$d723ac234ccba8705351ae4a66  admin
                                  71d99485c42cd0762f1342358bcd3debd38f6889abddcd90628c77a59e26
                                  69ddf660960d4fdb8ed507eadfe642485717d04765


CURRENT RECIPES:
id  title                    ingredients                                      instructions                                                is_public  owner_id
--  -----------------------  -----------------------------------------------  ----------------------------------------------------------  ---------  --------
1   Shakshuka                eggs, tomatoes, peppers, onion, cumin, paprika   Simmer the sauce, crack in the eggs, cover until just set.  1
2   Overnight oats           rolled oats, milk, yogurt, chia seeds, honey     Stir everything together and refrigerate overnight.         1
3   Secret family hot sauce  habaneros, garlic, vinegar, a secret ingredient  If we wrote it down here, it wouldn't be a secret.          0
4   Fresh Patch              stuff                                                                                                        1
5   Fresher Patch            x                                                                                                            1
6   Fresher Post             z                                                                                                            1
8   patch by Admin           test ingredients                                 test instructions                                           1          4
9   Owned recipe by 4-1      test ingredients                                 test instructions                                           1          4
10  patch by user4           test ingredients                                 test instructions                                           1          4
13  Owned recipe by 4-6      test ingredients                                 test instructions                                           1          4
14  Owned recipe by 4-8      test ingredients                                 test instructions                                           1          4
15  recipe 7-1               test ingredients                                 test instructions                                           1          5
16  recipe 7-2               test ingredients                                 test instructions                                           1          5
17  recipe 7-3               test ingredients                                 test instructions                                           1          5




SCHEMA = """
CREATE TABLE IF NOT EXISTS recipes (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL UNIQUE,
    ingredients TEXT NOT NULL,
    instructions TEXT NOT NULL DEFAULT '',
    is_public INTEGER NOT NULL DEFAULT 1,
    owner_id INTEGER NOT NULL,
    FOREIGN KEY (owner_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);
"""
