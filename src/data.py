import os
import time
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("CFBD_API_KEY")
BASE_URL = "https://api.collegefootballdata.com"
HEADERS = {"Authorization": f"Bearer {API_KEY}"}

def get_games(year: int, season_type: str = "regular") -> pd.DataFrame:
    """Pull all FBS games for a given season."""
    resp = requests.get(
        f"{BASE_URL}/games",
        headers=HEADERS,
        params={"year": year, "seasonType": season_type, "division": "fbs"},
    )
    resp.raise_for_status()
    return pd.DataFrame(resp.json())

def get_plays_for_week(year: int, week: int, season_type: str = "regular") -> pd.DataFrame:
    """Pull all plays for a given week (the plays endpoint requires week, not just year)."""
    resp = requests.get(
        f"{BASE_URL}/plays",
        headers=HEADERS,
        params={"year": year, "week": week, "seasonType": season_type},
    )
    resp.raise_for_status()
    return pd.DataFrame(resp.json())


def get_season_plays(year: int, max_week: int = 15, season_type: str = "regular") -> pd.DataFrame:
    """Loop over weeks 1-15 to build a full season of plays. Rate-limit friendly."""
    all_weeks = []
    for week in range(1, max_week + 1):
        print(f"Pulling {year} week {week}...")
        try:
            df = get_plays_for_week(year, week, season_type)
            if not df.empty:
                all_weeks.append(df)
        except requests.HTTPError as e:
            print(f"  Week {week} failed: {e}")
        time.sleep(1)  # polite pacing, free tier has rate limits
    return pd.concat(all_weeks, ignore_index=True) if all_weeks else pd.DataFrame()


def save_raw(df: pd.DataFrame, path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_parquet(path, index=False)
    print(f"Saved {len(df):,} rows to {path}")


if __name__ == "__main__":
    for year in [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024,2025]:
        games = get_games(year)
        save_raw(games, f"data/raw/games/games_{year}.parquet")

        plays = get_season_plays(year)
        save_raw(plays, f"data/raw/plays/plays_{year}.parquet")