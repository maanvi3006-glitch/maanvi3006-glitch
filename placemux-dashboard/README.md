# PLACEMUX Dashboard

A Streamlit dashboard for PLACEMUX analytics, built with sample student, assessment, and placement data.

## Overview

This project provides an interactive dashboard for analyzing student progress, skill scores, placement funnels, and trends across colleges.

## Setup

1. Open the `placemux-dashboard` folder in VS Code.
2. Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Run the app:

```bash
streamlit run dashboard.py
```

## Features

* KPI metrics for students and placements
* Interactive college, skill, and placement filters
* Level distribution and college comparison
* Skill score and pass rate analysis
* Placement funnel and package distribution
* Signup trend and skill heatmap
* Analytic insights for failure skill and best performing college

## Folder structure

```
placemux-dashboard/
│
├── dashboard.py
├── requirements.txt
├── README.md
├── DASHBOARD_GUIDE.md
│
├── data/
│   ├── assessments.csv
│   ├── placements.csv
│   └── students.csv
│
└── utils/
    └── data_loader.py
```
