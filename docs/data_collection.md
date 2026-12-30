# Data collection plan (Cameroon)

Goal: 2,000-5,000 labelled bean-half photos from real cocoa samples,
with expert cut-test results as the ground truth.

## 1. Who can help

| Source | What to ask for | Contact route |
|---|---|---|
| IRAD (Nkolbisson, Yaoundé; regional centres) | Cocoa grading experts, lab space, samples with defects, validation of our grading limits | Through the university / lecturer introduction letter |
| IITA Cameroon (Yaoundé) | Cocoa and post-harvest contacts, farmer networks, advice | Visit or email with the project summary |
| CIRAD researchers in Cameroon | Official cut-test protocol and grading limits | Via IRAD or the lecturer |
| Cooperatives and GICs | Cut-test sessions, samples, farmers who agree to take part | In cocoa zones: Mbalmayo, Ebolowa, Kumba, Mamfe, Obala |
| Buyers and exporters (for example Telcar Cocoa, OLAM, local pisteurs) | Access to real grading sessions and bean samples | Through the cooperative or MINADER |
| MINADER regional delegations | Official standards, extension agents who can label data | Regional delegation offices |
| ENSA Yaoundé, University of Dschang | Students/staff to help record and label; lab space | Lecturer or department head |

Use the project plan (`docs/plan/CocoaGrade_Project_Plan.docx`) as a one-page
presentation when you ask for access.

## 2. What to collect per sample

For each sample (`sample_id`, for example `S01`, `S02`, ...):

- 100-bean cut-test sample, cut by or with a trained person.
- Official expert counts per class (for example well-fermented 78, slaty 5, ...).
- Photos: 1 overview + 2-4 close-up photos of about 10-15 beans each.
- Metadata: date, region, place, cooperative/farm code, variety if known,
  phone model, light condition (daylight shade / indoor), grader code.
- Consent note (yes/no) from the person who gave the sample.

## 3. Tools to bring

- 2-3 Android phones (different models if possible), charged.
- White plates or white plain sheets (one per sample or wipe between samples).
- Knife, cutting board, clean cloth.
- Printed sample labels (`S01`, `S02`, ...) and field sheets.
- Consent text printed (see `docs/labelling_guide.md`).
- KoBoToolbox or ODK forms on the phone (work offline, sync later).

### KoBoToolbox form fields (suggested)

`sample_id`, `date`, `region`, `place`, `cooperative_code`, `variety`,
`phone_model`, `light_condition`, `grader_code`, `consent_yes_no`,
`expert_well_fermented`, `expert_under_fermented`, `expert_slaty`,
`expert_mouldy`, `expert_insect_damaged`, `expert_broken`, `notes`,
`overview_photo`, `closeup_photo_1`, `closeup_photo_2`.

## 4. Field session steps

1. Meet the cooperative or farmer. Explain the project. Get consent.
2. Take a 100-bean sample. Do the cut test with the expert as usual and
   record the official counts.
3. Lay the halves cut-side up on the white plate (one layer, small gaps).
4. Take the overview photo, then close-ups. Check on screen that beans are
   sharp before moving on.
5. Repeat steps 2-4 for each sample. Aim for 5-8 samples per visit.
6. Copy all photos and the KoBo record to the team drive on the same day.
7. Rename photos to include the `sample_id`.

## 5. Getting to the target

| Stage | Samples | Bean images | Purpose |
|---|---|---|---|
| Pilot | 4-6 | 400-800 | Test the protocol, crop and label, train a first model |
| Main | 10-20 | 2,000-4,000 | Full training set |
| Extra | +5-10 | +1,000 | Rare classes: mouldy, slaty, insect-damaged |

A visit to one cooperative with 3-4 samples gives roughly 600-1,000 bean
halves after cropping. Two or three good visits are enough for the main set.

## 6. Common problems and fixes

| Problem | Fix |
|---|---|
| Folder is dark or yellow | Use daylight near a window or shade outside; turn off flash. |
| Beans touch each other | Spread them on a larger plate; auto-split may fail on heavy overlap. |
| Only good beans available | Ask specifically for batches with known defects from the buyer's reject pile. |
| Few mouldy/slaty beans | Ask IRAD or a cooperative for samples from bad storage or short fermentation. |
| Labels disagree | Double-label 200 beans and discuss the unclear cases; remove the rest. |
| Too little time | Start with 2 samples (about 400 beans), train a first model, and add data later. |
