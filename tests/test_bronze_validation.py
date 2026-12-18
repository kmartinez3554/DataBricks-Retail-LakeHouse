from pyspark.sql import SparkSession
import pytest
from scripts.bronze_validation import validate_structure, get_null_counts, validate_null_counts, validate_content, validate_metadata, validate_bronze
from pyspark.sql import functions as sf

@pytest.fixture
def sample_metadata_dataset(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity', 'Description']
    test_data = [('001', 2, 'Mug'), ('002', 5, None), ('003', 1, 'Plate'), ('001', 2, 'Mug')]

    source_df = spark.createDataFrame(test_data, schema=test_schema)

    expected_metadata_values = {
        'expected_row_count': 4,
        'expected_batch_id': 'batch_001',
        'expected_source_path': 'test/online_retail.csv',
        'ingestion_timestamp': '2011-12-10 12:00:00'
    }

    source_df = source_df.withColumns({
        'ingestion_batch_id': sf.lit(expected_metadata_values['expected_batch_id']),
        'source_file': sf.lit(expected_metadata_values['expected_source_path']),
        'ingestion_timestamp': sf.lit(expected_metadata_values['ingestion_timestamp']).cast("timestamp")
        })

    return (source_df, expected_metadata_values)



def test_spark_session_creates_dataframe(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity']
    test_data = [('001', 2), ('002', 5), ('003', 1)]

    df = spark.createDataFrame(test_data, schema=test_schema)

    assert df.count() == 3
    assert len(df.columns) == 2
    assert df.columns == ['InvoiceNo', 'Quantity']

def test_validate_structure_accepts_matching_dataframes(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity']
    test_data = [('001', 2), ('002', 5), ('003', 1)]

    source_df = spark.createDataFrame(test_data, schema=test_schema)
    target_df = spark.createDataFrame(test_data, schema=test_schema)

    row_count = validate_structure(source_df, target_df)

    assert row_count == 3

def test_validate_structure_detects_mismatched_row_counts(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity']
    test_data = [('001', 2), ('002', 5), ('003', 1)]
    target_test_data = [('001', 2), ('002', 5)]

    source_df = spark.createDataFrame(test_data, schema=test_schema)
    target_df = spark.createDataFrame(target_test_data, schema=test_schema)

    with pytest.raises(ValueError, match="The row count in the source DataFrame"):
        validate_structure(source_df, target_df)

def test_validate_structure_detects_unexpected_column_renaming(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity']
    test_data = [('001', 2), ('002', 5), ('003', 1)]

    source_df = spark.createDataFrame(test_data, schema=test_schema)

    target_df = source_df.withColumnRenamed('Quantity', 'Amount')

    with pytest.raises(ValueError, match="The columns in the source DataFrame"):
        validate_structure(source_df, target_df)

def test_validate_structure_detects_unexpected_column_order(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity']
    test_data = [('001', 2), ('002', 5), ('003', 1)]

    source_df = spark.createDataFrame(test_data, schema=test_schema)

    target_df = source_df.select(source_df.Quantity, source_df.InvoiceNo)

    with pytest.raises(ValueError, match="The columns in the source DataFrame"):
        validate_structure(source_df, target_df)

def test_validate_structure_detects_mismatched_types(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity']
    test_data = [('001', 2), ('002', 5), ('003', 1)]

    source_df = spark.createDataFrame(test_data, schema=test_schema)

    target_df = source_df.withColumn('Quantity', source_df.Quantity.cast("double"))

    with pytest.raises(ValueError, match="The data types in the source DataFrame"):
        validate_structure(source_df, target_df)

def test_get_null_counts_returns_correct_counts(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity', 'Description']
    test_data = [('001', 2, 'Mug'), ('002', 5, None), ('003', None, 'Plate'), ('004', 3, None)]

    source_df = spark.createDataFrame(test_data, schema=test_schema)

    expected_null_counts = {
        'missing_InvoiceNo': 0,
        'missing_Quantity': 1,
        'missing_Description': 2
    }

    test_dict = get_null_counts(source_df)

    assert expected_null_counts == test_dict

def test_validate_null_counts_accepts_matching_null_counts(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity', 'Description']
    test_data = [('001', 2, 'Mug'), ('002', 5, None), ('003', None, 'Plate'), ('004', 3, None)]

    source_df = spark.createDataFrame(test_data, schema=test_schema)
    target_df = spark.createDataFrame(test_data, schema=test_schema)

    validate_null_counts(source_df, target_df)

def test_validate_null_counts_detects_mismatched_null_counts(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity', 'Description']
    test_data = [('001', 2, 'Mug'), ('002', 5, None), ('003', None, 'Plate'), ('004', 3, None)]

    source_df = spark.createDataFrame(test_data, schema=test_schema)
    target_df = source_df.replace('Mug', None, 'Description')

    with pytest.raises(ValueError, match="The null contents in the source DataFrame"):
        validate_null_counts(source_df, target_df)

def test_validate_content_accepts_matching_content(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity', 'Description']
    test_data = [('001', 2, 'Mug'), ('002', 5, None), ('003', 1, 'Plate'), ('001', 2, 'Mug')]

    source_df = spark.createDataFrame(test_data, schema=test_schema)
    target_df = spark.createDataFrame(test_data, schema=test_schema)

    validate_content(source_df, target_df, test_schema)

def test_validate_content_detects_mismatched_cell_value(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity', 'Description']
    test_data = [('001', 2, 'Mug'), ('002', 5, None), ('003', 1, 'Plate'), ('001', 2, 'Mug')]

    source_df = spark.createDataFrame(test_data, schema=test_schema)
    target_df = source_df.replace(5, 999, 'Quantity')

    with pytest.raises(ValueError, match="Found 1 missing records and 1 unexpected records in the target DataFrame."):
        validate_content(source_df, target_df, test_schema)

def test_validate_content_detect_missing_records(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity', 'Description']
    test_data = [('001', 2, 'Mug'), ('002', 5, None), ('003', 1, 'Plate'), ('001', 2, 'Mug')]

    source_df = spark.createDataFrame(test_data, schema=test_schema)
    target_df = source_df.filter(source_df.InvoiceNo != '003')

    with pytest.raises(ValueError, match="Found 1 missing records and 0 unexpected records in the target DataFrame."):
        validate_content(source_df, target_df, test_schema)

def test_validate_content_detect_unexpected_records(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity', 'Description']
    test_data = [('001', 2, 'Mug'), ('002', 5, None), ('003', 1, 'Plate'), ('001', 2, 'Mug')]

    source_df = spark.createDataFrame(test_data, schema=test_schema)
    df = spark.createDataFrame([('004', 8, 'Bowl')], schema=test_schema)
    target_df = source_df.unionByName(df)

    with pytest.raises(ValueError, match="Found 0 missing records and 1 unexpected records in the target DataFrame."):
        validate_content(source_df, target_df, test_schema)

def test_validate_content_detects_different_duplicate_frequencies(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity', 'Description']
    test_data = [('001', 2, 'Mug'), ('002', 5, None), ('003', 1, 'Plate'), ('001', 2, 'Mug')]

    target_data = [('001', 2, 'Mug'), ('002', 5, None), ('003', 1, 'Plate'), ('002', 5, None)]

    source_df = spark.createDataFrame(test_data, schema=test_schema)
    target_df = spark.createDataFrame(target_data, schema=test_schema)

    with pytest.raises(ValueError, match="Found 1 missing records and 1 unexpected records in the target DataFrame."):
        validate_content(source_df, target_df, test_schema)

def test_validate_content_accepts_records_in_different_order(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity', 'Description']
    test_data = [('001', 2, 'Mug'), ('002', 5, None), ('003', 1, 'Plate'), ('001', 2, 'Mug')]

    source_df = spark.createDataFrame(test_data, schema=test_schema)
    target_df = source_df.orderBy(source_df.InvoiceNo, ascending=False)

    validate_content(source_df, target_df, test_schema)

def test_validate_content_ignore_excluded_metadata_columns(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity', 'Description']
    test_data = [('001', 2, 'Mug'), ('002', 5, None), ('003', 1, 'Plate'), ('001', 2, 'Mug')]

    source_df = spark.createDataFrame(test_data, schema=test_schema)
    source_df = source_df.withColumn("ingestion_batch_id", sf.lit("batch_001"))
    target_df = source_df.replace("batch_001", "batch_002", 'ingestion_batch_id')

    validate_content(source_df, target_df, test_schema)

def test_validate_metadata_accepts_valid_metadata(sample_metadata_dataset):

    (target_df, metadata_dictionary) = sample_metadata_dataset

    validate_metadata(target_df, metadata_dictionary['expected_row_count'], metadata_dictionary['expected_source_path'], metadata_dictionary['expected_batch_id'])

def test_validate_metadata_detects_incorrect_row_count(sample_metadata_dataset):

    (target_df, metadata_dictionary) = sample_metadata_dataset

    incorrect_row_count = metadata_dictionary['expected_row_count'] + 1

    with pytest.raises(ValueError, match="Expected 5 for total_records, but found 4."):
        validate_metadata(target_df, incorrect_row_count, metadata_dictionary['expected_source_path'], metadata_dictionary['expected_batch_id'])

@pytest.mark.parametrize('column_name, replacement_value, replace_all, expected_metric, actual_count', [
    ('ingestion_batch_id', 'batch_002', False, 'distinct_ingestion_batches', 2),
    ('source_file', 'other.csv', False, 'distinct_source_files', 2),
    ('ingestion_timestamp', '2011-12-11 12:00:00', False, 'distinct_ingestion_timestamps', 2),
    ('ingestion_batch_id', None, False, 'missing_ingestion_batch_id', 1),
    ('ingestion_batch_id', 'batch_002', True, 'incorrect_ingestion_batch_id', 4),
    ('source_file', None, False, 'missing_source_file', 1),
    ('source_file', 'other.csv', True, 'incorrect_source_file', 4),
    ('ingestion_timestamp', None, False, 'missing_ingestion_timestamp', 1)
])

def test_validate_metadata_detects_invalid_metadata(sample_metadata_dataset, column_name, replacement_value, replace_all, expected_metric, actual_count):

    (target_df, metadata_dictionary) = sample_metadata_dataset

    original_dtype = target_df.schema[column_name].dataType
    
    replacement_column = sf.lit(replacement_value).cast(original_dtype)

    if replace_all:
        target_df = target_df.withColumn(column_name, replacement_column)
    else:
        result = sf.when(target_df.InvoiceNo == '003', replacement_column).otherwise(sf.col(column_name))
        target_df = target_df.withColumn(column_name, result)

    if expected_metric.startswith('distinct_'):
        expected_count = 1
    else:
        expected_count = 0

    with pytest.raises(ValueError, match=f"Expected {expected_count} for {expected_metric}, but found {actual_count}."):
        validate_metadata(target_df, metadata_dictionary['expected_row_count'], metadata_dictionary['expected_source_path'], metadata_dictionary['expected_batch_id'])

def test_validate_bronze_accepts_valid_dataframes(sample_metadata_dataset):

    (source_df, metadata_dictionary) = sample_metadata_dataset

    target_df = source_df.select('*')

    business_columns = ['InvoiceNo', 'Quantity', 'Description']

    validate_bronze(source_df, target_df, business_columns, metadata_dictionary['expected_source_path'], metadata_dictionary['expected_batch_id'])

def test_validate_bronze_rejects_invalid_dataframe(sample_metadata_dataset):

    (source_df, metadata_dictionary) = sample_metadata_dataset

    target_df = source_df.replace(5, 999, 'Quantity')

    business_columns = ['InvoiceNo', 'Quantity', 'Description']

    with pytest.raises(ValueError, match="Found 1 missing records and 1 unexpected records in the target DataFrame."):
        validate_bronze(source_df, target_df, business_columns, metadata_dictionary['expected_source_path'], metadata_dictionary['expected_batch_id'])