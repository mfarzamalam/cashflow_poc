import time
from pathlib import Path

from django.shortcuts import render, redirect, get_object_or_404
from django.http import FileResponse, Http404
from django.contrib import messages
from django.conf import settings
from django.core.files.base import ContentFile

from .models import Formula, Execution, InputFile, OutputFile
from .forms import UploadForm
from .services import (
    parse_input_csv,
    CSVValidationError,
    CashflowCalculator,
    generate_output_csv
)


def upload_view(request):
    """
    Main upload page with assumptions form and file upload.
    Also shows recent executions.
    """
    if request.method == 'POST':
        form = UploadForm(request.POST, request.FILES)

        if form.is_valid():
            try:
                # Create execution record
                execution = Execution.objects.create(
                    status='processing',
                    valuation_date=form.cleaned_data['valuation_date'],
                    discount_rate=form.cleaned_data['discount_rate'],
                    salary_increase_rate=form.cleaned_data['salary_increase_rate'],
                    retirement_age=form.cleaned_data['retirement_age']
                )

                # Save uploaded file
                csv_file = form.cleaned_data['csv_file']
                input_file = InputFile.objects.create(
                    execution=execution,
                    file=csv_file,
                    original_filename=csv_file.name
                )

                # Process the file
                result = process_execution(execution, input_file)

                if result['success']:
                    messages.success(request, 'File processed successfully!')
                    return redirect('result', execution_id=execution.id)
                else:
                    messages.error(request, f'Processing failed: {result["error"]}')
                    return redirect('result', execution_id=execution.id)

            except Exception as e:
                messages.error(request, f'An error occurred: {str(e)}')
                return redirect('upload')
    else:
        form = UploadForm()

    # Get recent executions
    recent_executions = Execution.objects.all()[:5]

    return render(request, 'calculator/upload.html', {
        'form': form,
        'recent_executions': recent_executions
    })


def process_execution(execution: Execution, input_file: InputFile) -> dict:
    """
    Process an execution: parse CSV, run calculations, generate output.

    Args:
        execution: Execution model instance
        input_file: InputFile model instance

    Returns:
        Dict with 'success' boolean and 'error' message if failed
    """
    start_time = time.time()

    try:
        # Parse CSV
        df, warnings = parse_input_csv(input_file.file.path)
        execution.input_rows = len(df)

        # Log warnings
        for warning in warnings:
            pass  # Could store warnings in execution if needed

        # Run calculations
        assumptions = {
            'valuation_date': execution.valuation_date,
            'discount_rate': float(execution.discount_rate),
            'salary_increase_rate': float(execution.salary_increase_rate),
            'retirement_age': execution.retirement_age
        }

        calculator = CashflowCalculator(assumptions)
        results_df = calculator.process_all(df)

        execution.output_rows = len(results_df)

        # Generate output CSV
        output_dir = Path(settings.MEDIA_ROOT) / 'outputs'
        filename, output_path = generate_output_csv(results_df, output_dir)

        # Create output file record
        # We need to save the file path relative to MEDIA_ROOT
        relative_path = f'outputs/{filename}'
        OutputFile.objects.create(
            execution=execution,
            file=relative_path
        )

        # Update execution status
        execution.status = 'completed'
        execution.execution_time = time.time() - start_time
        execution.save()

        return {'success': True}

    except CSVValidationError as e:
        execution.status = 'failed'
        execution.error_message = str(e)
        execution.execution_time = time.time() - start_time
        execution.save()
        return {'success': False, 'error': str(e)}

    except Exception as e:
        execution.status = 'failed'
        execution.error_message = str(e)
        execution.execution_time = time.time() - start_time
        execution.save()
        return {'success': False, 'error': str(e)}


def result_view(request, execution_id):
    """
    Display execution result with download links.
    """
    execution = get_object_or_404(Execution, id=execution_id)

    return render(request, 'calculator/result.html', {
        'execution': execution
    })


def history_view(request):
    """
    Display list of all past executions.
    """
    executions = Execution.objects.all()

    return render(request, 'calculator/history.html', {
        'executions': executions
    })


def formulas_view(request):
    """
    Display all calculation formulas.
    """
    formulas = Formula.objects.filter(is_active=True)

    return render(request, 'calculator/formulas.html', {
        'formulas': formulas
    })


def download_input(request, execution_id):
    """
    Download input file for an execution.
    """
    execution = get_object_or_404(Execution, id=execution_id)

    try:
        input_file = execution.input_file
        file_path = Path(input_file.file.path)

        if not file_path.exists():
            raise Http404("File not found")

        response = FileResponse(
            open(file_path, 'rb'),
            as_attachment=True,
            filename=input_file.original_filename
        )
        return response

    except InputFile.DoesNotExist:
        raise Http404("Input file not found")


def download_output(request, execution_id):
    """
    Download output file for an execution.
    """
    execution = get_object_or_404(Execution, id=execution_id)

    try:
        output_file = execution.output_file
        file_path = Path(settings.MEDIA_ROOT) / output_file.file.name

        if not file_path.exists():
            raise Http404("File not found")

        response = FileResponse(
            open(file_path, 'rb'),
            as_attachment=True,
            filename=file_path.name
        )
        return response

    except OutputFile.DoesNotExist:
        raise Http404("Output file not found")
