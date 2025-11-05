"""
URL routing for converter app.
"""
from django.urls import path
from .views import create_quote, execute_conversion

urlpatterns = [
    path('quote/', create_quote, name='create_quote'),
    path('execute/', execute_conversion, name='execute_conversion'),
]

