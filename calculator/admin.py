from django.contrib import admin
from .models import Formula, Execution, InputFile, OutputFile


@admin.register(Formula)
class FormulaAdmin(admin.ModelAdmin):
    list_display = ['name', 'display_name', 'column_reference', 'order', 'is_active']
    list_filter = ['is_active', 'column_reference']
    search_fields = ['name', 'display_name', 'description']
    ordering = ['order']


class InputFileInline(admin.TabularInline):
    model = InputFile
    extra = 0
    readonly_fields = ['file', 'original_filename', 'uploaded_at']


class OutputFileInline(admin.TabularInline):
    model = OutputFile
    extra = 0
    readonly_fields = ['file', 'generated_at']


@admin.register(Execution)
class ExecutionAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'status', 'input_rows', 'output_rows',
        'valuation_date', 'created_at'
    ]
    list_filter = ['status', 'created_at']
    readonly_fields = ['created_at', 'execution_time']
    inlines = [InputFileInline, OutputFileInline]
    ordering = ['-created_at']


@admin.register(InputFile)
class InputFileAdmin(admin.ModelAdmin):
    list_display = ['id', 'execution', 'original_filename', 'uploaded_at']
    list_filter = ['uploaded_at']


@admin.register(OutputFile)
class OutputFileAdmin(admin.ModelAdmin):
    list_display = ['id', 'execution', 'generated_at']
    list_filter = ['generated_at']
