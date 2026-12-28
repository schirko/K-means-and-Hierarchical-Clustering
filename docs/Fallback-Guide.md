# Fallback Guide — K-means and Hierarchical Clustering

How to rebuild the project's code and local setup from scratch. For everything outside the PC (accounts, hosting, DNS, data), see [Disaster-Recovery.md](Disaster-Recovery.md).

## Rebuild the local project

1. Install Git, Python and PyCharm.
2. Clone the repository and create the virtual environment:

```powershell
git clone https://github.com/schirko/K-means-and-Hierarchical-Clustering.git
cd K-means-and-Hierarchical-Clustering
python -m venv .venv
.venv\Scripts\activate
```

3. Install the packages and confirm the tests pass:

```powershell
.venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
python -m pre_commit install
python -m pytest
```

4. Install gitleaks once on the PC (`winget install Gitleaks.Gitleaks`), which the commit check needs (Training-Guide.md, "The automatic checks").
5. Open the folder in PyCharm and select the `.venv` interpreter.

## Things that are not in the repository

| Item | Where to get it back |
|---|---|
| `.venv\` | Recreated by step 2 |
| `.idea\` | Recreated by PyCharm when the folder is opened |
| `.env` (holds `SITE_DIR`, where the portfolio page is built) | Recreate it as described in Training-Guide.md, *Build and publish the portfolio page*. It holds no secret |
| `data\raw\iowa_liquor_sales_2025_1262_rows.zip` (653 MB) | Download again from the address in `data\README.md`. The tables built from it are in the repository, so this is only needed to rebuild them |
| `r-original\` (earlier assignment files, background only) | Download both files from https://github.com/schirko/K-means-and-Hierarchical-Clustering-Using-R into a new `r-original\` folder |

The Census zip code file (`data\raw\2025_Gaz_zcta_national.zip`) is in the repository, so a clone brings it back. If it is ever needed again from its source, the address is in `data\README.md`.

## Renaming or moving the project folder

1. Rebuild the virtual environment: its launchers keep the old path. Delete `.venv\`, then repeat steps 2 and 3 above.
2. In PyCharm, point the interpreter at the new `.venv`.
3. Update everything else that holds the path: IntelliDec Desk's `projects.json`, the backup job, and the Claude project's instructions (the "Project folder" line).
4. Run the tests to confirm.

Tool setup is added here as it is built.

---
IntelliDec LLC
