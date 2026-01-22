"""
API Views for bidding
"""
from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from .models import Bid, BidHistory
from listings.models import CropListing
from .serializers import (
    BidSerializer,
    BidDetailSerializer,
    PlaceBidSerializer,
    BidHistorySerializer
)


class PlaceBidView(APIView):
    """
    Place a new bid on a listing (Buyers only)
    POST /api/v1/bidding/place-bid
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        # Verify user is a buyer
        if request.user.user_type != 'BUYER':
            return Response({
                'success': False,
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'Only buyers can place bids'
                }
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Check if buyer profile exists
        if not hasattr(request.user, 'buyer_profile'):
            return Response({
                'success': False,
                'error': {
                    'code': 'PROFILE_NOT_FOUND',
                    'message': 'Please create your buyer profile first'
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = PlaceBidSerializer(data=request.data)
        
        if serializer.is_valid():
            listing = CropListing.objects.get(id=serializer.validated_data['listing_id'])
            
            # Check if buyer is bidding on their own listing
            if hasattr(request.user, 'farmer_profile') and listing.farmer == request.user.farmer_profile:
                return Response({
                    'success': False,
                    'error': {
                        'code': 'SELF_BID',
                        'message': 'Farmers cannot bid on their own listings'
                    }
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Create the bid
            bid = Bid.objects.create(
                listing=listing,
                buyer=request.user.buyer_profile,
                bid_amount_per_quintal=serializer.validated_data['bid_amount_per_quintal'],
                buyer_notes=serializer.validated_data.get('buyer_notes', '')
            )
            
            # Create bid history entry
            BidHistory.objects.create(
                bid=bid,
                action='PLACED',
                bid_amount=bid.bid_amount_per_quintal,
                new_status='ACTIVE',
                notes='Bid placed successfully'
            )
            
            # Return detailed response
            detail_serializer = BidDetailSerializer(bid)
            
            return Response({
                'success': True,
                'message': 'Bid placed successfully',
                'data': detail_serializer.data
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': 'Invalid input data',
                'details': serializer.errors
            }
        }, status=status.HTTP_400_BAD_REQUEST)


class ListingBidsView(generics.ListAPIView):
    """
    Get all bids for a specific listing
    GET /api/v1/bidding/listing/{listing_id}/bids
    """
    serializer_class = BidSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        listing_id = self.kwargs.get('listing_id')
        
        # Farmers can see all bids on their listings
        # Buyers can only see their own bids
        if self.request.user.user_type == 'FARMER':
            if hasattr(self.request.user, 'farmer_profile'):
                return Bid.objects.filter(
                    listing_id=listing_id,
                    listing__farmer=self.request.user.farmer_profile
                ).order_by('-bid_amount_per_quintal', '-created_at')
        
        elif self.request.user.user_type == 'BUYER':
            if hasattr(self.request.user, 'buyer_profile'):
                return Bid.objects.filter(
                    listing_id=listing_id,
                    buyer=self.request.user.buyer_profile
                ).order_by('-created_at')
        
        return Bid.objects.none()


class MyBidsView(generics.ListAPIView):
    """
    Get all bids placed by the logged-in buyer
    GET /api/v1/bidding/my-bids
    """
    serializer_class = BidSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.user_type != 'BUYER':
            return Bid.objects.none()
        
        if hasattr(self.request.user, 'buyer_profile'):
            # Filter by status if provided
            status_filter = self.request.query_params.get('status')
            queryset = Bid.objects.filter(buyer=self.request.user.buyer_profile)
            
            if status_filter:
                queryset = queryset.filter(bid_status=status_filter.upper())
            
            return queryset.order_by('-created_at')
        
        return Bid.objects.none()


class BidDetailView(generics.RetrieveAPIView):
    """
    Get bid details
    GET /api/v1/bidding/{id}
    """
    serializer_class = BidDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'id'
    
    def get_queryset(self):
        # Users can only view their own bids
        # Farmers can view bids on their listings
        user = self.request.user
        
        if user.user_type == 'BUYER' and hasattr(user, 'buyer_profile'):
            return Bid.objects.filter(buyer=user.buyer_profile)
        elif user.user_type == 'FARMER' and hasattr(user, 'farmer_profile'):
            return Bid.objects.filter(listing__farmer=user.farmer_profile)
        
        return Bid.objects.none()


class WithdrawBidView(APIView):
    """
    Withdraw a bid (Buyer only)
    POST /api/v1/bidding/{id}/withdraw
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, id):
        try:
            bid = Bid.objects.get(id=id)
        except Bid.DoesNotExist:
            return Response({
                'success': False,
                'error': {
                    'code': 'NOT_FOUND',
                    'message': 'Bid not found'
                }
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Verify ownership
        if request.user.user_type != 'BUYER' or bid.buyer.user != request.user:
            return Response({
                'success': False,
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'You can only withdraw your own bids'
                }
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Can't withdraw winning bid
        if bid.is_winning:
            return Response({
                'success': False,
                'error': {
                    'code': 'WINNING_BID',
                    'message': 'Cannot withdraw winning bid. Please contact support.'
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update bid status
        previous_status = bid.bid_status
        bid.bid_status = 'WITHDRAWN'
        bid.save()
        
        # Create history entry
        BidHistory.objects.create(
            bid=bid,
            action='WITHDRAWN',
            bid_amount=bid.bid_amount_per_quintal,
            previous_status=previous_status,
            new_status='WITHDRAWN',
            notes='Bid withdrawn by buyer'
        )
        
        return Response({
            'success': True,
            'message': 'Bid withdrawn successfully'
        })


class BidStatisticsView(APIView):
    """
    Get bidding statistics for buyer
    GET /api/v1/bidding/statistics
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        if request.user.user_type != 'BUYER':
            return Response({
                'success': False,
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'Only buyers can view bid statistics'
                }
            }, status=status.HTTP_403_FORBIDDEN)
        
        if not hasattr(request.user, 'buyer_profile'):
            return Response({
                'success': False,
                'error': {
                    'code': 'PROFILE_NOT_FOUND',
                    'message': 'Buyer profile not found'
                }
            }, status=status.HTTP_404_NOT_FOUND)
        
        buyer = request.user.buyer_profile
        
        total_bids = Bid.objects.filter(buyer=buyer).count()
        winning_bids = Bid.objects.filter(buyer=buyer, is_winning=True).count()
        outbid_bids = Bid.objects.filter(buyer=buyer, bid_status='OUTBID').count()
        won_bids = Bid.objects.filter(buyer=buyer, bid_status='WON').count()
        
        return Response({
            'success': True,
            'data': {
                'total_bids': total_bids,
                'winning_bids': winning_bids,
                'outbid_bids': outbid_bids,
                'won_bids': won_bids,
                'active_bids': Bid.objects.filter(buyer=buyer, bid_status__in=['ACTIVE', 'WINNING']).count()
            }
        })
