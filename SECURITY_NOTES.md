# Security baseline – 2026-11-30

- GET /recipes → anonymous requester receives full recipe list (200 OK, JSON body).
- PATCH /recipes/1 → anonymous requester updates recipe 1 title (200 OK, returns updated recipe).
- DELETE /recipes/1 → anonymous requester deletes recipe 1 (204 No Content, recipe no longer returned by GET /recipes).
