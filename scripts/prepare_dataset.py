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

column_types = {"InvoiceNo":"string", "StockCode":"string", "CustomerID":"string"}

retail_data_file = pd.read_excel(path_to_input_data, dtype=column_types, engine="openpyxl")

print("Data parsed successfully!")

print(retail_data_file.head())

print(retail_data_file.dtypes)

retail_data_file.info()

print(retail_data_file.shape)

print(retail_data_file.columns)