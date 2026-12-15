# DataBricks-Retail-LakeHouse

An end to end retail data engineering project that demonstrates data ingestion, transformation, and analytics utilizing Databricks, Apache Pyspark, Delta Lake, and Medallion Architecture.

## Project Overview

The objective with this project is to be able to develop a reliable and scalable data pipleine that transforms raw retail transaction data into structured datasets for analytical purposes.

The pipleine is designed to follow the Medallion Architecture and to organize data into Bronze, Silver, and Gold Layers.

This project emphasizes data quality, schema management, automated testing, modular software design, reproducibility, and pipleine automation.

**Project Status: IN DEVELOPMENT**

Local data preparation and automated testing phases have been completed. Databricks ingestion and transformation are the next stages of development.

## Technologies

### Currently Implemented
 
- Python
- Pandas
- OpenPyXL
- Pytest
- Pytest Cov
- Git and Github

### Planned

- Databricks
- Apache Spark and Pyspark
- Delta Lake
- Unity Catalog
- SQL
- Databricks Jobs
- Databricks Dashboard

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

    class A,B,C,D complete
    class E,F,G,H,I planned
```

Green represents completed stages, while gray represents planned
pipeline stages.

### Bronze Layer -- Planned

Ingest raw transaction records into Delta tables within Databricks while preserving the original source data and recording ingestion metadata.

### Silver Layer -- Planned

Clean, standardize, and validate transaction records to imporve data quality and prepare the dataset for downstream analytics.

### Gold Layer -- Planned

Aggregate processed retail data into business ready tables that support reporting, dashboards, and analytical queries.

## Dataset

This project utilizes the Online Retail dataset provided by the UCI Machine Learning Repository.

[UCI Online Retail Dataset](https://archive.ics.uci.edu/dataset/352/online+retail)

### Dataset Charactersitics

| Metric | Result |
|---|---:|
| Total transaction records | 541,909 |
| Total columns | 8 |
| Missing customer IDs | 135,080 |
| Missing product descriptions | 1,454 |
| Duplicate row occurrences beyond the first | 5,268 |
| Missing customer ID percentage | 24.93% |
| Missing description percentage | 0.27% |
| Exported CSV size | 45.04 MiB |

### Data Dictionary

| Column | Data Type | Description |
|---|---|---|
| InvoiceNo | String | Transaction identifier |
| StockCode | String | Product identifier |
| Description | String | Product description |
| Quantity | Integer | Number of units associated with a transaction |
| InvoiceDate | Datetime | Transaction date and time |
| UnitPrice | Float | Price per unit in British pounds |
| CustomerID | String | Customer identifier |
| Country | String | Customer country |

Identifiers are explicitly represented as strings to preserve
alphanumeric values and prevent unintended numerical conversions.

## Dataset Preparation

The dataset preparation script converts the original Excel workbook
into a CSV file suitable for ingestion into Databricks.

The preparation process includes:

1. Resolving portable input and output file paths.
2. Validating the existence of the source dataset.
3. Loading the Excel workbook using an explicitly defined schema.
4. Profiling the dataset to identify missing values, duplicate
   records, and statistical characteristics.
5. Exporting the dataset to CSV without introducing an additional
   index column.
6. Retrieving and reporting output file metadata.
7. Performing round-trip data integrity validation.

No intentional data cleaning or record removal occurs during this
stage. Potential data quality issues are preserved for investigation
and transformation within the downstream pipeline.

### Data Integrity Validation

The exported CSV is read back into a separate Pandas DataFrame and
compared against the original DataFrame.

The validation process verifies:

- Dataset dimensions
- Column names and ordering
- Missing-value counts
- Column data types
- Complete DataFrame equality

Any detected discrepancy causes the preparation script to raise
an exception, preventing unsuccessful data preparation from being
reported as successful.

## Data Quality Findings

Initial profiling identified several characteristics that will be
investigated during Silver layer development:

- Missing customer identifiers
- Missing product descriptions
- Exact duplicate transaction records
- Negative transaction quantities
- Negative unit prices
- Extremely large transaction quantities and prices

These records are preserved during the preparation stage because
business context is required before determining whether they
represent legitimate transactions, cancellations, adjustments,
or data quality issues.

## Automated Testing

The dataset preparation module includes 14 automated tests
developed using pytest.

The test suite verifies successful functionality and expected
failure scenarios throughout the preparation process.

### Test Coverage

| Component | Tests |
|---|---:|
| File path resolution | 2 |
| Excel dataset loading | 3 |
| Data profiling | 1 |
| CSV export | 2 |
| Data integrity validation | 6 |
| **Total** | **14** |

### Verified Test Results

| Metric | Result |
|---|---:|
| Tests passed | 14/14 |
| Test success rate | 100% |
| Statement coverage | 87% |
| Test execution time | 0.30 seconds |

The test suite uses small, controlled sample datasets, temporary
directories, reusable pytest fixtures, and targeted exception
testing to verify individual behaviors without requiring the
complete retail dataset.

## Software Engineering Practices

This project incorporates the following software engineering
principles and practices:

- Functional decomposition
- Separation of concerns
- Single Responsibility Principle
- DRY principle
- Fail-fast validation
- Explicit schema definitions
- Type annotations and docstrings
- Exception-based error handling
- Portable file paths
- Automated unit and integration testing
- Version control

## Project Structure

```text
DataBricks-Retail-LakeHouse/
├── data/
│   └── README.md
├── scripts/
│   └── prepare_dataset.py
├── tests/
│   └── test_prepare_dataset.py
├── notebooks/
├── sql/
├── workflows/
├── docs/
├── requirements.txt
├── .gitignore
└── README.md
```

The notebooks, SQL, workflows, and documentation directories
are intended to support later stages of pipeline development.

Raw datasets, generated datasets, local environments, credentials,
and generated testing reports are excluded from version control.

## Getting Started

### Prerequisites

- Python 3
- Git
- pip
- Databricks account for upcoming pipeline stages

### 1. Clone the Repository

Clone this repository and navigate to its root directory.

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download the Dataset

Download the Online Retail dataset from the UCI Machine Learning
Repository.

Place the Excel workbook inside the project's `data` directory
and name it `Online_Retail.xlsx`.

### 5. Run Dataset Preparation

From the project root, execute:

```bash
python scripts/prepare_dataset.py
```

The script generates the following validated CSV file:

```text
data/online_retail_output.csv
```

### 6. Run Automated Tests

```bash
python -m pytest -v
```

### 7. Generate a Coverage Report

```bash
python -m pytest --cov=scripts.prepare_dataset --cov-report=term-missing
```

To generate an HTML coverage report:

```bash
python -m pytest --cov=scripts.prepare_dataset --cov-report=html
```

## Project Roadmap

- [x] Project and environment setup
- [x] Dataset acquisition
- [x] Data exploration and profiling
- [x] Explicit schema definition
- [x] Excel-to-CSV conversion
- [x] Round-trip data integrity validation
- [x] Functional refactoring
- [x] Automated testing
- [x] Test coverage analysis
- [ ] Bronze layer ingestion
- [ ] Silver layer transformation
- [ ] Gold layer aggregation
- [ ] Databricks workflow automation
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

Kevin Martinez

Computer Science | Software Engineering | Data Engineering

This project was developed as a hands-on portfolio project to
demonstrate practical software engineering and modern data
engineering concepts.