from django.shortcuts import render,redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login,logout
from .models import *
import datetime
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import TemplateView,FormView,ListView
from .mixins import ProfileMixin,MembershipRequiredMixin,SellerOnlyMixin
from django.contrib.auth.views import LoginView
from django.http import JsonResponse
from .forms import AddProductForm,CustomAuthForm
from datetime import date
from django.urls import reverse_lazy
from django.conf import settings

class HomeView(ProfileMixin, TemplateView):
    template_name = "carousel.html"

    def dispatch(self, request, *args, **kwargs):
        # if not logged in, just show home
        if not request.user.is_authenticated:
            return super().dispatch(request, *args, **kwargs)

        # if logged in, redirect based on profile type
        user = request.user
        try:
            Bidder.objects.get(user=user)
            return redirect("profile1")
        except Bidder.DoesNotExist:
            pass

        try:
            Auction_User.objects.get(user=user)
            return redirect("trainer_home")
        except Auction_User.DoesNotExist:
            pass

        # if no specific profile, fall back to normal home
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        # you can add extra data here later (e.g., new products, stats)
        return ctx

def new():
    status = Status.objects.get(status="pending")
    new_pro = Product.objects.filter(status=status)
    return new_pro


def About(request):
    return render(request, 'about.html')


def Contact(request):
    return render(request, 'contact.html')



class UserLoginView(LoginView):
    template_name = "login.html"
    form_class = CustomAuthForm
    redirect_authenticated_user = True
    
    def get_success_url(self):
        """Role-based redirect"""
        try:
            Bidder.objects.get(user=self.request.user)
            return reverse_lazy("profile1")  # Bidder dashboard
        except:
            return reverse_lazy("profile1")  # Seller dashboard
    
    def form_valid(self, form):
        """Success with role detection"""
        user = form.get_user()
        try:
            Bidder.objects.get(user=user)
            messages.success(self.request, f"✅ Welcome {user.username}! Bidder login.")
        except:
            messages.success(self.request, f"✅ Welcome {user.username}! Seller login.")
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, "❌ Invalid username or password.")
        return super().form_invalid(form)

def Login_Admin(request):
    error = ""
    if request.method == "POST":
        u = request.POST['uname']
        p = request.POST['pwd']
        user = authenticate(username=u, password=p)
        if user:
            login(request, user)
            error = "yes"
        else:
            error = "not"

    d = {'error': error}
    return render(request, 'loginadmin.html', d)

def Signup_User(request):
    error = False
    if request.method == 'POST':
        f = request.POST['fname']
        l = request.POST['lname']
        u = request.POST['uname']
        e = request.POST['email']
        p = request.POST['pwd']
        con = request.POST['contact']
        add = request.POST['add']
        d2 = request.POST['dob']
        reg = request.POST['reg']
        i = request.FILES['image']
        user = User.objects.create_user(email=e, username=u, password=p, first_name=f,last_name=l)
        mem = Member_fee.objects.get(fee="Unpaid")
        if reg == "Bidder":
            sign = Bidder.objects.create(membership=mem,user=user,contact=con,address=add,dob=d2,image=i)
        else:
            sign = Auction_User.objects.create(membership=mem,user=user,contact=con,address=add,dob=d2,image=i)
        error = True
    d = {'error':error}
    return render(request,'signup.html',d)

def Admin_Home(request):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count=0
    if new2:
        count+=1
    all_p = 0
    all_b=0
    all_s = 0
    pro = Product.objects.all()
    bid = Bidder.objects.all()
    sel = Auction_User.objects.all()
    for i in pro:
        all_p+=1
    for i in bid:
        all_b+=1
    for i in sel:
        all_s+=1
    data1  = User.objects.get(id=request.user.id)
    data = Bidder.objects.get(user=data1)
    d = {'data':data,'count':count,'new2':new2,'all_p':all_p,'all_b':all_b,'all_s':all_s}
    return render(request,'admin_home.html',d)

class BidderHomeView(MembershipRequiredMixin, TemplateView):
    template_name = "dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        profile = self.get_profile()
        # error flag like your old code
        ctx["error"] = "pat" if isinstance(profile, Bidder) else ""
        ctx["data"] = profile
        return ctx

def Profile1(request):
    new2 = new()
    count = 0
    if new2:
        count += 1
    data = 0
    user=User.objects.get(username=request.user.username)
    error=""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)
    user = User.objects.get(id=request.user.id)
    u = ""
    try:
        pro = Bidder.objects.get(user=user)
        u = "member"
    except:
        pro = Auction_User.objects.get(user=user)
        u = "trainer"
    d = {'pro':pro,'error':error,'data':data,'count':count,'new2':new2}
    return render(request,'profile1.html',d)

def Auction_Home(request):
    if not request.user.is_authenticated:
        return redirect('login_user')
    sign = 0
    user = User.objects.get(username=request.user.username)
    error=""
    try:
        sign = Bidder.objects.get(user=user)
        if sign:
            error = "pat"
    except:
        sign = Auction_User.objects.get(user=user)
    if sign.membership.fee == "Unpaid":
        return redirect('Member_Payment_mode')
    d = {'error': error,'data':sign}
    return render(request,'dashboard.html',d)

def profile(request):
    if not request.user.is_authenticated:
        return redirect('login_user')
    sign = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        sign = Bidder.objects.get(user=user)
        if sign:
            error = "pat"
    except:
        sign = Auction_User.objects.get(user=user)
    if sign.membership.fee == "Unpaid":
        return redirect('Member_Payment_mode')
    user = User.objects.get(id=request.user.id)
    u=""
    try:
        pro = Bidder.objects.get(user=user)
        u = "member"
    except:
        pro = Auction_User.objects.get(user=user)
        u = "trainer"
    d = {'pro':pro,'error':error,"u":u,'data':sign}
    return render(request,'profile.html',d)


@login_required
@require_http_methods(["GET", "POST"])
def Logout(request):
    """Clean logout"""
    try:
        from .models import Bidder
        if Bidder.objects.filter(user=request.user).exists():
            messages.success(request, "👋 Happy bidding next time!")
        else:
            messages.success(request, "👋 Seller logged out successfully!")
    except:
        messages.success(request, "👋 See you soon!")
    
    logout(request)
    return redirect("home")
def Change_Password(request):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    sign = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        sign = Bidder.objects.get(user=user)
        if sign:
            error = "pat"
    except:
        sign = Auction_User.objects.get(user=user)
    terror = ""
    if request.method=="POST":
        n = request.POST['pwd1']
        c = request.POST['pwd2']
        o = request.POST['pwd3']
        if c == n:
            u = User.objects.get(username__exact=request.user.username)
            u.set_password(n)
            u.save()
            terror = "yes"
        else:
            terror = "not"
    d = {'error':error,'terror':terror,'data':sign,'count':count,'new2':new2}
    return render(request,'change_password.html',d)

def Change_Password1(request):
    if not request.user.is_authenticated:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    sign = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        sign = Bidder.objects.get(user=user)
        if sign:
            error = "pat"
    except:
        sign = Auction_User.objects.get(user=user)
    if sign.membership.fee == "Unpaid":
        return redirect('Member_Payment_mode')
    terror = ""
    if request.method=="POST":
        n = request.POST['pwd1']
        c = request.POST['pwd2']
        o = request.POST['pwd3']
        if c == n:
            u = User.objects.get(username__exact=request.user.username)
            u.set_password(n)
            u.save()
            terror = "yes"
        else:
            terror = "not"
    d = {'error':error,'terror':terror,'data':sign,'count':count,'new2':new2}
    return render(request,'change_password1.html',d)

def Edit_Profile(request):
    if not request.user.is_authenticated:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    terror = False
    if request.method == 'POST':
        f = request.POST['fname']
        l = request.POST['lname']
        u = request.POST['uname']
        try:
            i = request.FILES['image']
            pro.image=i
            pro.save()
        except:
            pass
        ad = request.POST['address']
        e = request.POST['email']
        con = request.POST['contact']
        pro.address = ad
        pro.contact=con
        user1.first_name = f
        user1.last_name = l
        user1.email = e
        user1.save()
        pro.save()
        terror = True
    d = {'terror':terror,'pro':pro,'data':pro,'count':count,'new2':new2}
    return render(request, 'edit_profile.html',d)

def Edit_Profile1(request):
    if not request.user.is_authenticated:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    if pro.membership.fee == "Unpaid":
        return redirect('Member_Payment_mode')
    terror = False
    if request.method == 'POST':
        f = request.POST['fname']
        l = request.POST['lname']
        u = request.POST['uname']
        try:
            i = request.FILES['image']
            pro.image=i
            pro.save()
        except:
            pass
        ad = request.POST['address']
        e = request.POST['email']
        con = request.POST['contact']
        pro.address = ad
        pro.contact=con
        user1.first_name = f
        user1.last_name = l
        user1.email = e
        user1.save()
        pro.save()
        terror = True
    d = {'terror':terror,'pro':pro,'data':pro,'count':count,'new2':new2}
    return render(request, 'edit_profile1.html',d)

def Add_Category(request):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    error = False
    if request.method == 'POST':
        n = request.POST['cat']
        Category.objects.create(name=n)
        error = True
    d = {'error':error,'pro':pro,'data':pro,'count':count,'new2':new2}
    return render(request, 'add_category.html',d)


def Edit_Category(request,pid):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    error = False
    cat = Category.objects.get(id=pid)
    if request.method == 'POST':
        n = request.POST['cat']
        cat.name = n
        cat.save()
        error = True
    d = {'error':error,'pro':pro,'data':pro,'cat':cat,'count':count,'new2':new2}
    return render(request, 'edit_category.html',d)

def delete_category(request,pid):
    cat = Category.objects.get(id=pid)
    cat.delete()
    return redirect('view_category')


def view_category(request):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro = ""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error = "pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    cat = Category.objects.all()
    d = {'error':error,'pro':pro,'data':pro,'cat':cat,'count':count,'new2':new2}
    return render(request,'view_category.html',d)

def view_feedback(request):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro = ""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error = "pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    cat = Send_Feedback.objects.all()
    d = {'error':error,'pro':pro,'data':pro,'cat':cat,'count':count,'new2':new2}
    return render(request,'view_feedback.html',d)

def Add_SubCategory(request):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    error = False
    cat = Category.objects.all()
    if request.method == 'POST':
        n = request.POST['cat']
        s = request.POST['scat']
        cat1 = Category.objects.get(name=n)
        Sub_Category.objects.create(name=s,category=cat1)
        error = True
    d = {'error':error,'pro':pro,'data':pro,'cat':cat,'count':count,'new2':new2}
    return render(request, 'add_sub_category.html',d)


def Edit_SubCategory(request,pid):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    error = False
    cat = Category.objects.all()
    subcat = Sub_Category.objects.get(id=pid)
    if request.method == 'POST':
        n = request.POST['cat']
        s = request.POST['scat']
        subcat.category = Category.objects.get(name=n)
        subcat.name = s
        subcat.save()
        error = True
    d = {'error':error,'pro':pro,'data':pro,'cat':cat,'subcat':subcat,'count':count,'new2':new2}
    return render(request, 'edit_subcategory.html',d)

def delete_subcategory(request,pid):
    cat = Sub_Category.objects.get(id=pid)
    cat.delete()
    return redirect('view_subcategory')

def delete_feedback(request,pid):
    cat = Send_Feedback.objects.get(id=pid)
    cat.delete()
    return redirect('view_feedback')


def view_subcategory(request):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro = ""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error = "pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    cat = Sub_Category.objects.all()
    d = {'error':error,'pro':pro,'data':pro,'cat':cat,'count':count,'new2':new2}
    return render(request,'view_subcategory.html',d)


def Add_Session_date(request):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    error = False
    if request.method == 'POST':
        d = request.POST['date']
        cat1 = Session_date.objects.create(date=d)
        error = True
    d = {'error':error,'pro':pro,'data':pro,'count':count,'new2':new2}
    return render(request, 'Add_session_date.html',d)


def Edit_Session_date(request,pid):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    error = False
    ses = Session_date.objects.get(id=pid)
    if request.method == 'POST':
        n = request.POST['date']
        ses.date = n
        ses.save()
        error = True
    d = {'error':error,'pro':pro,'data':pro,'ses':ses,'count':count,'new2':new2}
    return render(request, 'edit_session_date.html',d)

def delete_session_date(request,pid):
    cat = Session_date.objects.get(id=pid)
    cat.delete()
    return redirect('view_session_date')


def view_session_date(request):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro = ""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error = "pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    cat = Session_date.objects.all()
    d = {'error':error,'pro':pro,'data':pro,'date1':cat,'count':count,'new2':new2}
    return render(request,'view_session_date.html',d)


def Add_Session_time(request):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    error = False
    sed = Session_date.objects.all()
    if request.method == 'POST':
        d = request.POST['date']
        t = request.POST['time']
        d1 = Session_date.objects.get(date=d)
        cat1 = Session_Time.objects.create(date=d1,time=t)
        error = True
    d = {'error':error,'pro':pro,'data':pro,'sed':sed,'count':count,'new2':new2}
    return render(request, 'add_session_time.html',d)

def New_product(request):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    error = False
    st = Status.objects.get(status = "pending")
    prod = Aucted_Product.objects.all()
    d = {'error':error,'pro':pro,'data':pro,'prod':prod,'count':count,'new2':new2}
    return render(request, 'new_product.html',d)

def All_product2(request):
    if not request.user.is_authenticated:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    error = False
    st = Status.objects.get(status = "pending")
    prod = Aucted_Product.objects.all()
    d = {'error':error,'pro':pro,'data':pro,'prod':prod,'count':count,'new2':new2}
    return render(request, 'all_product2.html',d)


def Bidder_User(request):
    if not request.user.is_staff:
        return redirect('login_user')
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    error = False
    st = Status.objects.get(status = "pending")
    prod = Bidder.objects.all()
    d = {'error':error,'pro':pro,'data':pro,'prod':prod}
    return render(request, 'new_user.html',d)

def Seller_User(request):
    if not request.user.is_staff:
        return redirect('login_user')
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    error = False
    st = Status.objects.get(status = "pending")
    prod = Auction_User.objects.all()
    d = {'error':error,'pro':pro,'data':pro,'prod':prod}
    return render(request, 'auction_user.html',d)

def result(request):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    error = False
    pro1 = Participant.objects.all()
    d = {'error':error,'pro':pro1,'data':pro,'count':count,'new2':new2}
    return render(request, 'result.html',d)

def Winner(request,pid):
    if not request.user.is_authenticated:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro=""
    error = ""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    error = False
    pro1 = Participant.objects.get(id=pid)
    d = {'error':error,'pro':pro1,'data':pro,'count':count,'new2':new2}
    return render(request, 'winner_announced.html',d)

def Winner2(request,pid):
    if not request.user.is_authenticated:
        return redirect('login_user')
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)

    if data.membership.fee == "Unpaid":
        return redirect('Member_Payment_mode')
    pro2 = Product.objects.get(id=pid)
    au = Aucted_Product.objects.get(product=pro2)
    re = Result.objects.get(result="Winner")
    pro1 = Participant.objects.get(aucted_product=au, result=re)
    d = {'pro': pro1, 'error': error}
    return render(request, 'winner2.html', d)

def Winner1(request,pid):
    if not request.user.is_authenticated:
        return redirect('login_user')
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)
    if data.membership.fee == "Unpaid":
        return redirect('Member_Payment_mode')
    pro2 = Product.objects.get(id=pid)
    au = Aucted_Product.objects.get(product=pro2)
    re = Result.objects.get(result="Winner")
    pro1 = ""
    try:
        pro1 = Participant.objects.get(aucted_product=au, result=re)
    except:
        pass
    terror = False
    if not pro1:
        terror=True
    d = {'pro':pro1,'error':error,'terror':terror}
    return render(request,'winner2.html',d)



def Edit_Session_time(request,pid):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro=""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error="pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    error = False
    sed = Session_date.objects.all()
    sett = Session_Time.objects.get(id=pid)
    if request.method == 'POST':
        d = request.POST['date']
        t = request.POST['time']
        sedd = Session_date.objects.get(id=d)
        sett.date = sedd
        sett.time = t
        sett.save()
        error = True
    d = {'error':error,'pro':pro,'data':pro,'sed':sed,'sett':sett,'count':count,'new2':new2}
    return render(request, 'edit_session_time.html',d)

def delete_session_time(request,pid):
    cat = Session_Time.objects.get(id=pid)
    cat.delete()
    return redirect('view_session_time')


def view_session_time(request):
    if not request.user.is_staff:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    user1 = User.objects.get(id=request.user.id)
    pro = ""
    try:
        pro = Bidder.objects.get(user=user1)
        if pro:
            error = "pat"
    except:
        pro = Auction_User.objects.get(user=user1)
    cat = Session_Time.objects.all()
    d = {'error':error,'pro':pro,'data':pro,'time1':cat,'count':count,'new2':new2}
    return render(request,'view_session_time.html',d)


def Feedback(request):
    if not request.user.is_authenticated:
        return redirect('login_user')
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)
    if data.membership.fee == "Unpaid":
        return redirect('Member_Payment_mode')
    date1 = datetime.date.today()
    user = User.objects.get(id=request.user.id)
    pro = ""
    try:
        pro = Bidder.objects.filter(user=user).first()
    except:
        pro = Auction_User.objects.filter(user=user).first()
    terror = False
    if request.method == "POST":
        d = request.POST['date']
        u = request.POST['uname']
        e = request.POST['email']
        con = request.POST['contact']
        m = request.POST['desc']
        user = User.objects.filter(username=u, email=e).first()
        try:
            pro = Bidder.objects.filter(user=user, contact=con).first()
        except:
            pro = Auction_User.objects.filter(user=user, contact=con).first()
        Send_Feedback.objects.create(profile=user, date=d, message1=m)
        terror = True
    d = {'pro': pro, 'date1': date1,'terror':terror,'error':error}
    return render(request, 'feedback.html', d)

class AddProductView(SellerOnlyMixin, FormView):
    template_name = "add_product.html"
    form_class = AddProductForm
    success_url = reverse_lazy('all_product')  
    
    def get_form_kwargs(self):
        """Pass initial data from context"""
        kwargs = super().get_form_kwargs()
        # Pre-populate with context data your template expects
        kwargs['initial'] = {}
        return kwargs
    
    def get_context_data(self, **kwargs):
        """Provide ALL data your template expects"""
        context = super().get_context_data(**kwargs)
        
        # Your template expects these exact variable names:
        context['date1'] = date.today()
        context['sed'] = Session_date.objects.all()      # Session dates
        context['sett'] = Session_Time.objects.all()     # Session times  
        context['cat'] = Category.objects.all()          # Categories
        context['scat'] = Sub_Category.objects.none()    # Subcategories (loaded via AJAX)
        context['error'] = ''  # Your template flag
        
        return context
    
    def form_valid(self, form):
        try:
            product_data = form.cleaned_data
            
            # Get pending status
            status_pending = Status.objects.get(status="pending")
            
            # ✅ Use form objects directly
            sub_category = product_data['scat']
            session_time = product_data['time']
            
            # Create Product
            product = Product.objects.create(
                status=status_pending,
                session=session_time,
                category=sub_category,
                name=product_data['p_name'],
                min_price=product_data['price'],
                images=product_data['image']
            )
            
            # Create Aucted_Product
            seller = Auction_User.objects.get(user=self.request.user)
            Aucted_Product.objects.create(product=product, user=seller)
            
            messages.success(self.request, "✅ Product added successfully!")
            
            # ✅ Redirect (not render)
            return redirect(self.success_url)
            
        except Status.DoesNotExist:
            messages.error(self.request, "❌ Create 'pending' status in admin")
            return self.form_invalid(form)
        except Exception as e:
            messages.error(self.request, f"❌ Error: {str(e)}")
            return self.form_invalid(form)
        
# AJAX endpoint for dynamic dropdowns
def load_subcategories(request):
    category_id = request.GET.get('category_id')
    subcategories = Sub_Category.objects.filter(category_id=category_id).values(
        'id', 'name'
    )
    return JsonResponse(list(subcategories), safe=False)

def load_session_times(request):
    date_id = request.GET.get('date_id')
    session_times = Session_Time.objects.filter(date_id=date_id).values(
        'id', 'time'
    )
    return JsonResponse(list(session_times), safe=False)

def load_courses(request):
    if not request.user.is_authenticated:
        return redirect('login_user')
    programming_id = request.GET.get('programming')
    # programming_id1 = request.GET.get('programming1')
    # print(programming_id,11111111111111111,programming_id1)
    courses = Sub_Category.objects.filter(category_id=programming_id).order_by('name')
    # courses1 = Session_Time.objects.filter(date_id=programming_id1).order_by('name')
    return render(request, 'courses_dropdown_list_options.html', {'courses': courses})

def load_courses1(request):
    if not request.user.is_authenticated:
        return redirect('login_user')
    programming_id = request.GET.get('programming')
    courses = Session_Time.objects.filter(date_id=programming_id)
    return render(request, 'courses_dropdown_list_options1.html', {'courses': courses})




def view_auction(request, pid):
    """View auction products - for bidders only"""
    
    # Check if user is authenticated
    if not request.user.is_authenticated:
        return redirect('login_user')
    
    # Get current user
    try:
        user = User.objects.get(username=request.user.username)
    except User.DoesNotExist:
        return redirect('login_user')
    
    error = ""
    bidder_data = None
    
    # Try to get Bidder profile (only bidders can participate)
    try:
        bidder_data = Bidder.objects.get(user=user)
        error = "pat"
    except Bidder.DoesNotExist:
        # User is a seller, not a bidder - Show error message INSTEAD of redirect
        messages.error(request, "🔒 Only bidders can participate in auctions!")
        # Continue rendering the page (don't redirect)
        bidder_data = None
    
    # If bidder data exists, check membership
    if bidder_data and bidder_data.membership.fee == "Unpaid":
        return redirect('Member_Payment_mode')
    
    terror = False
    
    # Handle form submission (only if user is a bidder)
    if request.method == "POST":
        if bidder_data is None:
            # Seller trying to participate - show error
            messages.error(request, "🔒 Only bidders can participate in auctions!")
        else:
            try:
                pro1 = Product.objects.get(id=pid)
                auc = Aucted_Product.objects.get(product=pro1)
                # Create participant with Bidder instance
                Participant.objects.create(user=bidder_data, aucted_product=auc)
                terror = True
                messages.success(request, "✅ You have successfully joined the auction!")
            except Product.DoesNotExist:
                messages.error(request, "❌ Product not found")
            except Aucted_Product.DoesNotExist:
                messages.error(request, "❌ Auction not found")
            except Exception as e:
                messages.error(request, f"❌ Error: {str(e)}")
    
    # Get all participants for this bidder (if bidder exists)
    if bidder_data:
        d1 = Participant.objects.filter(user=bidder_data)
        participated_product_ids = [i.aucted_product.product.id for i in d1]
    else:
        participated_product_ids = []
    
    # Get accepted products
    try:
        status = Status.objects.get(status="Accept")
        pro = Product.objects.filter(status=status)
    except Status.DoesNotExist:
        pro = Product.objects.none()
    
    # Get all products
    pro1 = Product.objects.all()
    message1 = ""
    
    if not pro:
        message1 = "No Bidding Products Available"
    
    # Mark participated products
    for i in pro:
        if i.id in participated_product_ids:
            i.temp = 1
            i.save()
        else:
            i.temp = 0
            i.save()
    
    # Check auction status and update temp field
    for i in pro:
        try:
            # Get auction dates
            a = i.session.date.date
            li = a.split('-')
            total_time = (int(li[0]) * 365) + (int(li[1]) * 30) + (int(li[2]))
            
            # Get current time
            d1 = date.today()
            d2 = datetime.now()
            c_time = d2.strftime("%H:%M")
            
            y = d1.year
            m = d1.month
            d = d1.day
            now_total = (int(y) * 365) + (int(m) * 30) + (int(d))
            
            # Update expired participants
            part = Participant.objects.all()
            for l in part:
                try:
                    z = l.aucted_product.product.session.date.date
                    li2 = z.split('-')
                    total_time_part = (int(li2[0]) * 365) + (int(li2[1]) * 30) + (int(li2[2]))
                    
                    if total_time_part < now_total:
                        if l.result is None:
                            r = Result.objects.get(result="notproper")
                            l.result = r
                            l.save()
                except Exception as e:
                    continue
            
            # Determine product status (temp field)
            li2 = i.session.time.split(':')
            li3 = c_time.split(':')
            time1 = (int(li2[0]) * 60) + int(li2[1])
            time2 = (int(li3[0]) * 60) + int(li3[1])
            time3 = time1 + 60
            
            if total_time == now_total:
                if time1 == time2:
                    i.temp = 2
                    i.save()
                elif time2 < time3 and time2 > time1:
                    i.temp = 2
                    i.save()
                elif time2 > time3:
                    i.temp = 3
                    i.save()
            elif total_time < now_total:
                i.temp = 3
                i.save()
        except Exception as e:
            # Skip if there's an error processing this product
            continue
    
    context = {
        'pro': pro1,
        'error': error,
        'terror': terror,
        'message1': message1
    }
    
    return render(request, 'view_auction.html', context)


class SellerProductsView(SellerOnlyMixin, ListView):
    model = Aucted_Product
    template_name = "All_prodcut.html"
    context_object_name = "pro"
    paginate_by = 12
    
    def get_queryset(self):
        seller = self.get_profile()
        return Aucted_Product.objects.filter(
            user=seller
        ).select_related(
            'product', 
            'product__category', 
            'product__session',
            'product__status'
        ).order_by('-id')
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        seller = self.get_profile()
        
        # Total products
        total_products = Aucted_Product.objects.filter(user=seller).count()
        context['total_products'] = total_products
        
        # Active products - GET STATUS OBJECT FIRST
        try:
            active_status = Status.objects.get(status='active')
            active_products = Aucted_Product.objects.filter(
                user=seller,
                product__status=active_status
            ).count()
        except Status.DoesNotExist:
            active_products = 0
        
        context['active_products'] = active_products
        context['error'] = ''
        return context


def product_detail(request,pid):
    if not request.user.is_authenticated:
        return redirect('login_user')
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)
    if data.membership.fee == "Unpaid":
        return redirect('Member_Payment_mode')
    pro = Product.objects.get(id=pid)
    end = pro.session.time.split(':')
    end1=""
    if end[0]== "23":
        end1="00"
    else:
        end1 = str(int(end[0])+1)
    end2 = end1+":"+end[1]
    pro1 = Aucted_Product.objects.get(product=pro)
    d = {'pro':pro,'pro1':pro1,'error':error,'end2':end2}
    return render(request,'product_detail.html',d)

def product_detail2(request,pid):
    if not request.user.is_authenticated:
        return redirect('login_user')
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)

    pro = Product.objects.get(id=pid)
    end = pro.session.time.split(':')
    end1 = ""
    if end[0] == "23":
        end1 = "00"
    else:
        end1 = str(int(end[0]) + 1)
    end2 = end1 + ":" + end[1]
    pro1 = Aucted_Product.objects.get(product=pro)
    d = {'pro':pro,'pro1':pro1,'error':error,'data':data,'end2':end2}
    return render(request,'product_detail2.html',d)

def Bidding_Status(request):
    if not request.user.is_authenticated:
        return redirect('login_user')
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)
    if data.membership.fee == "Unpaid":
        return redirect('Member_Payment_mode')
    pro = Participant.objects.filter(user=data)
    d = {'pro':pro,'error':error}
    return render(request,'bidding_status.html',d)

class SellerBiddingStatusView(SellerOnlyMixin, ListView):

    model = Aucted_Product
    template_name = "bidding_status2.html"  # Your existing template
    context_object_name = "pro"             # Matches your template
    paginate_by = 15                        # Pagination ready
    
    def get_queryset(self):
        """Seller's products + bidding info (optimized)"""
        seller = self.get_profile()  # From SellerOnlyMixin
        
        return Aucted_Product.objects.filter(
            user=seller
        ).select_related(
            'product', 
            'product__category', 
            'product__session',
            'product__status'
        ).prefetch_related(
            'product__participant_set'  # All bids for each product
        ).order_by('-id')
    
    def get_context_data(self, **kwargs):
        """Your template's exact variables"""
        context = super().get_context_data(**kwargs)
        context['error'] = ''  # Matches your original
        return context
def Participated_user(request,pid):
    if not request.user.is_authenticated:
        return redirect('login_user')
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)
    if data.membership.fee == "Unpaid":
        return redirect('Member_Payment_mode')
    auc = Aucted_Product.objects.get(id=pid)
    pro1 =  Participant.objects.filter(aucted_product=auc)
    message1=""
    if not pro1:
        message1 = "No Bidder"
    d = {'part':pro1,'error':error,'message1':message1}
    return render(request,'particpated_user.html',d)

def Payment_mode(request,pid):
    if not request.user.is_authenticated:
        return redirect('login_user')
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)
    if data.membership.fee == "Unpaid":
        return redirect('Member_Payment_mode')

    d = {'error':error,'pid':pid}
    return render(request,'payment_mode.html',d)

def Member_Payment_mode(request):
    if not request.user.is_authenticated:
        return redirect('login_user')
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)

    d = {'error':error,'data':data}
    return render(request,'member_Payment.html',d)

def Google_pay(request,pid):
    if not request.user.is_authenticated:
        return redirect('login_user')
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)
    total = Participant.objects.get(id=pid)
    terror=False
    if request.method=="POST":
        pay = Payment.objects.get(pay="paid")
        total.payment=pay
        total.save()
        terror=True
    d = {'error':error,'total':total,'terror':terror}
    return render(request,'google_pay.html',d)

def Member_Google_pay(request):
    if not request.user.is_authenticated:
        return redirect('login_user')
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)
    terror=False
    if request.method=="POST":
        mem = Member_fee.objects.get(fee="Paid")
        data.membership = mem
        data.save()
        terror=True
    d = {'error':error,'terror':terror}
    return render(request,'member_google_pay.html',d)

def Credit_Card(request,pid):
    if not request.user.is_authenticated:
        return redirect('login_user')
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)
    terror = False
    total = Participant.objects.get(id=pid)
    if request.method=="POST":
        pay = Payment.objects.get(pay="paid")
        total.payment=pay
        total.save()
        terror =True
    d = {'error':error,'total':total,'terror':terror}
    return render(request,'payment2.html',d)

def Member_Credit_Card(request):
    if not request.user.is_authenticated:
        return redirect('login_user')
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)
    terror = False
    if request.method=="POST":
        mem = Member_fee.objects.get(fee="Paid")
        data.membership = mem
        data.save()
        terror =True
    d = {'error':error,'terror':terror}
    return render(request,'member_payment2.html',d)
def view_popup(request):
    if not request.user.is_authenticated:
        return redirect('login_user')
    error=True
    d = {'error':error}
    return render(request,'view_popup.html',d)

def Start_Auction(request,pid):
    if not request.user.is_authenticated:
        return redirect('login_user')
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)
    if data.membership.fee == "Unpaid":
        return redirect('Member_Payment_mode')

    pro4 = Product.objects.get(id=pid)
    end = pro4.session.time.split(':')
    end1 = ""
    if end[0] == "23":
        end1 = "00"
    else:
        end1 = str(int(end[0]) + 1)
    end2 = end1 + ":" + end[1]
    c = Aucted_Product.objects.get(product=pro4)
    pro1=""
    try:
        pro1 = Participant.objects.get(user=data, aucted_product=c)
    except:
        return redirect('view_popup')
    pro1 = Participant.objects.get(user=data, aucted_product=c)
    pro2 = Participant.objects.filter(aucted_product=c).order_by('-new_price')
    if request.method == "POST":
        p = request.POST["price"]
        pro1.new_price = p
        pro1.save()

    a = pro1.aucted_product.product.session.date.date
    li = a.split('-')
    total_time = (int(li[0]) * 365) + (int(li[1]) * 30) + (int(li[2]))
    d1 = datetime.date.today()
    d2 = datetime.datetime.now()
    c_time = d2.strftime("%H:%M")
    y = d1.year
    m = d1.month
    d = d1.day
    now_total = (int(y) * 365) + (int(m) * 30) + (int(d))
    li2 = pro1.aucted_product.product.session.time.split(':')
    li3 = c_time.split(':')
    time1 = (int(li2[0]) * 60) + int(li2[1])
    time2 = (int(li3[0]) * 60) + int(li3[1])
    time3 = time1 + 60
    terror = ""
    if total_time == now_total:
        if time1 == time2 or time2 < time3:
            pro1.aucted_product.product.temp = 2
            pro1.aucted_product.product.save()
        elif time2 > time3:
            pro1.aucted_product.product.temp = 3
            pro1.aucted_product.product.save()
            terror = "expire"
    elif total_time < now_total:
        pro1.aucted_product.product.temp = 3
        pro1.aucted_product.product.save()
        terror = "expire"
    win = Participant.objects.filter(aucted_product=c).order_by('-new_price')
    list1 = []
    for i in win:
        list1.append(i.id)
    win1 = Participant.objects.get(id=list1[0])
    if pro1.aucted_product.product.temp == 3:
        pro1.aucted_product.winner = win1.user.user.username
        pro1.aucted_product.save()
        for i in pro2:
            if i.user.user.username == pro1.aucted_product.winner:
                res = Result.objects.get(result="Winner")
                stat1 = Status.objects.get(status="Done")
                pay2 = Payment.objects.get(pay="pending")
                i.payment = pay2
                i.result = res
                i.aucted_product.product.status = stat1
                i.aucted_product.product.save()
                i.save()
            else:
                res1 = Result.objects.get(result="Defeat")
                pay1 = Payment.objects.get(pay="reject")
                i.payment = pay1
                i.result = res1
                i.save()


    d = {'pro':pro1,'pro2':pro2,'end2':end2,'error':error,'terror':terror}
    return render(request,'start_auction.html',d)

def Change_status(request,pid):
    if not request.user.is_authenticated:
        return redirect('login_user')
    new2 = new()
    count = 0
    if new2:
        count += 1
    data = 0
    user = User.objects.get(username=request.user.username)
    error = ""
    try:
        data = Bidder.objects.get(user=user)
        if data:
            error = "pat"
    except:
        data = Auction_User.objects.get(user=user)
    terror = False
    pro1 = Product.objects.get(id=pid)
    if request.method == "POST":
        stat = request.POST['stat']
        sta = Status.objects.get(status=stat)
        pro1.status=sta
        pro1.save()
        terror=True
    d = {'pro':pro1,'error':error,'terror':terror,'data':data,'count':count,'new2':new2}
    return render(request,'status.html',d)

def winner_announced(request):
    return redirect('result')

