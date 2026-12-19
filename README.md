# Agent 2 — Farm Operations Manager

Separate Streamlit agent that manages the physical operations of all farms.

## Departments
- **Land** — fields, acreage, GPS, soil
- **Crops** — sowing, irrigation, spraying, harvesting
- **Livestock** — animals, feed, milk, breeding, health records
- **Labour** — attendance, assignments, work completion
- **Machinery** — fuel, usage, repair schedules
- **Inventory** — stock, issue, receipt and transfers
- **Irrigation** — water schedules and pump records
- **Production** — crop yields and livestock production

## Autonomous actions
Create daily field activity schedules, record crop inspections, calculate stock
requirements, monitor inventory levels, schedule routine maintenance, track
livestock feeding, generate daily operational reports, and flag crop disease
or animal health concerns for human review.

## Restrictions (shown in app)
- Cannot independently approve major purchases
- Cannot change approved financial budgets
- Cannot dispose of significant assets
- Cannot authorize veterinary treatments requiring professional judgment

## Run
```
pip install -r requirements.txt
streamlit run app.py
```
Demo data is fake. Records are session-only (no database). Health flags go to
human review — not a doctor/vet replacement.
