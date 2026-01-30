"""
API Views for crop listings
"""
from rest_framework import status, generics, permissions, filters
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import action
from django.db.models import Q, Avg
from .models import CropListing, QualityReport, MarketPrice
from .serializers import (
    CropListingSerializer,
    CropListingDetailSerializer,
    CropListingCreateSerializer,
    QualityReportSerializer,
    MarketPriceSerializer,
    PriceSuggestionSerializer
)


class ListingCreateListView(APIView):
    """
    Combined view for listing and creating listings (RESTful)
    GET /api/v1/listings/ - List all active listings
    POST /api/v1/listings/ - Create new listing (Farmers only)
    """
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        """List all active listings with search and filter"""
        queryset = CropListing.objects.filter(listing_status='ACTIVE')
        
        # Filter by search
        search = request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(variety__icontains=search) |
                Q(description__icontains=search) |
                Q(farm_location__icontains=search)
            )
        
        # Filter by variety
        variety = request.query_params.get('variety')
        if variety:
            queryset = queryset.filter(variety__icontains=variety)
        
        # Filter by quality grade
        quality_grade = request.query_params.get('quality_grade')
        if quality_grade:
            queryset = queryset.filter(quality_grade=quality_grade.upper())
        
        # Filter by state
        state = request.query_params.get('state')
        if state:
            queryset = queryset.filter(farmer__state__icontains=state)
        
        # Filter by minimum quantity
        min_quantity = request.query_params.get('min_quantity')
        if min_quantity:
            queryset = queryset.filter(quantity_quintals__gte=min_quantity)
        
        # Filter by price range
        min_price = request.query_params.get('min_price')
        max_price = request.query_params.get('max_price')
        if min_price:
            queryset = queryset.filter(minimum_price_per_quintal__gte=min_price)
        if max_price:
            queryset = queryset.filter(minimum_price_per_quintal__lte=max_price)
        
        queryset = queryset.select_related('farmer__user').order_by('-created_at')
        
        serializer = CropListingSerializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def post(self, request):
        """Create new listing (Farmers only)"""
        # Check authentication
        if not request.user.is_authenticated:
            return Response({
                'success': False,
                'error': {
                    'code': 'AUTHENTICATION_REQUIRED',
                    'message': 'Authentication required'
                }
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        # Verify user is a farmer
        if request.user.user_type != 'FARMER':
            return Response({
                'success': False,
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'Only farmers can create listings'
                }
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Check if farmer profile exists
        if not hasattr(request.user, 'farmer_profile'):
            return Response({
                'success': False,
                'error': {
                    'code': 'PROFILE_NOT_FOUND',
                    'message': 'Please create your farmer profile first'
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = CropListingCreateSerializer(data=request.data, context={'request': request})
        
        if serializer.is_valid():
            listing = serializer.save()
            
            # Return detailed response
            detail_serializer = CropListingDetailSerializer(listing)
            
            return Response({
                'success': True,
                'message': 'Listing created successfully and is now active',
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


class ListingDetailView(generics.RetrieveAPIView):
    """
    Get listing details
    GET /api/v1/listings/{id}/
    """
    serializer_class = CropListingDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'id'
    
    def get_queryset(self):
        return CropListing.objects.select_related('farmer__user', 'quality_report')
    
    def retrieve(self, request, *args, **kwargs):
        listing = self.get_object()
        
        # Increment view count
        listing.views_count += 1
        listing.save(update_fields=['views_count'])
        
        serializer = self.get_serializer(listing)
        return Response({
            'success': True,
            'data': serializer.data
        })


class MyListingsView(generics.ListAPIView):
    """
    Get logged-in farmer's listings
    GET /api/v1/listings/my-listings/
    """
    serializer_class = CropListingSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Only farmers can access this
        if self.request.user.user_type != 'FARMER':
            return CropListing.objects.none()
        
        if hasattr(self.request.user, 'farmer_profile'):
            return CropListing.objects.filter(farmer=self.request.user.farmer_profile).order_by('-created_at')
        
        return CropListing.objects.none()
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })


class UpdateListingView(APIView):
    """
    Update listing (Farmer only, own listings)
    PATCH /api/v1/listings/{id}/update/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def patch(self, request, id):
        try:
            listing = CropListing.objects.get(id=id)
        except CropListing.DoesNotExist:
            return Response({
                'success': False,
                'error': {
                    'code': 'NOT_FOUND',
                    'message': 'Listing not found'
                }
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Verify ownership
        if listing.farmer.user != request.user:
            return Response({
                'success': False,
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'You can only update your own listings'
                }
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Can't update sold/closed listings
        if listing.listing_status in ['SOLD', 'BIDDING_CLOSED']:
            return Response({
                'success': False,
                'error': {
                    'code': 'INVALID_STATUS',
                    'message': 'Cannot update sold or closed listings'
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update allowed fields
        allowed_fields = ['description', 'photos', 'auction_end_date']
        for field in allowed_fields:
            if field in request.data:
                setattr(listing, field, request.data[field])
        
        listing.save()
        
        serializer = CropListingDetailSerializer(listing)
        return Response({
            'success': True,
            'message': 'Listing updated successfully',
            'data': serializer.data
        })


class CancelListingView(APIView):
    """
    Cancel listing (Farmer only)
    POST /api/v1/listings/{id}/cancel/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, id):
        try:
            listing = CropListing.objects.get(id=id)
        except CropListing.DoesNotExist:
            return Response({
                'success': False,
                'error': {
                    'code': 'NOT_FOUND',
                    'message': 'Listing not found'
                }
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Verify ownership
        if listing.farmer.user != request.user:
            return Response({
                'success': False,
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'You can only cancel your own listings'
                }
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Can't cancel already sold listings
        if listing.listing_status == 'SOLD':
            return Response({
                'success': False,
                'error': {
                    'code': 'ALREADY_SOLD',
                    'message': 'Cannot cancel sold listings'
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        listing.listing_status = 'CANCELLED'
        listing.save()
        
        return Response({
            'success': True,
            'message': 'Listing cancelled successfully'
        })


class AddQualityReportView(APIView):
    """
    Add quality report to listing
    POST /api/v1/listings/{id}/quality-report/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, id):
        try:
            listing = CropListing.objects.get(id=id)
        except CropListing.DoesNotExist:
            return Response({
                'success': False,
                'error': {
                    'code': 'NOT_FOUND',
                    'message': 'Listing not found'
                }
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Verify ownership
        if listing.farmer.user != request.user:
            return Response({
                'success': False,
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'You can only add quality reports to your own listings'
                }
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Check if quality report already exists
        if hasattr(listing, 'quality_report'):
            return Response({
                'success': False,
                'error': {
                    'code': 'REPORT_EXISTS',
                    'message': 'Quality report already exists for this listing'
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = QualityReportSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(listing=listing)
            
            return Response({
                'success': True,
                'message': 'Quality report added successfully',
                'data': serializer.data
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': 'Invalid input data',
                'details': serializer.errors
            }
        }, status=status.HTTP_400_BAD_REQUEST)


class PriceSuggestionView(APIView):
    """
    Get price suggestions based on market data
    GET /api/v1/listings/price-suggestion/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        serializer = PriceSuggestionSerializer(data=request.query_params)
        
        if not serializer.is_valid():
            return Response({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Invalid parameters',
                    'details': serializer.errors
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        crop_type = serializer.validated_data.get('crop_type', 'PADDY')
        variety = serializer.validated_data.get('variety', '')
        state = serializer.validated_data.get('state', '')
        
        # If farmer, use their state
        if hasattr(request.user, 'farmer_profile') and not state:
            state = request.user.farmer_profile.state
        
        # Get recent market prices
        queryset = MarketPrice.objects.filter(crop_type__iexact=crop_type).order_by('-price_date')[:30]
        
        if variety:
            queryset = queryset.filter(variety__icontains=variety)
        if state:
            queryset = queryset.filter(state__iexact=state)
        
        if not queryset.exists():
            return Response({
                'success': True,
                'message': 'No market data available for this crop',
                'data': {
                    'suggested_price': None,
                    'avg_price_30_days': None,
                    'min_price_30_days': None,
                    'max_price_30_days': None
                }
            })
        
        # Calculate statistics
        prices = [p.price_per_quintal for p in queryset]
        avg_price = sum(prices) / len(prices) if prices else 0
        min_price = min(prices) if prices else 0
        max_price = max(prices) if prices else 0
        
        # Suggest price (95% of average to be competitive)
        suggested_price = round(avg_price * 0.95, 2)
        
        return Response({
            'success': True,
            'data': {
                'suggested_price': suggested_price,
                'avg_price_30_days': round(avg_price, 2),
                'min_price_30_days': round(min_price, 2),
                'max_price_30_days': round(max_price, 2),
                'data_points': len(prices),
                'crop_type': crop_type,
                'variety': variety or 'All varieties',
                'state': state or 'All states'
            }
        })
