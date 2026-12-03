# Student Intelligence: Global Student Analytics Dashboard

An interactive business-intelligence dashboard that explores student demographics, academic performance,
degrees, specializations, universities, countries and courses.

**Live dashboard:** (https://student-intelligence.streamlit.app/)

## What it shows

| Page | Question it answers |
|---|---|
| Overview | What does the global student market look like? |
| 01 Degree Market | Which degrees attract the most students and how do they perform? |
| 02 Specialization Trends | Which specializations are most popular and how do they compare? |
| 03 Institutional Analysis | How do universities compare, and where does one sit among its peers? |
| 04 Geographical Markets | Which countries enrol the most students and how do they perform? |
| 05 Course Portfolio | Which courses are most popular and which perform best and worst? |

Charts are interactive (hover, filter, sort) and use a light pastel theme.

## How it was built

1. **Data preparation (PySpark, Google Colab).** A public Kaggle dataset of student records was cleaned and
   summarised with PySpark: KPIs, performance categories, and rankings by degree, specialization, university,
   country and course.
2. **Export.** The summary tables were saved as eight small CSV files in the `data/` folder.
3. **Dashboard (Streamlit and Plotly).** `app.py` reads those CSV files and draws the dashboard.

Rankings by average marks only include groups with at least the minimum student count used in the PySpark
analysis (stored in `data/meta.csv`), so small groups do not distort the results.

## Run it on your own computer

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501 in your browser.

## Project files

```
app.py                      the dashboard
requirements.txt            Python packages needed
export_data_from_colab.py   Colab cell that creates the CSV files
data/                       the 8 summary CSV files
.streamlit/config.toml      pastel colour theme
```

## Data source

Students dataset on Kaggle: https://www.kaggle.com/datasets/abdulhaseeb0330/students-data-1crore-dataset
The original file is not included here. Only the aggregated summary tables are.
The dataset is synthetic (for example, some country names are fictional), so the findings illustrate
analytical technique rather than real-world education trends.

## Tools

Python, PySpark, Pandas, Streamlit, Plotly

## Author

Shivi Garg
