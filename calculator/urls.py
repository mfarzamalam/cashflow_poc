from django.urls import path
from . import views

urlpatterns = [
    path('', views.upload_view, name='upload'),
    path('execution/<int:execution_id>/', views.result_view, name='result'),
    path('history/', views.history_view, name='history'),
    path('formulas/', views.formulas_view, name='formulas'),
    path('download/input/<int:execution_id>/', views.download_input, name='download_input'),
    path('download/output/<int:execution_id>/', views.download_output, name='download_output'),
]
