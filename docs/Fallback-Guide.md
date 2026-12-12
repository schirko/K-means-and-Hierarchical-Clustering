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
pip install -r requirements.txt
python -m pytest
```

4. Open the folder in PyCharm and select the `.venv` interpreter.

## Things that are not in the repository

| Item | Where to get it back |
|---|---|
| `.venv\` | Recreated by step 2 |
| `.idea\` | Recreated by PyCharm when the folder is opened |
| `r-original\` (college R script and write-up) | Download both files from https://github.com/schirko/K-means-and-Hierarchical-Clustering-Using-R into a new `r-original\` folder |
| `data\raw\wholesale-customers.csv` (until it is committed) | Fetched from UCI automatically the first time the data loader runs |

Phase 2 data downloads and tool setup are added here as they are built.

---
IntelliDec LLC
