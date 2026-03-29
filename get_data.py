import requests
import pandas as pd
from io import BytesIO

base_url = "https://ckan0.cf.opendata.inter.prod-toronto.ca"

url = base_url + "/api/3/action/package_show"
params = {"id": "2021-street-needs-assessment-results"}
package = requests.get(url, params=params).json()

for idx, resource in enumerate(package["result"]["resources"]):
    name = resource.get("name", f"resource_{idx}")
    fmt = resource.get("format", "").upper()
    file_url = resource.get("url")

    print(f"--- Resource {idx}: {name} ({fmt}) ---")

    if fmt == "XLSX":
        response = requests.get(file_url)
        response.raise_for_status()
        xl = pd.ExcelFile(BytesIO(response.content))
        print(f"  Sheets: {xl.sheet_names}")
        for sheet in xl.sheet_names:
            df = xl.parse(sheet)
            safe_sheet = sheet.replace(" ", "_").replace("/", "-")
            out_file = f"{name}__{safe_sheet}.csv"
            df.to_csv(out_file, index=False)
            print(f"  Sheet '{sheet}' -> {out_file}  shape: {df.shape}")
            print(f"  Columns: {list(df.columns)}\n")

    elif fmt == "CSV":
        response = requests.get(file_url)
        response.raise_for_status()
        df = pd.read_csv(BytesIO(response.content))
        out_file = f"{name}.csv"
        df.to_csv(out_file, index=False)
        print(f"  Saved -> {out_file}  shape: {df.shape}")
        print(f"  Columns: {list(df.columns)}\n")

    elif resource.get("datastore_active"):
        all_records = []
        offset = 0
        while True:
            resp = requests.get(
                base_url + "/api/3/action/datastore_search",
                params={"id": resource["id"], "limit": 1000, "offset": offset}
            ).json()
            records = resp["result"]["records"]
            if not records:
                break
            all_records.extend(records)
            offset += 1000
        df = pd.DataFrame(all_records)
        out_file = f"{name}.csv"
        df.to_csv(out_file, index=False)
        print(f"  Saved -> {out_file}  shape: {df.shape}")
        print(f"  Columns: {list(df.columns)}\n")

    else:
        print(f"  Unsupported format '{fmt}', skipping.\n")