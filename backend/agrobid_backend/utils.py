"""
Custom exception handler for DRF to return consistent error responses
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from django.utils import timezone


def custom_exception_handler(exc, context):
    """
    Custom exception handler that adds request_id and timestamp to error responses
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)
    
    if response is not None:
        # Add custom error structure
        custom_response = {
            'success': False,
            'error': {
                'code': exc.__class__.__name__,
                'message': str(exc),
                'details': response.data if isinstance(response.data, list) else [response.data]
            },
            'timestamp': timezone.now().isoformat(),
        }
        
        response.data = custom_response
    
    return response
