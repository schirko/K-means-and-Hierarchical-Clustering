"""Settings for the web tool, read from environment variables with safe defaults.

None of these is a secret. In Coolify they are set as ordinary environment
variables; locally the defaults apply.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

TITLE = "Customer Segmentation for Distributors"  # working title until the owner names the tool
FOOTER = "An IntelliDec LLC project."
ROBOTS = "noindex, nofollow, noarchive, nosnippet, noimageindex"  # the portfolio's privacy rule, repeated here
PROJECT_PAGE = "https://schirko.com/scott/customer-segmentation/"
CODE_URL = "https://github.com/schirko/K-means-and-Hierarchical-Clustering"

# The built-in demonstration: a sales export made from public data (scripts/make_sample_sales.py).
# It ships with the app and is read once at start-up; it is not a visitor's file.
SAMPLE_FILE = Path(__file__).resolve().parents[1] / "data" / "sample" / "iowa-sample-sales.csv"
SAMPLE_NAME = "iowa-sample-sales.csv"
# The Census Bureau's zip code centres (public domain), for "Where each group is". Shipped with the app, read once.
ZIP_CENTRES_FILE = Path(__file__).resolve().parents[1] / "data" / "raw" / "2025_Gaz_zcta_national.zip"
ZIP_CENTRES_SOURCE = "U.S. Census Bureau, 2025 Gazetteer Files (ZIP Code Tabulation Areas)"
SAMPLE_SOURCE = "Iowa Liquor Sales 2025, Iowa Department of Revenue"
SAMPLE_SOURCE_URL = "https://data.iowa.gov/catalog/dataset/1262"
SAMPLE_LICENCE = "CC BY 4.0"
SAMPLE_LICENCE_URL = "https://creativecommons.org/licenses/by/4.0/"


@dataclass(frozen=True)
class Settings:
    max_upload_mb: float = 50.0
    max_rows: int = 1_000_000
    hold_minutes: float = 30.0  # how long an idle file stays in memory
    max_held_mb: float = 300.0  # all visitors' files together
    sample_file: Path = SAMPLE_FILE  # the demonstration's file (tests may point elsewhere)
    zip_centres_file: Path = ZIP_CENTRES_FILE  # zip code centres for the map (tests may point elsewhere)

    @property
    def max_upload_bytes(self) -> int:
        return int(self.max_upload_mb * 1024 * 1024)

    @property
    def max_held_bytes(self) -> int:
        return int(self.max_held_mb * 1024 * 1024)

    @classmethod
    def from_env(cls) -> Settings:
        return cls(
            max_upload_mb=float(os.environ.get("MAX_UPLOAD_MB", cls.max_upload_mb)),
            max_rows=int(os.environ.get("MAX_ROWS", cls.max_rows)),
            hold_minutes=float(os.environ.get("HOLD_MINUTES", cls.hold_minutes)),
            max_held_mb=float(os.environ.get("MAX_HELD_MB", cls.max_held_mb)),
        )
