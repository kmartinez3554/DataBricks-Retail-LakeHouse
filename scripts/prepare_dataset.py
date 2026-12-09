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
    "Description":"string",
    "Quantity":"int64",
    "UnitPrice":"float64",
    "CustomerID":"string",
    "Country":"string"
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
    raise FileNotFoundError(f'Output dataset not found at: {path_to_output_data}')

print("Successfully exported to data folder!")

file_metadata = path_to_output_data.stat()

print(f"File size in MiB: {(file_metadata.st_size/(1024**2)):.2f}")

print("Dataset can be found at:",path_to_output_data)

exported_dataframe = pd.read_csv(filepath_or_buffer=path_to_output_data, dtype=column_types, parse_dates=["InvoiceDate"], date_format="%Y-%m-%d %H:%M:%S")

print(exported_dataframe.head())

print(exported_dataframe.dtypes)

if not exported_dataframe.shape == retail_data_file.shape:
    raise ValueError(f'Unexpected dataset dimenisons.')

if not retail_data_file.columns.equals(exported_dataframe.columns):
    raise ValueError(f'Schema names do not match.')

print("Structural validation successful!")

original_missing_counts = retail_data_file.isna().sum()
exported_missing_counts = exported_dataframe.isna().sum()

if not original_missing_counts.equals(exported_missing_counts):
    raise ValueError("Unexpected amount of missing value counts.")
else:
    print("Missing-value validation successful!")

original_dtypes = retail_data_file.dtypes
exported_dtypes = exported_dataframe.dtypes

if not original_dtypes.equals(exported_dtypes):
    print(f'Difference in dytypes:\n {original_dtypes.compare(exported_dtypes, result_names=('Original', 'Exported'))}')
else:
    print("Data types match!")

if not retail_data_file.equals(exported_dataframe):
    raise ValueError("Dataframes do not match.")
else:
    print("Full content validation successful!\nDataset preparation completed successfully!")
    