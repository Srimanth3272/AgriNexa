"""
URL routing for listings app
"""
from django.urls import path
from .views import (
    ListingCreateListView,
    ListingDetailView,
    MyListingsView,
    UpdateListingView,
    CancelListingView,
    AddQualityReportView,
    PriceSuggestionView
)

app_name = 'listings'

urlpatterns = [
    # Listing endpoints - RESTful design
    path('', ListingCreateListView.as_view(), name='listing-list-create'),  # GET (list) and POST (create)
    path('my-listings/', MyListingsView.as_view(), name='my-listings'),
    path('<uuid:id>/', ListingDetailView.as_view(), name='listing-detail'),
    path('<uuid:id>/update/', UpdateListingView.as_view(), name='listing-update'),
    path('<uuid:id>/cancel/', CancelListingView.as_view(), name='listing-cancel'),
    
    # Quality report endpoints
    path('<uuid:id>/quality-report/', AddQualityReportView.as_view(), name='add-quality-report'),
    
    # Helper endpoints
    path('price-suggestion/', PriceSuggestionView.as_view(), name='price-suggestion'),
]
