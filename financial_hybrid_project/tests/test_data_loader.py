"""Functions to load offline CSV data safely."""

import os
import pandas as pd
from .config import DATA_DIR

def load_csv(name: str) -> pd.DataFrame:
    """Load a CSV from the data directory by filename.
    Raises FileNotFoundError if missing.
    """
    path = os.path.join(DATA_DIR, name)
    if not os.path.exists(path):
        raise FileNotFoundError(f'Missing data file: {path}')
    return pd.read_csv(path)
