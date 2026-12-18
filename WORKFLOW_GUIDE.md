# Samaja Setu — workflow and current implementation guide

## Main stakeholder journey
1. **Citizen / local body** registers and submits a challenge with category, description, district/location and evidence. The challenge is visible in the citizen's list and enters the admin workflow.
2. **Admin** reviews the challenge and evidence. The authenticity module can provide signals (for example duplicate/suspicious evidence) for moderation; it should not be presented as an infallible AI decision. The project currently has `USE_AI_DETECTOR = False` in `config/settings.py`, so the optional deep-learning image detector is not active unless its dependencies and model are configured.
3. **Routing** recommends a university using the configured expertise/location matching service. Admin reviews/assigns the destination; the university receives an invitation/notification and accepts or rejects it.
4. **University** creates a team for an assigned challenge and submits a proposal. The proposal is sent to admin review.
5. **Admin** approves or returns the proposal. The industry browse view is intentionally restricted to approved proposals (and explicitly labelled demo records); unapproved or newly reported challenges are not directly offerable.
6. **Industry** browses approved proposals and submits a support offer. The university receives a notification and accepts or declines the offer. Industry can track its offers.
7. **Project partners** use the shared workspace and project lifecycle pages to coordinate and post progress; notifications and analytics support tracking.

## Entry points
- Citizen register: `/accounts/register/` (role is now set to Citizen automatically; no role picker).
- Common login: `/accounts/login/` (Django auth login).
- Organisation portal: `/accounts/organisations/`. Separate registration and login pages are provided for University, Industry and Government. Organisation accounts remain inactive until admin verification.
- Admin areas: `/moderation/`, `/routing/queue/`, `/accounts/admin/organisations/`, `/universities/proposals/review/`, `/projects/admin/`.
- Collaboration: `/workspace/`; notifications: `/notifications/`; analytics: `/analytics/`; public map: `/challenges/map/`.

## Important configuration and validation notes
- The homepage and navigation are informational entry points; access control remains enforced by role-protected Django views.
- The optional AI image detector is disabled by default. Human moderation remains necessary for authenticity decisions.
- Email settings in the current project use Django's console email backend; do not assume external email delivery is configured. In-app notifications are used by the existing workflows.
- Before deployment, set production `SECRET_KEY`, `DEBUG=False`, allowed hosts, HTTPS, database, static/media storage, email backend and backups. Run `python manage.py check` and the relevant app tests after installing requirements.

## Follow-up implementation audit
The refreshed homepage explains the existing workflow; it does not by itself activate optional AI models, external email/SMS, a dedicated government approval workflow, or a public contact-message inbox. Those require configuration or additional backend work and should be tested separately rather than represented as already live.


## Karnataka localisation
- The portal is configured for Karnataka (not Jharkhand).
- Citizen and organisation registration district selectors include all 31 Karnataka districts.
- Challenge reports capture a more precise locality field for village, ward, taluk, hobli or neighbourhood, plus map coordinates.
- District and thematic analytics use the Karnataka district list and the expanded SIH domains: education, water, sanitation, energy, healthcare, agriculture, environment, urban infrastructure, accessibility, public service delivery and rural livelihoods.
- Local bodies (Panchayats / Urban Local Bodies) can register through the organisation portal and must be verified by an administrator.
- Government departments have a proposal review area to record sanction / decline decisions and notify the university coordinator.

## Important workflow boundary
An industry offer is made against an **approved university solution proposal**, not directly against a raw citizen report. A newly submitted challenge becomes visible to industry after admin validation, university assignment, team/proposal submission and admin approval. The industry browse query now includes every approved proposal and no longer hides proposals merely because an evidence photo was not uploaded. The authenticity review remains a separate moderation step.
