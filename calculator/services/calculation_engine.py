"""
Calculation Engine

Core calculation logic replicating Excel formulas for cashflow projections.
"""

from datetime import date
from typing import List, Dict, Any
from decimal import Decimal
import pandas as pd
from django.conf import settings


class CashflowCalculator:
    """
    Core calculation engine replicating Excel logic exactly.

    Formulas implemented:
    - Current Age: INT((valuation_date - date_birth + 1) / 365.25)
    - Age Sequence: SEQUENCE(retirement_age - current_age,, current_age, 1)
    - Future Salary: salary * (1 + salary_increase_rate) ^ year
    - Survival (px): XLOOKUP(age, probability_table, px_column)
    - Death (qx): XLOOKUP(age, probability_table, qx_column)
    - Expected Outflow: future_salary * px * qx
    """

    def __init__(self, assumptions: Dict[str, Any], probability_table: pd.DataFrame = None):
        """
        Initialize calculator with assumptions and probability table.

        Args:
            assumptions: Dict containing:
                - valuation_date: date
                - discount_rate: Decimal or float
                - salary_increase_rate: Decimal or float
                - retirement_age: int
            probability_table: DataFrame with columns [age, qx, px]
                              If None, loads from default location
        """
        self.valuation_date = assumptions['valuation_date']
        self.discount_rate = float(assumptions.get('discount_rate', 0.0545))
        self.salary_increase_rate = float(assumptions.get('salary_increase_rate', 0.05))
        self.retirement_age = int(assumptions.get('retirement_age', 60))

        if probability_table is not None:
            self.probability_table = probability_table
        else:
            self.probability_table = self._load_probability_table()

    def _load_probability_table(self) -> pd.DataFrame:
        """Load probability table from default CSV location."""
        prob_table_path = settings.DATA_DIR / 'probability_table.csv'
        return pd.read_csv(prob_table_path)

    def calculate_age(self, birth_date: date) -> int:
        """
        Calculate current age at valuation date.

        Excel formula: =INT((valuation_date - date_birth + 1) / 365.25)

        Args:
            birth_date: Employee's date of birth

        Returns:
            Age in years (integer)
        """
        delta = self.valuation_date - birth_date
        return int((delta.days + 1) / 365.25)

    def get_probability(self, age: int, prob_type: str) -> float:
        """
        Lookup probability from mortality table.

        Excel formula: =XLOOKUP(age, lookup_probability!A, lookup_probability!B or C, 0, 0)

        Args:
            age: Employee age
            prob_type: 'px' for survival, 'qx' for death

        Returns:
            Probability value, or 0 if not found
        """
        row = self.probability_table[self.probability_table['age'] == age]
        if row.empty:
            return 0.0
        return float(row[prob_type].values[0])

    def calculate_employee(self, employee: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Calculate cashflow projections for a single employee.

        Replicates Excel calculation sheet logic:
        1. Calculate current age
        2. Generate age sequence (current_age to retirement_age - 1)
        3. For each year: project salary, lookup probabilities, calculate outflow

        Args:
            employee: Dict containing:
                - emp_id: Employee identifier
                - emp_name: Employee name
                - date_birth: Date of birth
                - salary: Current salary

        Returns:
            List of projection rows for this employee
        """
        results = []

        # Step 1: Calculate current age
        current_age = self.calculate_age(employee['date_birth'])

        # Skip if already at or past retirement
        if current_age >= self.retirement_age:
            return results

        salary = float(employee['salary'])

        # Step 2 & 3: Generate projections for each year until retirement
        # Age sequence: [current_age, current_age+1, ..., retirement_age-1]
        # That's (retirement_age - current_age) values
        for year, age in enumerate(range(current_age, self.retirement_age), start=1):
            # Future Salary: salary × (1 + rate)^year
            future_salary = salary * ((1 + self.salary_increase_rate) ** year)

            # Lookup probabilities from mortality table
            px = self.get_probability(age, 'px')  # survival
            qx = self.get_probability(age, 'qx')  # death

            # Expected Death Outflow = Future Salary × px × qx
            expected_outflow = future_salary * px * qx

            results.append({
                'emp_id': employee['emp_id'],
                'emp_name': employee['emp_name'],
                'current_age': current_age,
                'year': year,
                'age': age,
                'future_salary': round(future_salary, 2),
                'px': px,
                'qx': qx,
                'expected_death_outflow': round(expected_outflow, 2)
            })

        return results

    def process_all(self, employees_df: pd.DataFrame) -> pd.DataFrame:
        """
        Process all employees and return combined results.

        Args:
            employees_df: DataFrame with employee data

        Returns:
            DataFrame with all projection rows
        """
        all_results = []

        for _, row in employees_df.iterrows():
            employee = {
                'emp_id': row['emp_id'],
                'emp_name': row['emp_name'],
                'date_birth': row['date_birth'],
                'salary': row['salary']
            }
            employee_results = self.calculate_employee(employee)
            all_results.extend(employee_results)

        if not all_results:
            # Return empty DataFrame with expected columns
            return pd.DataFrame(columns=[
                'emp_id', 'emp_name', 'current_age', 'year', 'age',
                'future_salary', 'px', 'qx', 'expected_death_outflow'
            ])

        return pd.DataFrame(all_results)

    def get_summary(self, results_df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate summary statistics per employee.

        Args:
            results_df: DataFrame with projection results

        Returns:
            DataFrame with one row per employee containing:
            - emp_id
            - emp_name
            - current_age
            - years_to_retirement
            - total_expected_outflow
        """
        if results_df.empty:
            return pd.DataFrame(columns=[
                'emp_id', 'emp_name', 'current_age',
                'years_to_retirement', 'total_expected_outflow'
            ])

        summary = results_df.groupby(['emp_id', 'emp_name', 'current_age']).agg({
            'year': 'max',
            'expected_death_outflow': 'sum'
        }).reset_index()

        summary.columns = [
            'emp_id', 'emp_name', 'current_age',
            'years_to_retirement', 'total_expected_outflow'
        ]

        summary['total_expected_outflow'] = summary['total_expected_outflow'].round(2)

        return summary
