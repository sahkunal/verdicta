import pandas as pd

df = pd.read_parquet("data/raw/meta/2023.parquet")
print("rows:", len(df))
print("columns:", list(df.columns))
print(df.dtypes)
pd.set_option("display.max_colwidth", 80)
pd.set_option("display.width", 200)
print(df.head(3).T)
