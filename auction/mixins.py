from django.contrib.auth.mixins import UserPassesTestMixin, LoginRequiredMixin
from django.shortcuts import redirect
from django.contrib import messages
from .models import *
class ProfileMixin(LoginRequiredMixin):
    login_url = '/login_user/'  # Your login page
    redirect_field_name = 'next'
    def get_profile(self):
        user = self.request.user
        try:
            return Bidder.objects.get(user=user)
        except Bidder.DoesNotExist:
            try:
                return Auction_User.objects.get(user=user)
            except Auction_User.DoesNotExist:
                return None

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        profile = self.get_profile()
        ctx["profile"] = profile
        ctx["is_bidder"] = isinstance(profile, Bidder)
        ctx["is_seller"] = isinstance(profile, Auction_User)
        return ctx


class MembershipRequiredMixin(ProfileMixin, UserPassesTestMixin):

    def test_func(self):
        profile = self.get_profile()
        if not profile:
            messages.error(self.request, "Create your profile first.")
            return False
        return getattr(profile.membership, "fee", "") == "Paid"

    def handle_no_permission(self):
        messages.warning(self.request, "Please complete membership payment.")
        return redirect("Member_Payment_mode")

class SellerOnlyMixin(ProfileMixin, UserPassesTestMixin):
    def test_func(self):
        profile = self.get_profile()
        
        # BIDDER → Bidder-friendly message
        if isinstance(profile, Bidder):
            messages.error(self.request, 
                "❌ Bidders cannot access of this page. "
            )
            return False
        
        # UNPAID SELLER → Seller payment message
        if isinstance(profile, Auction_User) and profile.membership.fee != "Paid":
            messages.warning(self.request, 
                "💳 Complete **seller membership** payment first."
            )
            return False
        
        # PAID SELLER → Access granted
        return isinstance(profile, Auction_User)
    
    def handle_no_permission(self):
        profile = self.get_profile()
        if not self.request.user.is_authenticated:
            return redirect("login_user")
        elif isinstance(profile, Auction_User):
            return redirect("Member_Payment_mode")
        else:
            return redirect("home")  # Bidder goes home

class BidderOnlyMixin(ProfileMixin, UserPassesTestMixin):
    def test_func(self):
        profile = self.get_profile()
        if isinstance(profile, Bidder) and profile.membership.fee == "Paid":
            return True
        messages.error(self.request, 
            "🔒 Complete bidder membership first."
        )
        return False