from pyspark.sql import DataFrame
from pyspark.sql import functions as sf

def validate_structure(source_df: DataFrame, target_df: DataFrame) -> int:
    """ Validates the structure of the source and target DataFrames, raises a ValueError if the structure does not match. Returns validated source row count."""

    source_row_count = source_df.count()
    target_row_count = target_df.count()

    if source_row_count != target_row_count:
        raise ValueError(f'The row count in the source DataFrame ({source_row_count}) does not match the row count in the target DataFrame ({target_row_count}).')

    if source_df.columns != target_df.columns:
        raise ValueError(f'The columns in the source DataFrame ({source_df.columns}) do not match the columns in the target DataFrame ({target_df.columns}).')

    source_dtypes = source_df.dtypes
    target_dtypes = target_df.dtypes

    if source_dtypes != target_dtypes:
        raise ValueError(f'The data types in the source DataFrame ({source_dtypes}) do not match the data types in the target DataFrame ({target_dtypes}).')

    print("Structural validation successful!")

    return source_row_count

def validate_null_counts(source_df: DataFrame, target_df: DataFrame) -> None:
    """ Validates the null contents of the source and target DataFrames, raises a ValueError if the null contents do not match."""

    source_nulls = get_null_counts(source_df)
    target_nulls = get_null_counts(target_df)

    if source_nulls != target_nulls:
        raise ValueError(f'The null contents in the source DataFrame ({source_nulls}) do not match the null contents in the target DataFrame ({target_nulls}).')

    print("Null contents validation successful!")


def get_null_counts(df : DataFrame) -> dict[str, int]:
    """ Returns a dictionary of column names and the number of null values in each column."""

    null_expressions = list()

    for col in df.columns:
        null_expressions.append(sf.count(sf.when(sf.col(col).isNull(), 1)).alias(f"missing_{col}"))

    null_count_row = df.agg(
        *null_expressions
    ).first()

    null_counts = null_count_row.asDict()

    return(null_counts)


def validate_content(source_df: DataFrame, target_df: DataFrame, business_columns: list[str]) -> None:
    """ Validates the content of the source and target DataFrames and compares selected columns while accounting for duplicate records. Raises a ValueError if the content does not match."""

    filtered_source_df = source_df.select(*business_columns)

    filtered_target_df = target_df.select(*business_columns)

    missing_records = filtered_source_df.exceptAll(filtered_target_df).count()

    unexpected_records = filtered_target_df.exceptAll(filtered_source_df).count()

    if missing_records != 0 or unexpected_records != 0:
        raise ValueError(f"Found {missing_records} missing records and {unexpected_records} unexpected records in the target DataFrame.")
    print("Full content validation successful!")


def validate_metadata(target_df: DataFrame, expected_row_count: int, expected_source_path: str, expected_batch_id: str) -> None:
    """ Validates the metadata of the target DataFrame, raises a ValueError if the metadata does not match."""

    target_row = target_df.agg(
        sf.count("*").alias("total_records"),
        sf.countDistinct(target_df.ingestion_batch_id).alias("distinct_ingestion_batches"),
        sf.countDistinct(target_df.source_file).alias("distinct_source_files"),
        sf.countDistinct(target_df.ingestion_timestamp).alias("distinct_ingestion_timestamps"),
        sf.count(sf.when(target_df.ingestion_batch_id.isNull(), 1)).alias("missing_ingestion_batch_id"),
        sf.count(sf.when(target_df.ingestion_batch_id != expected_batch_id, 1)).alias("incorrect_ingestion_batch_id"),
        sf.count(sf.when(target_df.source_file.isNull(), 1)).alias("missing_source_file"),
        sf.count(sf.when(target_df.source_file != expected_source_path, 1)).alias("incorrect_source_file"),
        sf.count(sf.when(target_df.ingestion_timestamp.isNull(), 1)).alias("missing_ingestion_timestamp"),
    ).first()

    target_metadata_metrics = target_row.asDict()

    expected_values = {
        "total_records": expected_row_count,
        "distinct_ingestion_batches": 1,
        "distinct_source_files": 1,
        "distinct_ingestion_timestamps": 1,
        "missing_ingestion_batch_id": 0,
        "incorrect_ingestion_batch_id": 0,
        "missing_source_file": 0,
        "incorrect_source_file": 0,
        "missing_ingestion_timestamp": 0
    }

    for key, value in expected_values.items():
        if target_metadata_metrics[key] != value:
            raise ValueError(f"Expected {value} for {key}, but found {target_metadata_metrics[key]}.")
    print("Metadata validation successful!")


def validate_bronze(source_df: DataFrame, target_df: DataFrame, business_columns: list[str], expected_source_path: str, expected_batch_id: str) -> None:
    """Function coordinates structural, null count, content, and metadata validations for the bronze layer. Raises a ValueError if any of the validations fail."""

    row_count = validate_structure(source_df, target_df)
    validate_null_counts(source_df, target_df)
    validate_content(source_df, target_df, business_columns)
    validate_metadata(target_df, row_count, expected_source_path, expected_batch_id)

    print("Bronze Validation successful!")

