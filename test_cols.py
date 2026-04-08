import trino
import pandas as pd

conn = trino.dbapi.connect(
    host='localhost',
    port=8080,
    user='admin',
    catalog='iceberg',
    schema='silver',
)
query = "SELECT column_name FROM information_schema.columns WHERE table_name = 'flight_with_weather_2024';"
df = pd.read_sql(query, conn)
print(df["column_name"].tolist())
