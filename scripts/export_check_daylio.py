import pandas as pd
df = pd.read_csv("raw/daylio/daylio_export.csv")
print(df.columns.tolist())
print(df.head())