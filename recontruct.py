import pandas as pd
import numpy as np

export_df = pd.read_csv("2021-street-needs-assessment-results__Export.csv")
key_rows  = pd.read_csv("2021-street-needs-assessment-results__Key-Rows.csv")
key_cols  = pd.read_csv("2021-street-needs-assessment-results__Key-Columns.csv")

# ---------------------------------------------------------------
# Step 1: Build location columns from Key-Columns
# Exclude non-location columns AND the subtotal column
# ---------------------------------------------------------------
NON_LOCATION = {"SNA RESPONSE CATEGORY", "TOTAL/AVERAGE", "Notes", "CITY-ADMINISTERED SHELTERS"}

location_map = {}
for _, row in key_cols.iterrows():
    col_name = str(row["COLUMN NAME"]).strip()
    if col_name not in NON_LOCATION:
        label = col_name.lower().replace(" ", "_").replace("-", "_")
        location_map[col_name] = label

print("Location columns detected:")
for k, v in location_map.items():
    print(f"  '{k}' -> '{v}'")

# ---------------------------------------------------------------
# Step 2: Build question prefix -> readable name from Key-Rows
# ---------------------------------------------------------------
key_rows["QUESTION_PREFIX"] = key_rows["SNA RESPONSE CATEGORY"].str.extract(r'^(\w+?)_')[0]

question_name_map = {}
for _, row in key_rows.dropna(subset=["QUESTION_PREFIX", "QUESTION/CATEGORY DESCRIPTION"]).iterrows():
    prefix = str(row["QUESTION_PREFIX"]).strip()
    if prefix not in question_name_map:
        desc = str(row["QUESTION/CATEGORY DESCRIPTION"]).strip()
        snake = desc.lower()
        for ch in ["?", ",", "/", "(", ")", ".", "'", '"', "+"]:
            snake = snake.replace(ch, "")
        snake = "_".join(snake.split())[:60]
        question_name_map[prefix] = snake

print(f"\nQuestion mappings detected: {len(question_name_map)}")
for k, v in question_name_map.items():
    print(f"  q_{k} -> '{v}'")

# ---------------------------------------------------------------
# Step 3: Parse export sheet
# ---------------------------------------------------------------
export_df["QUESTION"] = export_df["SNA RESPONSE CATEGORY"].str.extract(r'^(\w+?)_')[0]
export_df["ANSWER"]   = export_df["SNA RESPONSE CATEGORY"].str.extract(r'^\w+?_(.+)$')[0]

data = export_df.dropna(subset=["QUESTION", "ANSWER"]).copy()
data = data[~data["ANSWER"].str.endswith(("Count", "Average"), na=False)]

# ---------------------------------------------------------------
# Step 4: Build base person dataframe using only non-overlapping
# location columns so total = 2,629
# ---------------------------------------------------------------
totals_row = export_df[export_df["SNA RESPONSE CATEGORY"] == "TotalSurveys"].iloc[0]
location_totals = {}
for col, label in location_map.items():
    try:
        location_totals[label] = int(float(totals_row[col]))
    except (KeyError, ValueError):
        pass

print("\nPeople per location:", location_totals)
print(f"Total people: {sum(location_totals.values())}")

all_people = []
for loc_label, n in location_totals.items():
    for _ in range(n):
        all_people.append({"location": loc_label})

people_df = pd.DataFrame(all_people)
people_df["person_id"] = range(len(people_df))
print(f"Base dataframe: {people_df.shape[0]} rows\n")

# ---------------------------------------------------------------
# Step 5: Assign answers per question per location
# ---------------------------------------------------------------
np.random.seed(42)

for q in data["QUESTION"].unique():
    col_name = question_name_map.get(q, f"q_{q}")
    q_data   = data[data["QUESTION"] == q]
    answers  = q_data["ANSWER"].tolist()

    for loc_col, loc_label in location_map.items():
        counts   = q_data[loc_col].fillna(0).astype(float).astype(int).tolist()
        total    = sum(counts)
        mask     = people_df["location"] == loc_label
        indices  = people_df[mask].index.tolist()
        n_people = len(indices)

        if total == 0 or n_people == 0:
            people_df.loc[mask, col_name] = np.nan
            continue

        probs = [c / total for c in counts]

        if total < n_people:
            answers_ext = answers + ["No_Response"]
            extra_prob  = (n_people - total) / n_people
            probs_ext   = [p * (1 - extra_prob) for p in probs] + [extra_prob]
        else:
            answers_ext = answers
            probs_ext   = probs

        s = sum(probs_ext)
        probs_ext = [p / s for p in probs_ext]

        assigned = np.random.choice(answers_ext, size=n_people, p=probs_ext, replace=True)
        people_df.loc[indices, col_name] = assigned

# ---------------------------------------------------------------
# Step 6: Save
# ---------------------------------------------------------------
out_file = "sna_2021_reconstructed.csv"
people_df.to_csv(out_file, index=False)
print(f"\nSaved: {out_file}")
print(f"Shape: {people_df.shape}")
print(f"\nColumns:\n{list(people_df.columns)}")
print(f"\nSample (3 rows):\n{people_df.head(3).to_string()}")