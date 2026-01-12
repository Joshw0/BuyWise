from django.shortcuts import render,HttpResponse,redirect
from django.contrib import messages
from django.shortcuts import render, redirect
import datetime 
from .import models
from .models import PriceAlert, User
from .models import PriceHistory
from .models import SearchHistory
import re
import requests, urllib.parse
from bs4 import BeautifulSoup
import urllib.parse
# from selenium import webdriver
# from selenium.webdriver.chrome.options import Options
import time
# Create your views here.
def index(request):
    return render(request, 'index.html')


def logout(request):
    request.session.flush()
    return redirect('index')




def register(request):
    if request.method=='POST':
        name=request.POST.get("name")
        dob=request.POST.get("date")
        username=request.POST.get("username")
        email=request.POST.get("email")
        password=request.POST.get("password")
        profile=request.POST.get("profile_picture")
        gender=request.POST.get("gender")

        if models.User.objects.filter(email=email).exists():
            return HttpResponse("email already exist")
        else:
            user=models.User(name=name,dob=dob,username=username,email=email,password=password,profile=profile,gender=gender)
            user.save()
            return redirect('login')
    else:
        return render(request,'register.html')
    


def login(request):
    if request.method=='POST':
        email=request.POST.get("email")
        password=request.POST.get("password")
        try:
            user=models.User.objects.get(email=email)
            if user.password==password:
                request.session['email']=email
                return redirect('front')
            else:
                return HttpResponse("password incorrect")
        except models.User.DoesNotExist:
            return HttpResponse("User not found")
    else:
        return render(request,'login.html')



def reset(request):
    if request.method=='POST':
        email=request.POST.get("email")
        new_password=request.POST.get("new_password")
        try:
            user=models.User.objects.get(email=email)
            user.password=new_password
            user.save()
            return redirect('login')
        except models.User.DoesNotExist:
            return HttpResponse("User not found")
    else:
        return render(request, 'reset.html')



def front(request):
    return render(request, 'front.html')


def profile(request):
    if 'email' not in request.session:
        return redirect('login')
    email = request.session['email']

    try:
        user = models.User.objects.get(email=email)
        return render(request, 'profile.html', {"user": user})
    except models.User.DoesNotExist:
        return HttpResponse("<script>alert('User Not Found');window.location.href='/login/';</script>")
    


def editprofile(request):
    if 'email' not in request.session:
        return redirect('login')
    email = request.session['email']

    user = models.User.objects.get(email=email)

    if request.method == "POST":
        user.name = request.POST.get("name")
        user.dob = request.POST.get("date")
        user.username = request.POST.get("username")
        user.email = request.POST.get("email")
        user.password = request.POST.get("password")
        user.gender = request.POST.get("gender")
        if 'image' in request.FILES:
            user.profile = request.FILES.get('image')
        user.save()

        return HttpResponse("<script>alert('Profile updated successfully!');window.location.href='/profile/';</script>")
    return render(request, 'editprofile.html', {"client": user})





def adminlogin(request):
    if request.method == 'POST':
        email = request.POST.get("email")
        password = request.POST.get("password")
        
        admin_email = "admin@gmail.com"
        admin_password = "admin"

        if admin_email == email and admin_password == password:
            request.session['admin_logged_in'] = True
            return redirect('adminhome')

        return HttpResponse("<script>alert('Invalid credentials');window.location.href='/adminlogin/';</script>")
    
    return render(request, 'adminlogin.html')


def adminhome(request):
    if not request.session.get('admin_logged_in'):
        return redirect('adminlogin')
    return render(request, 'adminhome.html')


def userlist(request):
    if not request.session.get('admin_logged_in'):
        return redirect('adminlogin')
    
    users = models.User.objects.all()
    total_users = users.count()
    
    # Debug: Print user data to console
    for user in users:
        print(f"User: {user.username}, Gender: {user.gender}")
    
    context = {
        'users': users,
        'total_users': total_users,
    }
    return render(request, 'userlist.html', context)

def delete_user(request,id):
    usersdelete=models.User.objects.get(id=id)
    usersdelete.delete()
    return redirect('adminhome')





from django.core.mail import send_mail
from django.conf import settings




def get_current_price(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept-Language": "en-IN,en;q=0.9"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        
        price_text = None
        
        # ================= AMAZON =================
        if "amazon" in url:
            # Try multiple selectors
            selectors = [
                "span.a-price-whole",
                "span.a-offscreen",
                "span#priceblock_dealprice",
                "span#priceblock_ourprice"
            ]
            for selector in selectors:
                price_tag = soup.select_one(selector)
                if price_tag:
                    price_text = price_tag.get_text()
                    break
        
        # ================= FLIPKART =================
        elif "flipkart" in url:
            # Try multiple selectors
            selectors = [
                "div._30jeq3",
                "div._25b18c",
                "div._16Jk6d"
            ]
            for selector in selectors:
                price_tag = soup.select_one(selector)
                if price_tag:
                    price_text = price_tag.get_text()
                    break
        
        if not price_text:
            print(f"❌ No price found for: {url}")
            return None
        
        # CLEAN PRICE (₹28,999 → 28999)
        price = int(re.sub(r"[^\d]", "", price_text))
        print(f"✅ Price found: ₹{price} for {url}")
        return price
        
    except Exception as e:
        print(f"❌ Price fetch error for {url}: {e}")
        return None

def manage_alerts(request):
    if 'email' not in request.session:
        return redirect('login')
    
    user = User.objects.get(email=request.session['email'])
    
    # ✅ GET ACTIVE ALERTS
    alerts = PriceAlert.objects.filter(user=user, alert_active=True)
    
    # ✅ UPDATE CURRENT PRICES
    for alert in alerts:
        current_price = get_current_price(alert.product_url)
        if current_price is not None:
            alert.current_price = current_price
            alert.save(update_fields=["current_price"])
            
            # CHECK IF TARGET REACHED
            if (current_price <= int(alert.target_price) and not alert.email_sent):
                send_mail(
                    subject="🎉 Price Alert Triggered",
                    message=(
                        f"Product: {alert.product_name}\n"
                        f"Current Price: ₹{current_price}\n"
                        f"Target Price: ₹{int(alert.target_price)}\n\n"
                        f"Target price achieved. Buy now!"
                    ),
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=[user.email],
                    fail_silently=True,
                )
                alert.email_sent = True
                alert.alert_active = False
                alert.save(update_fields=["email_sent", "alert_active"])
    
    # ✅ REFRESH ALERTS FROM DB (after all updates)
    alerts = PriceAlert.objects.filter(user=user, alert_active=True)
    
    # HANDLE POST REQUEST
    if request.method == "POST":
        product_name = request.POST.get("product_name")
        target_price = request.POST.get("target_price")
        product_url = request.POST.get("product_url")
        
        if product_name and target_price and product_url:
            PriceAlert.objects.create(
                user=user,
                product_name=product_name,
                target_price=float(target_price),
                product_url=product_url
            )
            return redirect("manage_alerts")
        
        return render(request, "manage_alerts.html", {
            "alerts": alerts,
            "error": "Please fill all fields correctly"
        })
    
    return render(request, "manage_alerts.html", {"alerts": alerts})



def delete_alert(request, alert_id):
    if 'email' not in request.session:
        return redirect('login')

    user = User.objects.get(email=request.session['email'])
    PriceAlert.objects.filter(id=alert_id, user=user).delete()

    return redirect("manage_alerts")




def clean_price(price_text):
    if not price_text:
        return None

    # Remove currency symbols & spaces
    price_text = price_text.replace("₹", "").replace(",", "").strip()

    # Extract number with optional decimals
    match = re.search(r"\d+(\.\d+)?", price_text)
    if match:
        return float(match.group())
    return None

def save_price_history(product_name, current_price):
    last = PriceHistory.objects.filter(
        product_name=product_name
    ).order_by("-date").first()

    if last:
        if last.new_price != current_price:
            PriceHistory.objects.create(    
                product_name=product_name,
                old_price=last.new_price,
                new_price=current_price
            )
    else:
        PriceHistory.objects.create(
            product_name=product_name,
            old_price=current_price,
            new_price=current_price
        )


from django.utils import timezone
from datetime import timedelta
from django.db.models import Min, Avg

# def price_history(request):
#     history = None
#     lowest_price = None
#     average_price = None
#     offer_detected = False
#     upcoming_offer = None
#     product_name = None

#     # DELETE HISTORY
#     if request.method == "POST" and "delete_history" in request.POST:
#         product_name = request.POST.get("product_name")
#         PriceHistory.objects.filter(product_name=product_name).delete()
#         return redirect("price_history")

#     # TRACK PRODUCT
#     if request.method == "POST" and "product_url" in request.POST:
#         product_url = request.POST.get("product_url")
#         product = fetch_product_details(product_url)

#         if product and product["price"] != "Price Not Available":
#             price_value = clean_price(product["price"])
#             product_name = product["name"]
#             save_price_history(product_name, price_value)

#     # FETCH HISTORY (last 2 months)
#     if product_name:
#         two_months_ago = timezone.now() - timedelta(days=60)
#         history = PriceHistory.objects.filter(
#             product_name=product_name,
#             date__gte=two_months_ago
#         ).order_by("-date")

#         # Add formatted_date attribute to each item
#         for item in history:
#             item.formatted_date = item.date.strftime("%d %b %Y, %H:%M")

#         if history.exists():
#             lowest_price = history.aggregate(Min("new_price"))["new_price__min"]
#             average_price = history.aggregate(Avg("new_price"))["new_price__avg"]

#             if history.count() >= 2 and history[0].new_price < history[0].old_price:
#                 offer_detected = True

#             if average_price:
#                 if history[0].new_price > average_price:
#                     upcoming_offer = "High chance of price drop in next sale"
#                 else:
#                     upcoming_offer = "Already near lowest price"

#     context = {
#         "history": history,
#         "lowest_price": int(lowest_price) if lowest_price else None,
#         "average_price": int(average_price) if average_price else None,
#         "offer_detected": offer_detected,
#         "upcoming_offer": upcoming_offer,
#         "product_name": product_name,
#     }

#     return render(request, "price_history.html", context)



def search_product(request):
    if request.method == "POST":
        query = request.POST.get("search")

        # Save search history
        if "email" in request.session:
            SearchHistory.objects.create(
                user_email=request.session["email"],
                search_text=query
            )

        # Continue your search logic...
        return render(request, "results.html", {"query": query})
    
    
def search_history(request):
    if 'email' not in request.session:
        return redirect('login')

    email = request.session['email']
    history = SearchHistory.objects.filter(user_email=email).order_by('-date')

    return render(request, "search_history.html", {"history": history})   

def delete_history(request, id):
    if 'email' not in request.session:
        return redirect('login')

    SearchHistory.objects.filter(id=id).delete()
    return redirect('search_history')

def clear_history(request):
    if 'email' not in request.session:
        return redirect('login')

    email = request.session['email']
    SearchHistory.objects.filter(user_email=email).delete()
    return redirect('search_history')





from django.shortcuts import render, redirect
from .scraper.amazon import fetch_amazon_product
from .scraper.flipkart import fetch_flipkart_product
from .scraper.myndra import fetch_myntra_product
from .scraper.meesho import fetch_meesho_product
from .scraper.jiomart import fetch_jiomart_product
from .scraper.search import search_products
from .utils.keywords import extract_keywords

def analyze_product(request):
    if request.method != "POST":
        return redirect("front")

    url = request.POST.get("url", "").strip()

    # ---------------- Fetch product details ----------------
    product = None
    if "amazon" in url:
        product = fetch_amazon_product(url)
    elif "flipkart" in url:
        product = fetch_flipkart_product(url)
    elif "myntra" in url:
        product = fetch_myntra_product(url)
    elif "meesho" in url:
        product = fetch_meesho_product(url)
    elif "jiomart" in url:
        product = fetch_jiomart_product(url)
    else:
        return render(request, "product_result.html", {"error": "Supported sites: Amazon, Flipkart, Myntra, Meesho, JioMart"})

    # ---------------- Extract keywords for search ----------------
    keywords = extract_keywords(product["name"]) if product.get("name") else [product["name"]]

    # ---------------- Search similar products ----------------
    sites = ["Amazon", "Flipkart", "Myntra", "Meesho", "JioMart"]
    similar_products = []

    for s in sites:
        # Skip the current site (no need to search itself)
        if s.lower() == product["site"].lower():
            continue
        similar_products.extend(search_products(s, keywords, max_results=3))

    # ---------------- Render result ----------------
    context = {
        "product": product,
        "similar_products": similar_products
    }

    return render(request, "product_result.html", context)




# footer
def privacy_policy(request):
    return render(request, 'privacy.html')

def terms_service(request):
    return render(request, 'terms.html')

def contact_us(request):
    return render(request, 'contact.html')

def help_center(request):
    return render(request, 'help.html')

def features(request):
    return render(request, "features.html")