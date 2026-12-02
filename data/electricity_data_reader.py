import requests
import pandas as pd
import time
from pathlib import Path

regions = ["NO1", "NO2", "NO3", "NO4", "NO5"]
dates = pd.date_range("2026-01-01", "2026-01-07")

all_data = []

for date in dates:
    for region in regions:
        year = date.strftime("%Y")
        day = date.strftime("%m-%d")
        url = f"https://www.hvakosterstrommen.no/api/v1/prices/{year}/{day}_{region}.json"
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        data = response.json()

        for item in data:
         item["region"] = region
         all_data.append(item)

         print(f"Download data for {region}")


print(all_data)

