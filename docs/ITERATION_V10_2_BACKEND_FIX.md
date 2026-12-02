# V10.2 Backend Hotfix

1. Fixed Neo4j anonymous relationship variable bug:
   `[:REL] ... type(r)` -> `[r:REL] ... type(r)`.
2. Fixed `/api/health` and `/api/evidence` evidence repository attribute:
   `chat.evidence.items` -> `chat.ev.items`.
3. Bumped backend version to 10.2.0.
4. Existing Neo4j startup retry and CSV graph fallback retained.
5. Expected checks after startup:
   - GET /api/health -> 200
   - GET /api/graph -> 200
   - GET /api/evidence -> 200
   - POST /api/chat -> 200
