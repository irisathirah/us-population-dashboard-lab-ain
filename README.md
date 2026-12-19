# US Population Dashboard | MAXD 5213 Streamlit Lab

**Student:** Nur Ain Athirah Binti Mohd Hanafi (M152520013)  
**Tutorial:** [Building a dashboard in Python using Streamlit](https://discuss.streamlit.io/t/building-a-dashboard-in-python-using-streamlit/60621)

An adapted interactive dashboard following the tutorial: population choropleth, heatmap, change metrics, donut chart, sortable state table, and trend comparison. Pandas handles data preparation; Altair and Plotly handle the charts.

## 1 — Open this folder in VS Code

Extract all contents of the ZIP into a folder, then open **that folder** in VS Code. The files `app.py` and `requirements.txt` must appear in the opened folder, not one level deeper.

## 2 — Install dependencies in VS Code PowerShell

```powershell
python -m pip install --use-feature=truststore --default-timeout=300 --retries=10 -r requirements.txt
```

If that reports `--use-feature=truststore` is invalid, use the same command without that flag. NumPy >=2 is included to avoid the NumPy/PyArrow conflict you encountered previously.

## 3 — Run

```powershell
python -m streamlit run app.py
```

Open http://localhost:8501 and test the year, palette, population threshold, state comparison, map, heatmap, and CSV download. Stop Tutorial 2 first by Ctrl+C, if port 8501 is occupied.

## 4 — Data source and offline use (IMPORTANT)

The app attempts to read the *full* 2010–2019 U.S. population table from:
https://raw.githubusercontent.com/dataprofessor/population-dashboard/master/data/us-population-2010-2019-reshaped.csv

If a network/SSL error prevents download, the app uses the bundled **verified sample of five states** and displays a clearly marked offline-preview warning. **For your final submission, it is strongly recommended to bundle the full original dataset**:

1. Open that raw CSV link in your browser.
2. Press Ctrl+S and save the file as `us-population-2010-2019-reshaped.csv`.
3. Place the file in this project's **data** folder (`data/us-population-2010-2019-reshaped.csv`).
4. Restart Streamlit. The offline-preview warning should disappear.
5. Upload the full CSV to GitHub along with the other files so your deployed app never depends on fetching the file at runtime.

The original CSV has columns `states,states_code,id,year,population`, possibly preceded by an unnamed index column; this app handles that index column automatically.

## 5 — GitHub and Streamlit Community Cloud

Create a new **Public** GitHub repository named `us-population-dashboard-lab`.
Upload `app.py`, `analysis_utils.py`, `requirements.txt`, `.streamlit/config.toml`, and the **data/** folder (full CSV if downloaded, and sample file). You do not need `RUN_APP.bat` in GitHub. Keep the folder structure. In particular, files should appear at repository root and not inside a second wrapper folder.

Go to https://share.streamlit.io and choose **Create app**:

- Repository: `irisathirah/us-population-dashboard-lab` (replace username if necessary)
- Branch: `main`
- Main file path: `app.py`
- App URL: pick a unique name, e.g. `ain-us-population-dashboard`

Click Deploy. Test the live dashboard in an incognito browser and **submit only the real URL ending in `.streamlit.app/`** to your lecturer. Neither the GitHub link nor `localhost` is the final URL.

## Data interpretation note

The original tutorial refers to a yearly net population change as "migration." That is not statistically equivalent to migration: changes also reflect births/deaths. This adapted dashboard deliberately calls it **population change**.

## Sources and credits

- Streamlit tutorial, Chanin Nantasenamat / Data Professor: https://discuss.streamlit.io/t/building-a-dashboard-in-python-using-streamlit/60621
- Data Professor project and CSV: https://github.com/dataprofessor/population-dashboard
- U.S. Census Bureau dataset: https://www.census.gov/data/datasets/time-series/demo/popest/2010s-state-total.html
