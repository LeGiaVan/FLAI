import trino
import pandas as pd

conn = trino.dbapi.connect(
    host='localhost', # I will map port to localhost or use trino container
    port=8080,
    user='admin',
    catalog='iceberg',
    schema='gold',
)

def run_query(query):
    print(f"Executing: {query}")
    df = pd.read_sql(query, conn)
    print(df)
    print("-" * 50)

run_query("SELECT COUNT(*) FROM fact_flight")
run_query("SELECT COUNT(*) FROM dim_airline")
run_query("SELECT COUNT(*) FROM fact_flight WHERE airline_key IS NOT NULL")
run_query("SELECT flight_status, COUNT(*) FROM fact_flight GROUP BY flight_status")
run_query("SELECT airline_key, COUNT(*) FROM fact_flight GROUP BY airline_key LIMIT 5")
