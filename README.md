SMART FARM + AGRIMIND AI
========================

FILES
- app.py: complete Streamlit application
- requirements.txt: Python packages needed by Streamlit Cloud
- .streamlit/secrets.toml.example: example of the secret names (never upload real keys)

IMPORTANT SECURITY NOTE
Your Supabase tables use Row Level Security policies that require authenticated users.
This version intentionally uses temporary Streamlit session data and does not write to Supabase.
Do not add a service_role key and do not weaken your Supabase security policies.
Login and secure per-user database saving can be added later.

INSTALL / DEPLOY
1. Download and extract this ZIP.
2. In your GitHub Smart Farm repository, replace app.py with this app.py.
3. Replace requirements.txt with this requirements.txt.
4. Do not delete any existing files unless you know they are unused. This app does not require agrimind_core.py or styles.py.
5. Commit the changes in GitHub.
6. Open your Streamlit Cloud app and wait for it to restart.

GEMINI AI
In Streamlit Cloud, open your app settings -> Secrets and add:
GEMINI_API_KEY = "your-own-Gemini-API-key"

The existing secrets SUPABASE_URL and SUPABASE_KEY can remain in your settings, but this version does not use them yet.
Never share your keys in chat or put real keys in GitHub.

NOTES
- Dashboard example crops/workers are sample data.
- All edits are temporary and can reset when the app restarts or session ends.
- Weather uses Open-Meteo internet services.
- Disease image review requires Gemini and is not a medical/agronomic diagnosis.
- No email or SMS harvest alerts are sent in this version.
