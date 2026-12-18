# Samaja Setu — Karnataka Edition

A responsive Django portal for crowdsourcing societal challenges and connecting citizens, Panchayats / Urban Local Bodies, universities, industry partners and government departments. This edition follows SIH26043 and the Phase 1 project presentation, localised for Karnataka.

## Run locally (Windows PowerShell)

Open PowerShell in the folder containing `manage.py`, then run each command:

```powershell
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python manage.py check
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. The superuser is assigned the Admin role automatically.

## Stakeholder workflow

1. Open **Register** to choose Citizen, University, Industry / Startup / MSME / CSR, Government or Panchayat / ULB. Citizen accounts are self-service; organisation accounts require proof and admin verification.
2. Log in as the Django superuser and verify organisation registrations.
3. A citizen or verified local body reports a challenge with district, locality, map point and evidence.
4. Admin reviews the report and routes it to a suitable university.
5. The university accepts the invitation, forms a team, assigns a faculty mentor and submits a solution proposal.
6. Admin reviews and approves the proposal. Government departments can record a separate sanction / decline decision.
7. Verified industry partners browse approved proposals and send mentoring, funding, prototyping or pilot offers. University coordinators accept or decline offers.
8. The university creates a project and tracks milestones, progress, testing notes, IP and community outcomes. Stakeholders use notifications, workspace messages and analytics to follow the work.

## Main URLs

- `/` — Home
- `/accounts/register/options/` — Registration choices for all participant types
- `/accounts/login/` — Login choices for Citizen, University, Industry, Government, Local Body and Admin
- `/accounts/admin/login/` — Restricted administrator login
- `/accounts/admin/dashboard/` — Admin control centre
- `/accounts/organisations/` — Organisation portal
- `/challenges/public/` — Public challenges, voting, priority and discussion
- `/admin/` — Django administration
- `/moderation/` — Evidence moderation
- `/routing/queue/` — Challenge routing
- `/universities/dashboard/` — University workspace
- `/industry/browse/` — Approved proposals open for industry support
- `/industry/offers/` — Industry offer tracking
- `/workspace/` — Stakeholder collaboration
- `/notifications/` — In-app notifications
- `/analytics/` — Government monitoring with filters, graphs and challenge map
- `/challenges/map/` — Challenge map

## Karnataka configuration

Citizen and organisation forms provide all 31 Karnataka district choices. Challenge reports collect a village / ward / taluk / hobli locality plus map coordinates. The thematic domains follow the SIH description and Phase 1 presentation: education, water, sanitation, energy, healthcare, agriculture, environment, urban infrastructure, accessibility, public service delivery and rural livelihoods.

University proposals now include a structured existing-solution/research check before new development is proposed. The industry marketplace lists every admin-approved university proposal, and the government workspace links to live district/category analytics. Read `UI_REDESIGN_NOTES.md` for the refreshed interface map. Read `FEATURE_MATRIX.md` for the SIH / Phase 1 feature mapping and prototype limitations. Read `WORKFLOW_GUIDE.md` for detailed stakeholder hand-offs and configuration notes.
