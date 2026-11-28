\# Aeron Weather Network — Data Quality Assessment



\*\*Name:\*\* \[Your Full Name]  

\*\*Email:\*\* \[Your Email Address]  

\*\*Video walkthrough:\*\* \[Your Unlisted YouTube or Drive Link]



\## Run



```bash

python checker.py "PATH\_TO\_DATASET"

```



The dataset folder must contain a `data` directory with the station CSV files and, where available, a `gps` directory.



\## Project overview



This project analyses an eight-station weather observation network to identify data-quality problems and assess suitability for a spring climate summary.



\## Files



\- `checker.py` — Automated data-quality checker.

\- `flags.csv` — Generated data-quality flags.

\- `report.html` — Network health report.

\- `DECISIONS.md` — Technical decisions, uncertainties and reasoning.

\- `ai\_logs/` — AI assistance and conversation records.



\## Checks performed



\- Required-column and timestamp validation.

\- Duplicate and conflicting timestamp detection.

\- Missing time interval detection.

\- Missing sensor values.

\- Broad physical-range screening.

\- GPS log availability checks.



\## Important note



The checker performs initial screening, not full scientific calibration. Raw data should be preserved, and uncertain measurements should be reviewed against GPS information, maintenance records and reference instruments.



The supplied confidential dataset is not included in this repository.



