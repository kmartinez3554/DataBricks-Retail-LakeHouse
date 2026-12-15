from pathlib import Path
import pandas as pd
import sys

def resolve_paths() -> tuple[Path, Path]:
    """ Function determines the project's input and output dataset locations independently of the current working directory. Returns a tuple containing two paths. """
    project_root = Path(__file__).resolve()

    project_root = project_root.parent.parent

    data_folder = project_root / 'data'

    path_to_input_data = data_folder / 'Online_Retail.xlsx'

    path_to_output_data = data_folder / 'online_retail_output.csv'

    return (path_to_input_data, path_to_output_data)

def load_dataset(path_to_input_data: Path, column_types: dict[str, str]) -> pd.DataFrame:
    """ Function validates and loads the original excel dataset. Returns a pandas dataframe"""
    if not path_to_input_data.is_file():
        raise FileNotFoundError(f'Input dataset not found at: {path_to_input_data}')
    print("Validation successful!")

    retail_data_file = pd.read_excel(path_to_input_data, dtype=column_types, engine="openpyxl")
    print("Data parsed successfully!")

    return retail_data_file

def profile_dataset(retail_data_file: pd.DataFrame) -> None:
    """ Function displays dataset characteristics for data profiling. Returns None """
    print(retail_data_file.head())
    print(retail_data_file.dtypes)

    retail_data_file.info()

    print(retail_data_file.shape)
    print(retail_data_file.columns)
    print("This is the sum of missing values per column:\n", retail_data_file.isna().sum())
    print("This is the missing percentage of values in the file per column:\n",(retail_data_file.isna().mean() * 100).round(2),"%")

    print("Amount of duplicate data:", retail_data_file.duplicated(keep='first').sum())

    print("Statistics:\n", retail_data_file.describe())


def export_dataset(retail_data_file: pd.DataFrame, path_to_output_data: Path) -> None:
    """Function exports and writes dataset to csv file. Returns None """
    retail_data_file.to_csv(path_or_buf=path_to_output_data, index=False)

    if not path_to_output_data.is_file():
        raise FileNotFoundError(f'Output dataset not found at: {path_to_output_data}')

    print("Successfully exported to data folder!")

    file_metadata = path_to_output_data.stat()

    print(f"File size in MiB: {(file_metadata.st_size/(1024**2)):.2f}")

    print("Dataset can be found at:",path_to_output_data)

def validate_export(retail_data_file: pd.DataFrame, path_to_output_data: Path, column_types: dict[str, str]) -> None:
    """ Function validates the exported file. Returns None """
    exported_dataframe = pd.read_csv(filepath_or_buffer=path_to_output_data, dtype=column_types, parse_dates=["InvoiceDate"], date_format="%Y-%m-%d %H:%M:%S")

    print(exported_dataframe.head())

    print(exported_dataframe.dtypes)

    if not exported_dataframe.shape == retail_data_file.shape:
        raise ValueError('Unexpected dataset dimensions.')

    if not retail_data_file.columns.equals(exported_dataframe.columns):
        raise ValueError('Schema names do not match.')

    print("Structural validation successful!")

    original_missing_counts = retail_data_file.isna().sum()
    exported_missing_counts = exported_dataframe.isna().sum()

    if not original_missing_counts.equals(exported_missing_counts):
        raise ValueError("Unexpected amount of missing value counts.")
    
    print("Missing-value validation successful!")

    original_dtypes = retail_data_file.dtypes
    exported_dtypes = exported_dataframe.dtypes

    if not original_dtypes.equals(exported_dtypes):
        raise ValueError(f'Difference in dtypes:\n {original_dtypes.compare(exported_dtypes, result_names=('Original', 'Exported'))}')
    
    print("Data types match!")

    if not retail_data_file.equals(exported_dataframe):
        raise ValueError("Dataframes do not match.")

    print("Full content validation successful!")
    
def main() -> None:
    """ Main function for program """
    column_types = {
        "InvoiceNo":"string", 
        "StockCode":"string", 
        "Description":"string",
        "Quantity":"int64",
        "UnitPrice":"float64",
        "CustomerID":"string",
        "Country":"string"
    }

    path_to_input_data, path_to_output_data = resolve_paths()
    retail_data_file = load_dataset(path_to_input_data, column_types)
    profile_dataset(retail_data_file)
    export_dataset(retail_data_file, path_to_output_data)
    validate_export(retail_data_file, path_to_output_data, column_types)

    print("Dataset preparation completed successfully!")


if __name__ == '__main__':
    sys.exit(main())