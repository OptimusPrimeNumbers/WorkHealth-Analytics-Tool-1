# WorkHealth-Analytics-Tool-1
WorkHealth Analytics Tool-1 (WHAT-1) is an interactive Dash-based dashboard for analyzing workplace mental and physical health data. It enables filtering across demographics, benefits, care options, and outcomes to reveal insights on culture, stigma, and business impact through advanced visual analytics.

# Dataset from Kaggle
https://www.kaggle.com/datasets/osmi/mental-health-in-tech-survey

## Installation

Install dependencies using:

```bash
pip install -r requirements.txt
````


# Contributions & Feedback

This project is open to improvements and feedback. Suggestions, issue reports, and enhancements are welcome and encouraged to further develop the tool and its analytical capabilities.



# WorkHealth Analytics Tool-1 (WHAT-1)

**WorkHealth Analytics Tool-1 (WHAT-1)** is an interactive analytics dashboard designed to explore, filter, and visualize workplace mental and physical health data. The tool supports data-driven insights into organizational culture, employee well-being, stigma, and the business impact of health-related policies.

Built with **Dash**, **Plotly**, and **Pandas**, WHAT-1 enables decision-makers, analysts, and researchers to investigate how demographics, benefits, care options, and managerial support relate to employee health outcomes and work performance.

---

## Key Features

### Interactive Dashboard
- Fully interactive web application built with Dash
- Dynamic filtering across demographics, departments, benefits, care options, and outcomes
- Click-to-filter visualizations for exploratory analysis

### Advanced Visual Analytics
- Demographic breakdowns (age, gender, department)
- Overlay bar charts comparing filtered subsets to the full population
- Stacked and normalized percentage views
- Parallel categories flow analysis:
  - **Benefits → Care Options → Work Interference**
- Heatmaps revealing cultural and managerial support patterns
- Stigma and equality analysis comparing mental vs. physical health perceptions

### Business & Culture Insights
- Identifies gaps between benefit availability and employee awareness
- Highlights potential stigma related to mental health disclosure
- Supports ROI-driven discussions around workplace health initiatives
- Enables comparison of perceived consequences for mental vs. physical health issues

### Usability & Design
- Toggle between color and grayscale themes
- Responsive layout with collapsible sections
- Smooth animated transitions
- Clear KPI indicators for filtered vs. total population

---

## Technical Overview

- **Frontend / App Framework:** Dash
- **Visualization:** Plotly (Express & Graph Objects)
- **Data Handling:** Pandas

### Architecture
- Modular figure generation and styling
- Centralized filtering logic
- Robust handling of empty data, missing categories, and NaN values
- Extensible design allowing new visuals and filters with minimal refactoring

The visualization utilities and chart logic are implemented in the `_figures` module for maintainability and consistency, while the main Dash application (`Strategic_Dashboard`) orchestrates layout, callbacks, filtering, and state management.

---

## Intended Use Cases
- HR analytics and organizational health assessments
- Workplace mental health research and reporting
- Executive dashboards for culture, risk, and ROI evaluation
- Academic or applied data science projects involving survey data

---

## Status
This project is suitable for **academic, analytical, and prototype business use**. It can be adapted for production environments with authentication, deployment configuration, and secure data sourcing.
