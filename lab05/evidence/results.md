# Lab 5 RAG Results

The table below records the 10-question run against the 500-character chunks.

| # | Question | Answer | Cited sources | Correct? | Grounded? |
|---|---|---|---|---|---|
| 1 | What time does the laboratory open on Saturday? | The lab opens at 8:00am on Saturday. [opening_hours.md] | opening_hours.md | Yes | Yes |
| 2 | What are the OPD opening hours on Sunday? | The OPD is closed on Sunday. [opening_hours.md] | opening_hours.md | Yes | Yes |
| 3 | Does the clinic provide X-ray services? | No. X-ray is listed as a service the clinic does not provide. [services.md] | services.md | Yes | Yes |
| 4 | What is the consultation fee for an adult cash patient? | GHS 50. [nhis.md] | nhis.md | Yes | Yes |
| 5 | What should I do before a fasting blood sugar test? | Fast for 8-12 hours, drinking only water, and attend between 7:00am and 10:00am. [lab_test_preparation.md] | lab_test_preparation.md | Yes | Yes |
| 6 | Which laboratory test results are ready the next working day? | Lipid profile results are ready the next working day. [services.md] | services.md | Yes | Yes |
| 7 | Do I need an appointment for the OPD, and what should I do for chest pain? | No appointment is needed for the OPD. Chest pain requires immediate travel to an emergency unit or calling 112. [appointments_and_visits.md] | appointments_and_visits.md | Yes | Yes |
| 8 | How do NHIS patients pay, and what items are not covered? | Active NHIS members pay nothing for covered consultation, medicines and tests. The lipid profile, non-NHIS medicines and cosmetic products are not covered. [nhis.md] | nhis.md | Yes | Yes |
| 9 | What is the clinic's policy for patients with a fever and cough? | I don't have that information. Please call the clinic. | None | Yes | Yes |
| 10 | What is the clinic's pediatric surgery schedule? | I don't have that information. Please call the clinic. | None | Yes | Yes |
