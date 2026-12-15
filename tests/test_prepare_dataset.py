from scripts.prepare_dataset import resolve_paths, load_dataset, profile_dataset, export_dataset, validate_export
from pathlib import Path
import pytest
import pandas as pd

@pytest.fixture
def sample_retail_dataset() -> tuple[pd.DataFrame, dict[str, str]]:
    """ Creates sample retail dataset used for tests """

    column_types = {
        "InvoiceNo":"string", 
        "StockCode":"string", 
        "Description":"string",
        "Quantity":"int64",
        "UnitPrice":"float64",
        "CustomerID":"string",
        "Country":"string"
    }

    d = {
        "InvoiceNo": ['001', '002', '003'], 
        "StockCode": ['123', '231', '321'], 
        "Description": ['Mug', 'Cup', None], 
        "Quantity": [2, 5, -1], 
        "InvoiceDate": ["2026-12-10 12:12:12", "2026-12-11 11:11:11", "2026-12-10 10:10:10"],
        "UnitPrice": [5.00, 10.00, 15.00],
        "CustomerID": ['00042', None, '00044'],
        "Country": ['US', 'CA', 'MX']
        }

    df = pd.DataFrame(data=d)

    df = df.astype(column_types)

    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], format="%Y-%m-%d %H:%M:%S")

    return (df, column_types)


def test_resolve_paths_returns_path_objects():
    """ Test verifies that variable returned is a tuple, has a length of 2, and both elements are Paths """
    data = resolve_paths()

    assert isinstance(data, tuple)
    assert len(data) == 2
    assert isinstance(data[0], Path)
    assert isinstance(data[1], Path) 


def test_resolve_paths_returns_correct_locations():
    """ Test verifies that both paths lead to the correct locations """
    path_to_input_data, path_to_output_data = resolve_paths()

    assert path_to_output_data.name == "online_retail_output.csv"
    assert path_to_input_data.name == "Online_Retail.xlsx"
    assert path_to_output_data.parent.name == "data"
    assert path_to_input_data.parent.name == "data"
    assert path_to_output_data.is_absolute()
    assert path_to_input_data.is_absolute()


def test_load_dataset_raises_for_missing_file(tmp_path):
    """ Test verifies that load_dataset method raises correct exception when input file does not exist """

    column_types = dict()

    missing_file_path = tmp_path / "file.xlsx"

    with pytest.raises(FileNotFoundError, match="Input dataset not found at:"):
        load_dataset(missing_file_path, column_types)


def test_load_dataset_reads_valid_excel(tmp_path):
    """ Test creates a dataframe with three rows and three columns """

    column_types = {
        "InvoiceNo" : "string",
        "Quantity" : "int64",
        "UnitPrice" : "float64"
    }

    d = {"InvoiceNo": ['001', '002', '003'], "Quantity": [2, 5, 1], "UnitPrice": [2.50, 3.75, 10.00]}
    df = pd.DataFrame(data=d)

    df = df.astype(column_types)

    excel_file_path = tmp_path / "output.xlsx"

    df.to_excel(excel_file_path, index=False)

    test_df = load_dataset(excel_file_path, column_types)

    assert isinstance(test_df, pd.DataFrame)
    assert test_df.equals(df)


def test_load_dataset_enforces_column_types(tmp_path):
    """ Test verifies that load_dataset() respects column types provided by caller """

    column_types = {
        "InvoiceNo" : "string",
        "CustomerID" : "string",
        "Quantity" : "int64",
        "UnitPrice" : "float64"
    }

    d = {"InvoiceNo": ['001', '002', '003'], "CustomerID": ['00042', '00043', '00044'], "Quantity": [2, 5, 1], "UnitPrice": [5, 10, 15]}
    df = pd.DataFrame(data=d)

    excel_file_path = tmp_path / "output.xlsx"

    df.to_excel(excel_file_path, index=False)

    test_df = load_dataset(excel_file_path, column_types)

    for cname, ctype in column_types.items():
        if ctype == "string":
            assert test_df[cname].tolist() == df[cname].tolist()

        assert str(test_df[cname].dtype) == ctype
        

def test_profile_dataset_does_not_modify_data():
    """ Test verifes that dataset remains unchanged utilizing pd.testing.assert_frame_equal() """

    d = {"InvoiceNo": ['001', '002', '003', '001'], "Description": ['Mug', None, 'Plate', 'Mug'], "Quantity": [2, 5, -1, 2], "UnitPrice": [5.00, 10.00, 15.00, 5.00]}
    df = pd.DataFrame(data=d)

    copy_df = df.copy()
    profile_dataset(df)

    pd.testing.assert_frame_equal(df, copy_df, check_exact=True)


def test_export_dataset_creates_csv_file(tmp_path):
    """ Test verifies that export_dataset() succesfully creates a csv file at specified location """

    file_path = tmp_path / "output.csv"

    d = {"InvoiceNo": ['001', '002', '003'], "Quantity": [2, 5, 1], "UnitPrice": [5.00, 10.00, 15.00]}
    df = pd.DataFrame(data=d)

    export_dataset(df, file_path)

    assert file_path.is_file()
    assert file_path.stat().st_size > 0


def test_export_dataset_excludes_index(tmp_path):
    """ Test verifies that export_dataset() does not create any additional indexes """

    d = {"InvoiceNo": ['001', '002', '003'], "Quantity": [2, 5, 1], "UnitPrice": [5.00, 10.00, 15.00]}
    df = pd.DataFrame(data=d, index=[101, 102, 103])

    file_path = tmp_path / "output.csv"

    export_dataset(df, file_path)

    exported_df = pd.read_csv(filepath_or_buffer=file_path)

    assert exported_df.shape == df.shape
    assert exported_df.columns.equals(df.columns)


def test_validate_export_accepts_matching_datasets(tmp_path, sample_retail_dataset):
    """ Test verifies that validate_export() compares and matches datasets """

    (df, column_types) = sample_retail_dataset

    file_path = tmp_path / "output.csv"

    export_dataset(df, file_path)

    validate_export(df, file_path, column_types)


def test_validate_export_detects_record_removal(tmp_path, sample_retail_dataset):
    """ Test verifies that validate_export() detects when records have been accidentally removed from exported dataset """

    (df, column_types) = sample_retail_dataset

    df_copy = df.copy()

    df_copy = df_copy.drop(df_copy.index[1])

    file_path = tmp_path / "output.csv"

    export_dataset(df_copy, file_path)

    with pytest.raises(ValueError, match="Unexpected dataset dimensions."):
        validate_export(df, file_path, column_types)


def test_validate_export_detects_mismatched_column_names(tmp_path, sample_retail_dataset):
    """ Test verifies that validate_export() detects column names that are mismatched """

    (df, column_types) = sample_retail_dataset

    df_copy = df.copy()

    df_copy = df_copy.rename(columns={"Description": "ProductDescription"})

    file_path = tmp_path / "output.csv"

    export_dataset(df_copy, file_path)

    with pytest.raises(ValueError, match="Schema names do not match."):
        validate_export(df, file_path, column_types)

def test_validate_export_detects_mismatched_missing_value_counts(tmp_path, sample_retail_dataset):
    """ Test verifies that validate_export() detects when values are unexpectedly lost during the export process """

    (df, column_types) = sample_retail_dataset

    df_copy = df.copy()

    df_copy.loc[0, "Description"] = pd.NA

    file_path = tmp_path / "output.csv"

    export_dataset(df_copy, file_path)

    with pytest.raises(ValueError, match="Unexpected amount of missing value counts."):
        validate_export(df, file_path, column_types)

def test_validate_export_detects_mismatched_data_types(tmp_path, sample_retail_dataset):
    """ Test verifies that validate_export() detects data types that are mismatched """

    (df, column_types) = sample_retail_dataset

    df_copy = df.copy()

    copy_column_types = column_types.copy()

    copy_column_types["Quantity"] = "float64"

    file_path = tmp_path / "output.csv"

    export_dataset(df_copy, file_path)

    with pytest.raises(ValueError, match="Difference in dtypes:"):
        validate_export(df, file_path, copy_column_types)

def test_validate_export_detects_mismatched_cell_values(tmp_path, sample_retail_dataset):
    """ Test verifies that validate_export() detects incorrect data values when all other chekcs pass """

    (df, column_types) = sample_retail_dataset

    df_copy = df.copy()

    df_copy.loc[1, "Quantity"] = 999

    file_path = tmp_path / "output.csv"

    export_dataset(df_copy, file_path)

    with pytest.raises(ValueError, match="Dataframes do not match."):
        validate_export(df, file_path, column_types)