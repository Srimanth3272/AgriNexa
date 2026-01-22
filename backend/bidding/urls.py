"""
URL routing for bidding app
"""
from django.urls import path
from .views import (
    PlaceBidView,
    ListingBidsView,
    MyBidsView,
    BidDetailView,
    WithdrawBidView,
    BidStatisticsView
)

app_name = 'bidding'

urlpatterns = [
    # Bid endpoints
    path('place-bid', PlaceBidView.as_view(), name='place-bid'),
    path('my-bids', MyBidsView.as_view(), name='my-bids'),
    path('statistics', BidStatisticsView.as_view(), name='statistics'),
    path('<uuid:id>', BidDetailView.as_view(), name='bid-detail'),
    path('<uuid:id>/withdraw', WithdrawBidView.as_view(), name='withdraw-bid'),
    
    # Listing-specific bids
    path('listing/<uuid:listing_id>/bids', ListingBidsView.as_view(), name='listing-bids'),
]
