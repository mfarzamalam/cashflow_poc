from django.db import models


class Formula(models.Model):
    """
    Stores calculation formulas for reference and documentation.
    These formulas define the calculation logic - Python code executes them.
    """
    name = models.CharField(max_length=100, unique=True)
    display_name = models.CharField(max_length=255)
    excel_formula = models.TextField()
    description = models.TextField()
    python_equivalent = models.TextField(null=True, blank=True)
    column_reference = models.CharField(max_length=10, null=True, blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.display_name} ({self.name})"


class Execution(models.Model):
    """Tracks each calculation execution."""

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    input_rows = models.IntegerField(null=True, blank=True)
    output_rows = models.IntegerField(null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)
    execution_time = models.FloatField(null=True, blank=True)  # in seconds

    # Assumptions used (stored for reproducibility)
    valuation_date = models.DateField()
    discount_rate = models.DecimalField(max_digits=10, decimal_places=6)
    salary_increase_rate = models.DecimalField(max_digits=10, decimal_places=6)
    retirement_age = models.IntegerField()

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Execution #{self.id} - {self.status} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"


class InputFile(models.Model):
    """Stores uploaded CSV files."""
    execution = models.OneToOneField(
        Execution,
        on_delete=models.CASCADE,
        related_name='input_file'
    )
    file = models.FileField(upload_to='inputs/')
    original_filename = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Input: {self.original_filename}"


class OutputFile(models.Model):
    """Stores generated output files."""
    execution = models.OneToOneField(
        Execution,
        on_delete=models.CASCADE,
        related_name='output_file'
    )
    file = models.FileField(upload_to='outputs/')
    generated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Output for Execution #{self.execution_id}"
