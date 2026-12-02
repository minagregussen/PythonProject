import requests
import pandas as pd
import time
from pathlib import Path

regions = ["NO1", "NO2", "NO3", "NO4", "NO5"]
dates = pd.date_range("2022-01-01", "2025-12-31")

file_path = Path(__file__).parent / "electricity_prices.csv"

completet = set()

#Check previously downloaded data
if file_path.exists():
    existing_data = pd.read_csv(file_path)

    completed = set(zip(
        existing_data["date"],
        existing_data["region"]
    ))

#Download historical electricity prices
    for date in dates:
        for region in regions:

            date_string = date.strftime("%Y-%m-%d")

            if (date_string, region) in completed:
                continue


            year = date.strftime("%Y")
            day = date.strftime("%m-%d")
            url = f"https://www.hvakosterstrommen.no/api/v1/prices/{year}/{day}_{region}.json"
            try:
                response=requests.get(url, timeout=30)
                response.raise_for_status()

                df=pd.DataFrame(response.json())

                df["region"]=region
                df["date"] = date_string

                df.to_csv(
                    file_path,
                    mode="a",
                    header=not file_path.exists(),
                    index=False
                )

                print(f"Downloaded {date_string} - {region}")

            except requests.RequestException as error:
                print(f"Failed: {date_string} - {region}")
                print(error)
                break

            time.sleep(1)

        else:
            continue

        break

    print("Download session finished!")



