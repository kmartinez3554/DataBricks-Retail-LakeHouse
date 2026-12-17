from pyspark.sql import SparkSession
import pytest
from typing import Generator

@pytest.fixture(scope="session")
def spark() -> Generator[SparkSession, None, None]:
    spark_session = SparkSession.builder.master('local[2]').config('spark.sql.shuffle.partitions', 2).appName('RetailLakehouseTests').getOrCreate()

    yield spark_session

    spark_session.stop()