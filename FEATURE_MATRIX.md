# SIH26043 / Phase 1 requirement mapping — Karnataka edition

This project is localised for Karnataka while retaining the SIH26043 collaboration model and the Phase 1 presentation's seven modules and end-to-end workflow.

## Feature checklist (13 working areas)

| # | Feature area | Current implementation |
|---|---|---|
| 1 | Citizen / community registration | Citizen accounts; separate verified organisation registration; Panchayat / ULB accounts |
| 2 | Karnataka location capture | 31 district selector, locality field for village/ward/taluk/hobli, map coordinates |
| 3 | Challenge submission and evidence | Challenge title/description, optional analysed photo, up to five supplementary images/videos/documents |
| 4 | Community engagement | Public reviewed-challenge list with search and filters; signed-in participants can upvote, comment and reply. Community priority blends 75% AI score with 25% relative public support. |
| 5 | Automated domain categorisation | ML model where available plus keyword fallback for the expanded SIH domains |
| 6 | Priority scoring | Rule-based score using domain, urgency terms, affected people, duplicate reports and age |
| 7 | Duplicate detection | TF-IDF text similarity and geographic proximity signal |
| 8 | University matching and assignment | TF-IDF expertise matching with a district relevance bonus; admin reviews/assigns |
| 9 | University team and mentor management | University invitation response, multidisciplinary student-member details and faculty mentor |
| 10 | Solution proposal and approvals | University proposal includes an existing-solution/research check (existing / adapt / new), evidence notes, admin approval/return and separate government sanction/decline |
| 11 | Industry / startup / MSME / CSR support | Verified partner profiles and mentoring, funding, prototyping and pilot offers on approved proposals |
| 12 | Project lifecycle and impact | Project progress, milestones, deliverables, testing notes, IP/startup records and beneficiary outcomes |
| 13 | Notifications, collaboration and analytics | In-app notifications, stakeholder workspace/messages, district/domain dashboards, charts, map and impact metrics |

## Phase 1 workflow

**Submit → Validate and route → Build → Pilot → Track → Impact**

- A citizen or local body submits a community challenge.
- The system classifies, scores and checks for likely duplicates. Photo authenticity signals are handled separately by the moderation workflow.
- An administrator reviews and routes the challenge to a suitable university.
- The university accepts the invitation, forms a team, names a faculty mentor and submits a proposal.
- The portal administrator reviews the proposal. A government department can record a separate sanction / decline decision.
- Verified industry partners browse approved university proposals and send offers. The university accepts or declines offers.
- The university creates a project, records milestones and progress, and captures IP and community outcome information.

## Karnataka localisation

The district selector includes Bagalkote, Ballari, Belagavi, Bengaluru Rural, Bengaluru Urban, Bidar, Chamarajanagar, Chikkaballapur, Chikkamagaluru, Chitradurga, Dakshina Kannada, Davanagere, Dharwad, Gadag, Hassan, Haveri, Kalaburagi, Kodagu, Kolar, Koppal, Mandya, Mysuru, Raichur, Ramanagara, Shivamogga, Tumakuru, Udupi, Uttara Kannada, Vijayanagara, Vijayapura and Yadgir. The locality field is intentionally free text so residents can enter their village, ward, taluk, hobli, layout or neighbourhood.

## Honest prototype limitations / configuration required

- This is a responsive Django web application, not a separately packaged native Android/iOS application.
- Challenge categorisation, prioritisation, duplicate detection and university matching use local ML/NLP and rules; no external generative-AI API is configured.
- The optional deep-learning image detector remains disabled by default. Uploaded photo evidence receives the existing authenticity checks and can be sent for human moderation; it should not be described as a perfect AI authenticity guarantee.
- In-app notifications are implemented. The current email backend is for development/console output; production email delivery and SMS/WhatsApp require provider credentials and configuration.
- Map display uses Leaflet and OpenStreetMap tiles and therefore needs an internet connection in the browser.
- Patent, startup and impact information is recorded by authorised project stakeholders; external patent registry verification and automatic social-impact measurement are not integrated.
- Real-world deployment still needs production security settings, backups, HTTPS, storage configuration, and testing with representative users and data.

The project contains the workflow and forms for these areas, but external integrations and deployment claims above must not be presented as already live.

## Refreshed stakeholder interface

- Public challenge explorer: `/challenges/public/` with community votes, AI priority score, search and district/category sorting.
- Registration and login role selectors: `/accounts/register/options/` and `/accounts/login/`; admin login is separate at `/accounts/admin/login/` and is not self-registrable.
- University workspace: assigned challenges, research review, teams, proposals, accepted offers and implementation progress.
- Industry marketplace: all admin-approved university proposals can receive support offers.
- Government workspace: proposal decisions plus live maps and charts at `/analytics/`.
- Admin control centre: organisation verification, evidence moderation, routing, proposal approval and analytics links.
