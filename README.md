# DataBricks-Retail-LakeHouse

[![Tests](https://img.shields.io/badge/tests-42%20passed-brightgreen)](#automated-testing)
[![Coverage](https://img.shields.io/badge/coverage-92%25-brightgreen)](#test-coverage)
[![Python](https://img.shields.io/badge/Python-3.12-blue)](https://www.python.org/)
[![Databricks](https://img.shields.io/badge/Databricks-Lakehouse-FF3621)](https://www.databricks.com/)

An end-to-end retail data engineering project that demonstrates data ingestion, transformation, and analytics using Databricks, Apache Spark, PySpark, Delta Lake, and Medallion Architecture.

## Project Overview

The objective of this project is to develop a reliable and scalable data pipeline that transforms raw retail transaction data into structured datasets for analytical purposes.

The pipeline follows the Medallion Architecture, organizing data into Bronze, Silver, and Gold layers.

This project emphasizes data quality, schema management, automated testing, modular software design, reproducibility, and pipeline automation.

**Project Status: IN DEVELOPMENT**

Local dataset preparation, Bronze layer ingestion, and automated validation testing have been completed. Silver layer transformation is the next stage of development.

## Technologies

### Currently Implemented

- Python
- Pandas
- OpenPyXL
- Apache Spark and PySpark
- Databricks
- Delta Lake
- Unity Catalog
- Pytest
- Pytest-cov
- Git and GitHub

### Planned

- SQL
- Databricks Jobs
- GitHub Actions
- Databricks Dashboards

## Pipeline Architecture

```mermaid
flowchart TD
    A[Original Excel Dataset] --> B[Python Dataset Preparation]
    B --> C[Schema and Data Integrity Validation]
    C --> D[Validated CSV Dataset]
    D --> E[Unity Catalog Volume]
    E --> F[Bronze Layer: Raw Delta Tables]
    F --> G[Silver Layer: Cleaned and Validated Data]
    G --> H[Gold Layer: Business Aggregations]
    H --> I[Analytics Dashboard]

    classDef complete fill:#166534,color:#fff,stroke:#14532d
    classDef planned fill:#475569,color:#fff,stroke:#334155

    class A,B,C,D,E,F complete
    class G,H,I planned
```

Green represents completed stages, while gray represents planned pipeline stages.

### Bronze Layer — Completed

Ingest raw transaction records into Delta tables within Databricks while preserving the original business data, enforcing an explicit schema, and recording ingestion metadata.

### Silver Layer — Planned

Clean, standardize, and validate transaction records to improve data quality and prepare the dataset for downstream analytics.

### Gold Layer — Planned

Aggregate processed retail data into business-ready tables that support reporting, dashboards, and analytical queries.

## Dataset

This project uses the Online Retail dataset provided by the UCI Machine Learning Repository.

[UCI Online Retail Dataset](https://archive.ics.uci.edu/dataset/352/online+retail)

### Dataset Characteristics

| Metric | Result |
|---|---:|
| Total transaction records | 541,909 |
| Original dataset columns | 8 |
| Missing customer IDs | 135,080 |
| Missing product descriptions | 1,454 |
| Duplicate row occurrences beyond the first | 5,268 |
| Missing customer ID percentage | 24.93% |
| Missing description percentage | 0.27% |
| Initial exported CSV size | 45.04 MiB |

### Data Dictionary

| Column | Bronze Data Type | Description |
|---|---|---|
| InvoiceNo | String | Transaction identifier |
| StockCode | String | Product identifier |
| Description | String | Product description |
| Quantity | Integer | Number of units associated with a transaction |
| InvoiceDate | Timestamp | Transaction date and time |
| UnitPrice | Decimal(18,4) | Price per unit in British pounds |
| CustomerID | String | Customer identifier |
| Country | String | Customer country |

Identifiers are explicitly represented as strings to preserve alphanumeric values and prevent unintended numerical conversions.

UnitPrice is represented as a floating-point value during local dataset preparation and as a fixed-precision decimal in the Bronze layer to support accurate downstream monetary calculations.

## Dataset Preparation

The dataset preparation script converts the original Excel workbook into a CSV file suitable for ingestion into Databricks.

The preparation process includes:

1. Resolving portable input and output file paths.
2. Validating the existence of the source dataset.
3. Loading the Excel workbook using explicitly defined data types.
4. Profiling the dataset to identify missing values, duplicate records, and statistical characteristics.
5. Exporting the dataset to CSV without introducing an additional index column.
6. Retrieving and reporting output file metadata.
7. Performing round-trip data integrity validation.

No intentional data cleaning or record removal occurs during this stage. Potential data quality issues are preserved for investigation and transformation within the downstream pipeline.

### Data Integrity Validation

The exported CSV is read back into a separate Pandas DataFrame and compared against the original DataFrame.

The validation process verifies:

- Dataset dimensions
- Column names and ordering
- Missing-value counts
- Column data types
- Complete DataFrame equality

Any detected discrepancy causes the preparation script to raise an exception, preventing unsuccessful data preparation from being reported as successful.

## Bronze Layer Ingestion

The Bronze ingestion notebook loads the validated CSV from a Unity Catalog Volume into a Spark DataFrame using an explicitly defined schema.

The ingestion process includes:

1. Reading the validated source dataset from Unity Catalog.
2. Applying explicit PySpark data types.
3. Validating source record counts, column counts, and missing-value counts.
4. Checking decimal scale to prevent loss of fractional price precision.
5. Adding ingestion metadata.
6. Persisting the DataFrame as a Delta table.
7. Reading the persisted table back into a separate DataFrame.
8. Performing structural, null count, content, and metadata validation.

### Unity Catalog Structure

| Component | Name |
|---|---|
| Catalog | retail-lakehouse |
| Bronze schema | bronze |
| Silver schema | silver |
| Gold schema | gold |
| Source volume | bronze.raw_data |
| Bronze table | bronze.retail_transactions |

The original validated CSV is stored separately from the Bronze Delta table, allowing the ingestion process to be repeated without depending on downstream transformations.

### Ingestion Metadata

Three additional metadata columns are included in the Bronze table to support traceability and data lineage.

| Column | Data Type | Purpose |
|---|---|---|
| ingestion_timestamp | Timestamp | Records when ingestion occurs |
| source_file | String | Identifies the source dataset |
| ingestion_batch_id | String | Identifies the ingestion execution |

Each ingestion execution generates a unique batch identifier using a UUID.

The current implementation uses a full-refresh ingestion strategy with Delta overwrite mode. Repeated executions replace the existing table contents rather than appending duplicate batches. Ingestion metadata is regenerated during each execution.

### Bronze Validation

Bronze validation logic is implemented in the reusable `scripts/bronze_validation.py` module, separating validation responsibilities from notebook orchestration.

| Function | Responsibility |
|---|---|
| `validate_structure()` | Verifies row counts, column names, column order, and data types |
| `get_null_counts()` | Calculates missing-value counts for each column |
| `validate_null_counts()` | Detects discrepancies in missing-value counts |
| `validate_content()` | Detects missing, unexpected, or modified business records |
| `validate_metadata()` | Verifies ingestion metadata consistency and expected values |
| `validate_bronze()` | Coordinates the individual validation functions |

Content validation uses bidirectional `exceptAll()` comparisons to detect record discrepancies while preserving duplicate frequencies and remaining independent of row ordering.

Ingestion metadata is excluded from business content comparisons and validated separately.

### Verified Bronze Ingestion Results

| Metric | Result |
|---|---:|
| Source records | 541,909 |
| Bronze records | 541,909 |
| Original business columns | 8 |
| Metadata columns | 3 |
| Total Bronze columns | 11 |
| Business records removed | 0 |

Missing values, duplicate records, and anomalous transactions are intentionally preserved for Silver layer processing.

## Data Quality Findings

Initial profiling identified several characteristics that will be investigated during Silver layer development:

- Missing customer identifiers
- Missing product descriptions
- Exact duplicate transaction records
- Negative transaction quantities
- Negative unit prices
- Extremely large transaction quantities and prices

These records are preserved because business context is required before determining whether they represent legitimate transactions, cancellations, adjustments, or data quality issues.

## Automated Testing

The project includes 42 automated test cases developed using pytest.

Tests cover both successful functionality and expected failure scenarios throughout dataset preparation and Bronze validation.

### Test Coverage

| Component | Test Cases |
|---|---:|
| File path resolution | 2 |
| Excel dataset loading | 3 |
| Data profiling | 1 |
| CSV export | 2 |
| CSV data integrity validation | 6 |
| Spark environment smoke test | 1 |
| Bronze structural validation | 5 |
| Null count calculation | 1 |
| Null count validation | 2 |
| Bronze content validation | 7 |
| Ingestion metadata validation | 10 |
| Combined Bronze validation | 2 |
| **Total** | **42** |

### Statement Coverage

| Module | Coverage |
|---|---:|
| `scripts/prepare_dataset.py` | 87% |
| `scripts/bronze_validation.py` | 100% |
| **Overall** | **92%** |

### Verified Test Results

| Metric | Result |
|---|---:|
| Tests passed | 42/42 |
| Test success rate | 100% |
| Failed tests | 0 |
| Warnings | 0 |
| Overall statement coverage | 92% |
| Recorded test execution time | 12.25 seconds |

The test suite uses small, controlled datasets, temporary directories, reusable pytest fixtures, parameterized testing, and targeted exception validation.

A session-scoped Spark fixture initializes a local Spark session that can be shared across multiple tests.

Automated tests execute locally without requiring a Databricks connection or access to the complete retail dataset. Databricks ingestion and Delta table persistence are verified separately within the cloud environment.

## Software Engineering Practices

This project incorporates the following software engineering principles and practices:

- Functional decomposition
- Separation of concerns
- Single Responsibility Principle
- DRY principle
- Fail-fast validation
- Explicit schema definitions
- Type annotations and docstrings
- Exception-based error handling
- Portable file paths
- Dependency management
- Automated unit and combined-function testing
- Parameterized regression testing
- Reusable test fixtures
- Version control

## Project Structure

```text
DataBricks-Retail-LakeHouse/
├── data/
│   └── README.md
├── scripts/
│   ├── prepare_dataset.py
│   └── bronze_validation.py
├── tests/
│   ├── conftest.py
│   ├── test_prepare_dataset.py
│   └── test_bronze_validation.py
├── notebooks/
│   └── 01_bronze_ingestion
├── sql/
├── workflows/
├── docs/
├── requirements.txt
├── .gitignore
└── README.md
```

The SQL, workflow, and documentation directories are intended to support later stages of pipeline development.

Raw datasets, generated datasets, local environments, credentials, and generated testing reports are excluded from version control.

## Getting Started

### Prerequisites

The local development and testing environment has been verified using:

- Python 3.12.3
- OpenJDK 21
- Git
- pip
- Databricks account for cloud pipeline execution

Java is required for running the local PySpark testing environment.

### 1. Clone the Repository

Clone this repository and navigate to its root directory.

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Download the Dataset

Download the Online Retail dataset from the UCI Machine Learning Repository.

Place the Excel workbook inside the project's `data` directory and name it `Online_Retail.xlsx`.

### 5. Run Dataset Preparation

From the project root, execute:

```bash
python scripts/prepare_dataset.py
```

The script generates the following validated CSV file:

```text
data/online_retail_output.csv
```

### 6. Configure Databricks

- Connect the GitHub repository to a Databricks Git folder.
- Create or select a Unity Catalog catalog.
- Create the Bronze, Silver, and Gold schemas.
- Create a managed volume for source datasets.
- Upload the validated CSV into the source volume.
- Update notebook configuration values if using different catalog or volume names.

The current source dataset location is:

```text
/Volumes/retail-lakehouse/bronze/raw_data/online_retail_output.csv
```

### 7. Execute Bronze Ingestion

Open and execute the `01_bronze_ingestion` notebook in Databricks.

The notebook ingests the source dataset, adds ingestion metadata, persists the Bronze Delta table, and verifies data integrity.

The resulting Delta table is stored at:

```text
retail-lakehouse.bronze.retail_transactions
```

### 8. Run Automated Tests

Execute the following command locally from the project root:

```bash
python -m pytest -v
```

The Spark testing fixture uses a local Spark session. The automated test suite is therefore intended to execute outside the Databricks notebook environment.

### 9. Generate a Coverage Report

```bash
python -m pytest --cov=scripts --cov-report=term-missing
```

To generate an HTML coverage report:

```bash
python -m pytest --cov=scripts --cov-report=html
```

## Project Roadmap

- [x] Project and environment setup
- [x] Dataset acquisition
- [x] Data exploration and profiling
- [x] Explicit schema definition
- [x] Excel-to-CSV conversion
- [x] Round-trip data integrity validation
- [x] Functional refactoring
- [x] Dataset preparation automated testing
- [x] Unity Catalog configuration
- [x] Bronze layer ingestion
- [x] Bronze schema enforcement
- [x] Ingestion metadata and lineage
- [x] Delta table persistence
- [x] Bronze data integrity validation
- [x] Bronze automated testing
- [x] Test coverage analysis
- [ ] Silver layer transformation
- [ ] Silver data quality validation
- [ ] Gold layer aggregation
- [ ] Databricks workflow automation
- [ ] Continuous integration
- [ ] Business intelligence dashboard
- [ ] Final pipeline documentation

## Planned Business Analytics

The completed pipeline is intended to support analysis of:

- Monthly revenue trends
- Product sales and performance
- Revenue by country
- Customer purchasing behavior
- High-value customers
- Transaction cancellations and returns
- Key retail performance indicators

## Author

**Kevin Martinez**

Computer Science | Software Engineering | Data Engineering

This project was developed as a hands-on portfolio project to demonstrate practical software engineering and modern data engineering concepts.</