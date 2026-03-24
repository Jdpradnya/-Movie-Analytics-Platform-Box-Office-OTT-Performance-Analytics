import sys
import os
import shutil

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from pyspark.sql import SparkSession
from utils.data_validation import validate_dataframe
from utils.db_connection import get_snowflake_connection

import pandas as pd

# -----------------------------------------------------
# CREATE SPARK SESSION
# -----------------------------------------------------

spark = (
    SparkSession.builder
    .appName("NetflixIngestion")
    .getOrCreate()
)

# -----------------------------------------------------
# READ DATA (BRONZE)
# -----------------------------------------------------

df = spark.read.csv(
    "data/bronze/netflix_titles.csv",
    header=True,
    inferSchema=True,
    multiLine=True,
    escape='"'
)

# -----------------------------------------------------
# DATA VALIDATION
# -----------------------------------------------------

required_columns = ["show_id", "title"]

valid_df, rejected_df = validate_dataframe(df, required_columns)

# counts
valid_count = valid_df.count()
rejected_count = rejected_df.count()
total_count = valid_count + rejected_count

print("Valid Count:", valid_count)
print("Rejected Count:", rejected_count)

valid_df.show(5, truncate=False)
rejected_df.show(5, truncate=False)

# -----------------------------------------------------
# SAVE REJECTED RECORDS
# -----------------------------------------------------

reject_path = "data/rejected/netflix_rejected.csv"

if os.path.exists("data/rejected/netflix_rejected"):
    shutil.rmtree("data/rejected/netflix_rejected")

if rejected_count > 0:
    rejected_pd = rejected_df.toPandas()
    os.makedirs("data/rejected", exist_ok=True)
    rejected_pd.to_csv(reject_path, index=False)
    print(f"Rejected records saved to {reject_path}")
else:
    print("No rejected records found")

# -----------------------------------------------------
# CONVERT VALID DATA TO PANDAS
# -----------------------------------------------------

pandas_df = valid_df.toPandas()
pandas_df = pandas_df.where(pd.notnull(pandas_df), None)

# -----------------------------------------------------
# LOAD INTO SNOWFLAKE (RAW)
# -----------------------------------------------------

conn = get_snowflake_connection()
cursor = conn.cursor()

insert_query = """
INSERT INTO NETFLIX_RAW
(show_id, type, title, director, cast, country, date_added,
release_year, rating, duration, listed_in, description)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

values = [
    tuple(None if pd.isna(x) else x for x in row)
    for row in pandas_df.values
]

cursor.executemany(insert_query, values)
conn.commit()

cursor.close()
conn.close()

print("Data loaded into RAW.NETFLIX_RAW")

# -----------------------------------------------------
# RECONCILIATION CHECK
# -----------------------------------------------------

conn = get_snowflake_connection()
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM NETFLIX_RAW")
db_count = cursor.fetchone()[0]

cursor.close()
conn.close()

print(f"Source Count: {total_count}")
print(f"Loaded Count (Snowflake): {db_count}")

if total_count == db_count:
    print("Reconciliation SUCCESS ✅")
    reconciliation_status = "SUCCESS"
else:
    print("Reconciliation FAILED ❌")
    reconciliation_status = "FAILED"

# -----------------------------------------------------
# OPS LOGGING (MONITORING)
# -----------------------------------------------------

conn = get_snowflake_connection()
cursor = conn.cursor()

insert_log_query = """
INSERT INTO OPS.PIPELINE_LOGS
(PIPELINE_NAME, TOTAL_RECORDS, VALID_RECORDS, REJECTED_RECORDS, LOAD_TIME)
VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP)
"""

cursor.execute(
    insert_log_query,
    (
        "NETFLIX_INGESTION",
        total_count,
        valid_count,
        rejected_count
    )
)

conn.commit()

cursor.close()
conn.close()

print("Pipeline log inserted into OPS.PIPELINE_LOGS")