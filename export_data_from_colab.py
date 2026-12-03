# ==================================================
# COLAB EXPORT CELL
# Paste this as a NEW cell at the very END of your PySpark notebook,
# after every analysis cell has been run, then run it.
# It creates the 8 small CSV files the dashboard needs and downloads them
# to your computer as one file called streamlit_data.zip.
# ==================================================

import os
import shutil

needed = ["kpi_df", "perf_df", "degree_df", "spec_df",
          "uni_df", "country_df", "course_stats", "MIN_COUNT"]
missing = [v for v in needed if v not in globals()]
if missing:
    raise RuntimeError("Run all notebook cells first. Missing: " + ", ".join(missing))

DATA = "/content/streamlit_data"
os.makedirs(DATA, exist_ok=True)

kpi_df.toPandas().to_csv(f"{DATA}/kpi.csv", index=False)
perf_df.toPandas().to_csv(f"{DATA}/perf.csv", index=False)
degree_df.toPandas().to_csv(f"{DATA}/degree.csv", index=False)
spec_df.toPandas().to_csv(f"{DATA}/spec.csv", index=False)
uni_df.toPandas().to_csv(f"{DATA}/uni.csv", index=False)
country_df.toPandas().to_csv(f"{DATA}/country.csv", index=False)
course_stats.toPandas().to_csv(f"{DATA}/course.csv", index=False)

with open(f"{DATA}/meta.csv", "w") as f:
    f.write(f"MIN_COUNT\n{int(MIN_COUNT)}\n")

# Zip the 8 files and download the zip
shutil.make_archive("/content/streamlit_data", "zip", DATA)
for name in sorted(os.listdir(DATA)):
    print(f"{name:12s} {os.path.getsize(os.path.join(DATA, name)) / 1024:8.1f} KB")

from google.colab import files
files.download("/content/streamlit_data.zip")
