from pyspark.sql import SparkSession
import pytest

def test_spark_session_creates_dataframe(spark: SparkSession):

    test_schema = ['InvoiceNo', 'Quantity']
    test_data = [('001', 2), ('002', 5), ('003', 1)]

    df = spark.createDataFrame(test_data, schema=test_schema)

    assert df.count() == 3
    assert len(df.columns) == 2
    assert df.columns == ['InvoiceNo', 'Quantity']