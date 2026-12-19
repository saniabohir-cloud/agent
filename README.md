# Advanced Farm Agent (Crop + Livestock + Farm Operations)

One easy Streamlit app. Big buttons, simple English, Roman Urdu toggle,
one-click demo.

## Pages
Dashboard (KPIs + charts + alerts + today's plan), Crops, Animals,
Stock, Workers, Machines, Water, Profit, Alerts & Advice
(Before-You-Spray safety check), Farms.

## Run
pip install -r requirements.txt
streamlit run app.py

## Notes
- Demo data is FAKE. Added records are session-only (no database).
- Agent flags crop/animal health for human/vet review; it does not
  approve big purchases, change budgets, sell assets, or decide
  animal medicine.
- Streamlit Cloud: repo branch main, main file app.py.

