# Gies Academic Intelligence

An end-to-end academic analytics and decision-support
system designed to explore enrollment trends, student
retention, academic performance, predictive modeling
and institutional resource planning.

## Project Overview

This independent portfolio project demonstrates how
publicly available higher education data can be transformed
into actionable academic and operational insights.

The system integrates data engineering, business intelligence,
predictive analytics, a conversational interface and
automated executive reporting.

## Business Objectives

- Analyze historical academic enrollment trends.
- Evaluate student retention and academic performance.
- Forecast future enrollment.
- Compare predictive modeling techniques.
- Evaluate alternative enrollment growth scenarios.
- Estimate future academic resource requirements.
- Provide conversational access to academic indicators.
- Automate executive report generation and email delivery.

## System Architecture

```mermaid
flowchart TD
    A[Public Academic Data] --> B[Data Cleaning and Validation]
    B --> C[Processed Academic Datasets]
    C --> D[SQLite Database]
    D --> E[Predictive Analytics]
    D --> F[Streamlit Dashboard]
    D --> G[Academic Chatbot]
    E --> H[Scenario and Resource Planning]
    H --> I[Executive PDF Report]
    D --> I
    I --> J[Gmail API Delivery]
```

## Key Academic Insights

| Academic Indicator | Result |
|---|---:|
| Gies Enrollment - 2026 | 10,095 |
| Gies Enrollment - 2025 | 9,640 |
| Annual Enrollment Growth | 4.72% |
| University-wide Retention - 2025 | 94.88% |
| High-Growth Enrollment Scenario - 2031 | 12,884 |
| Additional Modeled Sections - 2031 | 328 |
| SQLite Database Tables | 16 |
| Final Report Pages | 10 |

## Predictive Modeling

Three forecasting approaches were evaluated using
historical enrollment data.

| Model | MAE | RMSE | MAPE |
|---|---:|---:|---:|
| Naive Baseline | 455.80 | 524.53 | 4.92% |
| Linear Regression | 2370.66 | 2385.51 | 24.95% |
| Holt Exponential Smoothing | 4720.57 | 5050.32 | 49.39% |

The naive baseline achieved the lowest prediction
error among the evaluated models.

Model selection was based on measured predictive
performance rather than model complexity.

## Enrollment Scenario Analysis

Four hypothetical enrollment growth scenarios were
developed for academic planning.

| Scenario | Annual Growth Assumption |
|---|---:|
| Declining | -2% |
| Stable | 0% |
| Moderate Growth | 3% |
| High Growth | 5% |

Scenario projections support exploratory resource
planning and are not official enrollment forecasts.

## Interactive Dashboard

The Streamlit application provides access to:

- Academic KPI monitoring
- Historical enrollment analysis
- Predictive modeling results
- Enrollment scenario comparisons
- Academic performance analysis
- Student retention analysis
- Academic resource planning

## Academic Intelligence Chatbot

A rule-based conversational interface enables users
to retrieve academic insights through natural-language
questions.

Capabilities include:

- Academic KPI retrieval
- Historical trend analysis
- Highest and lowest value identification
- Department comparisons
- Context-aware follow-up questions
- Forecast and scenario queries

## Automated Executive Reporting

The reporting system combines:

- Dynamic academic KPI extraction
- Executive summaries
- Analytical visualizations
- PDF report generation
- OAuth 2.0 authentication
- Gmail API email delivery

Manual execution of email delivery has been tested.
Scheduled cloud execution is under development.

[View the Executive Report](Reports/Gies_Academic_Intelligence_Final_Report.pdf)

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Database | SQLite, SQL |
| Predictive Analytics | Scikit-learn, Statsmodels |
| Visualization | Plotly, Matplotlib |
| Application | Streamlit |
| Reporting | PDF |
| Email Integration | Gmail API, OAuth 2.0 |
| Development | Google Colab |
| Version Control | GitHub |
| Planned Scheduling | GitHub Actions |

## Repository Structure

```text
Gies-Academic-Intelligence/
├── Raw_Data/
├── Processed_Data/
├── Reports/
│   └── Charts/
├── notebooks/
├── scripts/
├── .github/
│   └── workflows/
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Run the Dashboard Locally

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Launch the application from the repository root:

```bash
streamlit run app.py
```

## Data Source

University of Illinois Urbana-Champaign

Division of Management Information / DAIR public
institutional data resources:

https://dair.illinois.edu/access-data/

## Limitations

- Forecasting results depend on historical data availability.
- Scenario growth rates are hypothetical assumptions.
- Resource requirements are modeled estimates.
- Course enrollment counts may not represent unique students.
- University-wide retention indicators are not necessarily
  specific to Gies College of Business.
- The chatbot uses rule-based logic rather than a generative
  language model.

## Disclaimer

This is an independent academic analytics portfolio
project developed using publicly available institutional
data.

It is not affiliated with, endorsed by, or an official
reporting system of the University of Illinois or
Gies College of Business.

## Author

**Vaishnavi Ayyalasomayajula**

Independent Academic Analytics Portfolio Project
