DENTAL OPERATIONS ANALYTICS — GENERATORS PACKAGE
=================================================

Purpose
-------
The generators package creates reproducible synthetic entities and supporting
simulation data. Generators should produce data with realistic structure and
relationships while keeping hidden simulation ground truth separate from
observable report fields.

Confirmed implemented modules
-----------------------------

1. offices.py
   Main function: generate_offices()

   Creates the synthetic office dataset and a separate set of hidden office
   profiles. It returns:
   - offices: office records consumed by downstream modules.
   - office_profiles: hidden performance/profile traits used by the
     simulation.

   The current setup generates 15 offices. Downstream marketing strategy
   assignment consumes the offices dataset, not the hidden profiles, so the
   marketing-strategy distribution is assigned independently of office
   performance profiles.

2. patients.py
   Main function: generate_patients()

   Creates the master synthetic patient registry. The validated output has
   10,000 rows and five columns:
   - person_id: internal person-level ground-truth identifier.
   - patient_name: synthetic patient name.
   - phone_number: synthetic contact number.
   - email: synthetic email address.
   - hidden_reliability: latent simulation trait.

   The registry is broader than the set of patients who necessarily visit
   during the 2024–2026 simulation window. A person with no appointment in
   that window must not automatically be labelled as churned.

3. marketing/
   Contains the marketing strategy, campaign definition, campaign schedule,
   and monthly performance generation logic. See marketing/README.txt.

Package design notes
--------------------
- Keep generation functions reusable; execution and file-writing orchestration
  belongs in scripts.
- Use a fixed/random-state seed where reproducibility is required.
- Validate schemas, unique identifiers, ranges, relationships, and
  reproducibility before relying on generated outputs.
- Keep hidden traits (for example, hidden_reliability and hidden office
  profiles) out of public source-report columns and out of model features
  unless a later, explicit design decision says otherwise.

Not yet confirmed as implemented
--------------------------------
Appointment generation, dynamic patient acquisition history, patient-office
matching, provider/operatories generation, and other future generators are
not documented as implemented here. Add documentation when those modules
are actually created and validated.