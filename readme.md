# Toronto 2021 SNA — Reconstructed Dataset

## ⚠️ Disclaimer
This is a **synthetic toy dataset** for ML prototyping only.
- ❌ Do NOT use for research papers, policy, or real-world decisions
- ✅ Use for learning, prototyping, and pipeline development
- **Individual rows do not represent real people**

---

## About the Original Data

The **2021 Street Needs Assessment (SNA)** was a point-in-time count and survey of people experiencing homelessness in Toronto, conducted in April 2021 by the City of Toronto's **Shelter, Support and Housing Administration (TSSS)** in collaboration with community partners.

- **2,629 individuals** surveyed across shelters, respite sites, and outdoors
- **34 survey questions** covering demographics, health, housing history, income, service needs, and identity
- Survey locations: outdoors/encampments, single adult shelters, family shelters, youth shelters, and Violence Against Women (VAW) shelters
- Part of Canada's nationally coordinated **Everyone Counts** point-in-time count program

The City publishes only an **aggregated summary table** — individual responses are held internally by TSSS and are not publicly available.

**Original dataset:** https://open.toronto.ca/dataset/2021-street-needs-assessment-results/
**Real microdata requests:** tsss@toronto.ca

---

## How the Data Was Reconstructed

The original XLSX contains counts per answer per location (e.g., "of 145 outdoor people, 18 were aged 16–24"). This was expanded into individual rows using the following method:

1. **Created one row per person** based on total counts per location:
   `OUTDOORS=145, SINGLE ADULTS=1830, FAMILY=381, YOUTH=273, VAW=47`
   (`CITY-ADMINISTERED SHELTERS` excluded — it is a subtotal of the four shelter columns)

2. **Assigned answers probabilistically** — for each question, counts were converted to probabilities and answers were randomly drawn for each person using those probabilities

3. **Column names** derived automatically from the `Key-Rows.csv` data dictionary (snake_case)

**Critical limitation:** Each column is assigned **independently**. Real-life correlations between features (e.g., a person who is aged 16–24 AND has a mental health issue) are **not preserved**. The marginal distribution of each column individually matches the real survey; combinations across columns do not.

---

## Dataset Columns (35 total)

| Column | Survey Question |
|---|---|
| `location` | Location type on survey night |
| `family_members_tonight` | What family members are staying with you tonight? |
| `age` | How old are you? |
| `age_first_homeless` | How old were you when you first experienced homelessness? |
| `months_homeless_past_year` | How much time homeless in past 12 months? |
| `years_homeless_lifetime` | How much time homeless over your lifetime? |
| `reason_housing_loss` | What caused you to lose your housing most recently? |
| `housing_loss_covid_related` | Was housing loss related to COVID-19? |
| `overnight_locations_past_year` | Overnight locations used in past 12 months |
| `left_shelter_for_outdoors_covid` | Did you leave shelter for outdoors due to COVID-19? |
| `immigrant_refugee_status` | Did you come to Canada as immigrant/refugee/claimant? |
| `length_of_time_in_canada` | How long have you been in Canada? |
| `length_of_time_in_toronto` | How long have you been in Toronto? |
| `lived_before_toronto` | Where did you live before Toronto? |
| `homeless_prior_or_after_toronto` | Were you homeless before or after arriving in Toronto? |
| `used_shelter_prior_community` | Did you use shelters in your prior community? |
| `reason_came_to_toronto` | Main reason(s) you came to Toronto? |
| `indigenous_identity` | Do you identify as First Nations, Métis, or Inuit? |
| `north_american_indigenous_ancestry` | Do you identify as having Indigenous ancestry? |
| `race_ethnicity` | Racial identity |
| `military_rcmp_service` | Have you served in Canadian Military or RCMP? |
| `foster_care_as_child` | Were you in foster/kin care or group home as a child? |
| `health_challenges` | Current health challenges (mental health, physical, substance use, etc.) |
| `currently_in_substance_use_treatment` | Currently receiving substance use treatment? |
| `interested_in_substance_use_treatment` | Interested in alcohol/drug treatment? |
| `gender_identity` | Gender identity |
| `sexual_orientation` | Sexual orientation |
| `lgbtq2s_identity` | Do you identify as LGBTQ2S+? |
| `income_sources` | Sources of income |
| `service_needs_for_housing` | Services needed to find/maintain housing |
| `service_use_past_year` | Used ER / hospitalized / incarcerated in past 12 months? |
| `highest_education` | Highest level of education |
| `has_pets` | Do you have any pets? |

---

## Files
| File | Description |
|---|---|
| `sna_2021_reconstructed.csv` | Synthetic dataset (~2,676 rows × 35 columns) |
| `get_data.py` | Downloads original XLSX from Toronto Open Data API |
| `reconstruct.py` | Generates this dataset from the downloaded files |

---

## Reproduce
```bash
pip install requests pandas openpyxl numpy
python get_data.py
python reconstruct.py
```

---

## Cite Original Source
> City of Toronto SSHA. *2021 Street Needs Assessment Results.* Toronto Open Data.
> https://open.toronto.ca/dataset/2021-street-needs-assessment-results/

*This repository is not affiliated with or endorsed by the City of Toronto.*