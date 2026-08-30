import pandas as pd
import numpy as np
from pathlib import Path

SORT_KEY = ["gameId","period","driveNumber","playNumber"]

def order_plays(plays: pd.DataFrame) -> pd.DataFrame:
    """Return plays in chronological order within each game"""
    return plays.sort_values(SORT_KEY).reset_index(drop=True)

def add_home_away_score(plays: pd.DataFrame) -> pd.DataFrame:
    df = plays.copy()
    is_home_off = df["offense"] == df["home"]
    df["home_score"] = np.where(is_home_off, df["offenseScore"], df["defenseScore"])
    df["away_score"] = np.where(is_home_off, df["defenseScore"], df["offenseScore"])
    return df


