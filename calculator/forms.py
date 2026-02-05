from django import forms
from datetime import date
from decimal import Decimal


class UploadForm(forms.Form):
    """Form for uploading CSV and configuring assumptions."""

    # Assumptions
    valuation_date = forms.DateField(
        initial=date.today,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        }),
        help_text='Date for calculating employee ages'
    )

    discount_rate = forms.DecimalField(
        initial=Decimal('5.45'),
        min_value=Decimal('0'),
        max_value=Decimal('100'),
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01'
        }),
        help_text='Discount rate in percentage (e.g., 5.45 for 5.45%)'
    )

    salary_increase_rate = forms.DecimalField(
        initial=Decimal('5.00'),
        min_value=Decimal('0'),
        max_value=Decimal('100'),
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01'
        }),
        help_text='Annual salary increase rate in percentage (e.g., 5.00 for 5%)'
    )

    retirement_age = forms.IntegerField(
        initial=60,
        min_value=50,
        max_value=75,
        widget=forms.NumberInput(attrs={
            'class': 'form-control'
        }),
        help_text='Age at which employees retire (calculations stop here)'
    )

    # File upload
    csv_file = forms.FileField(
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.csv'
        }),
        help_text='CSV file with employee data (emp_id, emp_name, date_birth, date_joining, salary)'
    )

    def clean_csv_file(self):
        """Validate the uploaded CSV file."""
        csv_file = self.cleaned_data.get('csv_file')

        if csv_file:
            # Check file extension
            if not csv_file.name.endswith('.csv'):
                raise forms.ValidationError('Only CSV files are allowed')

            # Check file size (max 10MB)
            if csv_file.size > 10 * 1024 * 1024:
                raise forms.ValidationError('File size must be less than 10MB')

        return csv_file

    def clean_discount_rate(self):
        """Convert percentage to decimal."""
        rate = self.cleaned_data.get('discount_rate')
        if rate is not None:
            return rate / 100
        return rate

    def clean_salary_increase_rate(self):
        """Convert percentage to decimal."""
        rate = self.cleaned_data.get('salary_increase_rate')
        if rate is not None:
            return rate / 100
        return rate
