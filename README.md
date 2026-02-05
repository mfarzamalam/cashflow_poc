# Cashflow Calculator POC

A Django-based Proof of Concept that replaces an Excel actuarial calculation model. The system accepts CSV inputs containing employee data, executes cashflow calculations (expected death benefit outflows), and generates downloadable outputs while maintaining execution history.

## Features

- Upload CSV files with employee data
- Configure calculation assumptions (valuation date, salary increase rate, retirement age)
- Calculate expected death outflows based on mortality tables
- Download output CSV with projections
- View execution history with access to past inputs/outputs
- View calculation formulas for transparency

## Requirements

- Python 3.10+
- Django 5.x
- pandas
- openpyxl

## Installation

1. **Navigate to project directory:**
   ```bash
   cd /cashflow_poc
   ```

2. **Create and activate virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run database migrations:**
   ```bash
   python manage.py migrate
   ```

5. **Load formula data:**
   ```bash
   python manage.py load_formulas
   ```

6. **Create admin user (optional):**
   ```bash
   python manage.py createsuperuser
   ```

## How to Run

1. **Start the development server:**
   ```bash
   source ../venv/bin/activate
   python manage.py runserver
   ```

2. **Open in browser:**
   ```
   http://127.0.0.1:8000
   ```

## Usage

### Input CSV Format

Upload a CSV file with the following columns:

| Column | Type | Description |
|--------|------|-------------|
| emp_id | Integer | Unique employee identifier |
| emp_name | String | Employee name |
| date_birth | Date | Date of birth (YYYY-MM-DD) |
| date_joining | Date | Employment start date |
| salary | Decimal | Current salary |

**Example:**
```csv
emp_id,emp_name,date_birth,date_joining,salary
1,John Smith,1989-02-15,2024-02-01,11280.25
2,Jane Doe,1980-09-08,2013-09-03,6698.85
```

### Configuration Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| Valuation Date | Today | Date for calculating employee ages |
| Discount Rate | 5.45% | Stored for reference |
| Salary Increase Rate | 5.00% | Annual salary growth rate |
| Retirement Age | 60 | Age when projections stop |

### Output CSV

The output contains one row per employee per projection year:

| Column | Description |
|--------|-------------|
| emp_id | Employee identifier |
| emp_name | Employee name |
| current_age | Age at valuation date |
| year | Projection year (1, 2, 3...) |
| age | Age in projection year |
| future_salary | Projected salary |
| px | Survival probability |
| qx | Death probability |
| expected_death_outflow | future_salary × px × qx |

## Sample Data

A sample input file is provided:
```
data/sample_input.csv
```

## URLs

| URL | Description |
|-----|-------------|
| `/` | Upload page |
| `/history/` | Execution history |
| `/formulas/` | View calculation formulas |
| `/execution/<id>/` | View specific result |
| `/admin/` | Admin interface |

## Calculation Formula

```
Expected Death Outflow = Future Salary × Survival Probability × Death Probability
                       = salary × (1 + rate)^year × px × qx
```

## Project Structure

```
cashflow_poc/
├── manage.py
├── requirements.txt
├── cashflow_poc/           # Django settings
├── calculator/             # Main application
│   ├── models.py           # Formula, Execution, InputFile, OutputFile
│   ├── views.py            # Views
│   ├── services/           # Business logic
│   │   ├── csv_parser.py
│   │   ├── calculation_engine.py
│   │   └── output_generator.py
│   └── templates/          # HTML templates
├── data/
│   ├── probability_table.csv   # Mortality table
│   └── sample_input.csv        # Test data
└── media/
    ├── inputs/             # Uploaded files
    └── outputs/            # Generated results
```
