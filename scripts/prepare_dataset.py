from pathlib import Path
import pandas as pd

project_root = Path(__file__).resolve()

project_root = project_root.parent.parent

data_folder = project_root / 'data'

path_to_input_data = data_folder / 'Online_Retail.xlsx'

path_to_output_data = data_folder / 'online_retail_output.csv'

if not path_to_input_data.is_file():
    raise FileNotFoundError(f'Input dataset not found at: {path_to_input_data}')

print("Validation successful!")

column_types = {
    "InvoiceNo":"string", 
    "StockCode":"string", 
    "CustomerID":"string"
    }

retail_data_file = pd.read_excel(path_to_input_data, dtype=column_types, engine="openpyxl")

print("Data parsed successfully!")

print(retail_data_file.head())

print(retail_data_file.dtypes)

retail_data_file.info()

print(retail_data_file.shape)

print(retail_data_file.columns)

print("This is the sum of missing values per column:\n", retail_data_file.isna().sum())

print("This is the missing percentage of values in the file per column:\n",(retail_data_file.isna().mean() * 100).round(2),"%")

print("Amount of duplicate data:", retail_data_file.duplicated(keep='first').sum())

print("Statistics:\n", retail_data_file.describe())

retail_data_file.to_csv(path_or_buf=path_to_output_data, index=False)

if not path_to_output_data.is_file():
    raise FileNotFoundError(f'Input dataset not found at: {path_to_output_data}')

print("Successfully exported to data folder!")

file_metadata = Path.stat(path_to_output_data)

print(f"File size in megabytes: {(file_metadata.st_size/(1024**2)):.2f}")