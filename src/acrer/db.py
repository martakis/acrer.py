"""
Database Connection and Utilities for ACRER.
Converted from db_connection.R (Martakis, 2021).

Manages connections to local SQLite databases (Basic_Tables.db and Wageningen_complete_tables.db)
with automatic fallback to Zenodo open-access repository caching.
"""

import os
import sqlite3
import urllib.request
from pathlib import Path
from typing import Optional, Union
import pandas as pd


ZENODO_RECORD_ID = "22671742"


def get_cache_dir() -> Path:
    """Return user cache directory for ACRER data."""
    home = Path.home()
    cache_dir = home / ".cache" / "acrer"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir


def wageningen_conn(
    db_choice: Union[int, str] = 1,
    db_path: Optional[str] = None,
    force_download: bool = False,
    read_only: bool = True,
) -> sqlite3.Connection:
    """
    Open a connection to the Wageningen SQLite DB.

    Parameters
    ----------
    db_choice : int or str
        1 or "basic" for Basic tables, 2 or "complete" for Wageningen complete tables.
    db_path : str, optional
        Direct file path or directory containing the SQLite DB file.
    force_download : bool, default False
        If True, re-downloads the database even if cached.
    read_only : bool, default True
        If True, opens the connection in read-only URI mode.

    Returns
    -------
    sqlite3.Connection
    """
    is_complete = str(db_choice).lower() in ("2", "complete", "wageningen_complete_tables")
    db_file_name = "Wageningen_complete_tables.db" if is_complete else "Basic_Tables.db"

    # Search candidates
    possible_paths = []

    if db_path:
        p = Path(db_path)
        possible_paths.append(p / db_file_name if p.is_dir() else p)

    env_path = os.environ.get("ACRER_DB_PATH")
    if env_path:
        p = Path(env_path)
        possible_paths.append(p / db_file_name if p.is_dir() else p)

    # Standard local directories (bundled package extdata first, then CWD and user cache)
    bundled_extdata = Path(__file__).resolve().parent / "extdata" / db_file_name
    possible_paths.extend([
        bundled_extdata,
        Path.cwd() / db_file_name,
        get_cache_dir() / db_file_name,
    ])

    chosen_path = None
    if not force_download:
        for path in possible_paths:
            if path and path.is_file() and path.stat().st_size > 0:
                chosen_path = path
                break

    if chosen_path is None:
        # Download from Zenodo
        cached_path = get_cache_dir() / db_file_name
        zenodo_url = f"https://zenodo.org/api/records/{ZENODO_RECORD_ID}/files/{db_file_name}/content"
        token = os.environ.get("ZENODO_PAT") or os.environ.get("ZENODO_TOKEN")

        headers = {"User-Agent": "ACRER-Python/1.0.1"}
        if token:
            headers["Authorization"] = f"Bearer {token}"

        req = urllib.request.Request(zenodo_url, headers=headers)
        print(f"Downloading '{db_file_name}' from Zenodo into {cached_path}...")
        try:
            with urllib.request.urlopen(req, timeout=900) as response, open(cached_path, "wb") as out_file:
                out_file.write(response.read())
            chosen_path = cached_path
        except Exception as err:
            raise RuntimeError(
                f"Could not locate SQLite DB file '{db_file_name}' locally,\n"
                f"and automatic download from Zenodo failed.\n"
                f"Error: {err}\n"
                f"Provide path via wageningen_conn(db_path=...) or set ACRER_DB_PATH."
            ) from err

    uri = f"file:{chosen_path.resolve()}?mode=ro" if read_only else str(chosen_path.resolve())
    conn = sqlite3.connect(uri, uri=read_only)
    return conn


def read_table(conn: sqlite3.Connection, table_name: str) -> pd.DataFrame:
    """Read a database table into a pandas DataFrame."""
    return pd.read_sql_query(f'SELECT * FROM "{table_name}"', conn)


def list_tables(conn: sqlite3.Connection) -> list[str]:
    """List all user tables in the database."""
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    return [row[0] for row in cursor.fetchall()]
