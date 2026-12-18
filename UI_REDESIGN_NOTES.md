# Samaja Setu UI update

This version refreshes the stakeholder-facing experience around the Samaja Setu visual identity: deep navy/teal, mint and warm accent colours, rounded cards, responsive layouts and clear workflow steps.

## Main pages
- `/accounts/register/options/` — Citizen, University, Industry/Startup/CSR, Government and Panchayat/ULB registration choices.
- `/accounts/login/` — account-type login selector.
- `/accounts/admin/login/` — restricted administrator login; no public admin registration.
- `/accounts/admin/dashboard/` — admin control centre and links to verification, moderation, routing, proposal review and analytics.
- `/challenges/public/` — public challenges with search, district/category filters, AI priority score, a transparent community-priority blend (75% AI score + 25% relative votes), and community votes.
- `/universities/dashboard/` — assigned challenges, team creation, existing-solution review, proposal, implementation progress and industry offers.
- `/industry/browse/` — every admin-approved university proposal can receive an industry offer.
- `/accounts/organisations/government/dashboard/` — government proposal review and links to monitoring.
- `/analytics/` — district/category-filtered charts, map markers, project progress, funding and beneficiary statistics.

## Existing-solution review
University proposals now record one of three research checks: existing solution identified, existing solution needs adaptation, or no suitable existing solution found (new development). Notes can describe research/products/patents reviewed and remaining gaps.

## Local setup
1. Extract the ZIP.
2. Create and activate a virtual environment.
3. Install dependencies from `requirements.txt`.
4. Run `python manage.py migrate` (includes the new university proposal research-review migration).
5. Create the administrator using `python manage.py createsuperuser`.
6. Run `python manage.py runserver`.

The charts and map use Chart.js, Leaflet and OpenStreetMap tile services from their public CDNs; dashboard totals are still loaded from the Django analytics endpoint. Internet access in the browser is needed for those external visual libraries and map tiles.
