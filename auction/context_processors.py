from .models import Bidder, Auction_User

def user_type(request):
    """
    Determine if authenticated user is:
    - Superuser (admin) - Full access to everything
    - Bidder - Limited access (Home, Auction, Bidder Status only)
    - Seller (Auction_User) - Full access (All features)
    - Both Bidder & Seller - Full access (All features)
    """
    is_bidder = False
    is_seller = False
    is_superuser = False
    
    if request.user.is_authenticated:
        # Check if user is a superuser
        is_superuser = request.user.is_superuser
        
        # Only check Bidder/Seller if not superuser
        if not is_superuser:
            # Check if user is a Bidder
            try:
                Bidder.objects.get(user=request.user)
                is_bidder = True
            except Bidder.DoesNotExist:
                is_bidder = False
            
            # Check if user is a Seller (Auction_User)
            try:
                Auction_User.objects.get(user=request.user)
                is_seller = True
            except Auction_User.DoesNotExist:
                is_seller = False
        else:
            # Superuser has full access - no restrictions
            is_bidder = False
            is_seller = False
    
    return {
        'is_bidder': is_bidder,
        'is_seller': is_seller,
        'is_superuser': is_superuser,
    }
