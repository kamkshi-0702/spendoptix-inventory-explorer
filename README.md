# SpendOptix — Digital Inventory Explorer

An interactive inventory exploration tool built for media planners to discover, compare and evaluate Indian digital advertising inventory across OTT, CTV and Web platforms.

## Overview

SpendOptix Inventory Explorer helps planners explore advertising opportunities using inventory characteristics, pricing and estimated audience insights.

The application transforms a sample inventory dataset into an interactive dashboard with filtering, audience estimation, property-level insights and campaign budget planning.

## Features

- **Inventory exploration:** Browse and compare digital advertising properties.
- **Interactive filters:** Filter by inventory type, content category, language, media format, platform, CPM and audience characteristics.
- **Audience insights:** Explore estimated gender, age and household income distributions.
- **Reach estimation:** Calculate directional target audience reach using estimated demographic shares.
- **Property intelligence:** View individual property characteristics, audience profiles and confidence levels.
- **CPM analysis:** Compare floor CPM values and inventory pricing.
- **Campaign budget estimator:** Estimate media costs using planned impressions and floor CPM.
- **Data export:** Download filtered inventory as a CSV file.
- **Visual analytics:** Explore inventory distribution, CPM and estimated audience reach.

## Technology Stack

- Python
- Streamlit
- Pandas
- NumPy
- Plotly

## Project Structure

```text
spendoptix-inventory-explorer/
│
├── streamlit_app.py
├── inventory_sample_original.csv
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/kamkshi-0702/spendoptix-inventory-explorer.git
cd spendoptix-inventory-explorer
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the application

```bash
streamlit run streamlit_app.py
```

The application will be available at:

`http://localhost:8501`

## Audience Estimation Methodology

The application uses heuristic audience profiles to estimate campaign reach.

The directional estimation formula is:

```text
Estimated Target Reach =
Monthly Users × Gender Share × Age Share × Metro Share
```

Audience profiles are assigned using property-level assumptions based on content type, platform and expected audience characteristics.

## Data Quality & Limitations

- Missing numerical values are handled using inventory-type median imputation.
- Property naming variations are normalised to reduce duplicate listings.
- Audience distributions are estimates, not verified publisher measurements.
- Metro audience share is directional and does not represent verified city-level reach.
- Combined reach across properties may contain audience overlap and is not deduplicated unique-person reach.
- Campaign costs are indicative estimates and may differ from actual negotiated media rates.

All estimated values should be validated against publisher or platform data before campaign execution.

## Purpose

Developed as part of the SpendOptix Junior Product Manager assignment to demonstrate product thinking, data exploration, audience-led inventory discovery and campaign planning.

---

**Built with Python and Streamlit.**
