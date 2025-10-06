from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from .models import Product, CartItem
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
import requests
from django.views.decorators.csrf import csrf_exempt

# -------------------------
# Home Page
# -------------------------
def home(request):
    categories = [
        {"name": "Earrings", "image": "/media/products/E4.png", "slug": "earrings"},
        {"name": "Bracelets", "image": "/media/products/B3.png", "slug": "bracelets"},
        {"name": "Rings", "image": "/media/products/R4.png", "slug": "rings"},
        {"name": "Necklaces", "image": "/media/products/N3.png", "slug": "necklaces"},
    ]
    products = Product.objects.all()
    return render(request, 'store/home.html', {
        'categories': categories,
        'products': products
    })

# -------------------------
# Category Page
# -------------------------
def category_detail(request, category_slug):
    category_name = category_slug.replace('-', ' ').title()
    products = Product.objects.filter(category__iexact=category_name)

    sort = request.GET.get('sort', '')
    if sort == 'name_asc':
        products = products.order_by('name')
    elif sort == 'name_desc':
        products = products.order_by('-name')
    elif sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')

    return render(request, 'store/category.html', {
        'products': products,
        'category_name': category_name,
        'sort': sort
    })

# -------------------------
# Product Detail
# -------------------------
def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    ring_sizes = [4, 5, 6, 7, 8, 9, 10, 11, 12]

    return render(request, 'store/product_detail.html', {
        'product': product,
        'ring_sizes': ring_sizes
    })

# -------------------------
# Search
# -------------------------
def search(request):
    query = request.GET.get('q', '').strip()
    results = Product.objects.filter(name__icontains=query) if query else []
    return render(request, 'store/search_results.html', {
        'results': results,
        'query': query
    })

# -------------------------
# Cart Utils
# -------------------------
def get_cart_items(request):
    if request.user.is_authenticated:
        items = CartItem.objects.filter(user=request.user)
        cart_list = []
        total_price = 0
        for item in items:
            total = item.quantity * item.product.price
            total_price += total
            cart_list.append({
                'id': item.product.id,
                'name': item.product.name,
                'price': float(item.product.price),
                'quantity': item.quantity,
                'total': total,
                'size': item.size,
                'image_url': item.product.image.url if item.product.image else '/media/default.png'
            })
        return cart_list, total_price
    else:
        cart_items = request.session.get('cart', [])
        total_price = 0
        for item in cart_items:
            item['total'] = float(item['price']) * int(item['quantity'])
            total_price += item['total']
        return cart_items, total_price

# -------------------------
# Cart View
# -------------------------
def cart_view(request):
    cart_items, total_price = get_cart_items(request)
    return render(request, 'store/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })

# -------------------------
# Add to Cart
# -------------------------
def add_to_cart(request):
    if request.method == 'POST':
        product_id = request.POST.get('productId')
        quantity = int(request.POST.get('quantity', 1))
        size = request.POST.get('size', '')
        product = get_object_or_404(Product, id=product_id)

        if request.user.is_authenticated:
            cart_item, created = CartItem.objects.get_or_create(
                user=request.user,
                product=product,
                size=size
            )
            if created:
                cart_item.quantity = quantity  # Set to the specified quantity when newly created
            else:
                cart_item.quantity += quantity  # Increment existing quantity
            cart_item.save()
            cart_count = CartItem.objects.filter(user=request.user).count()
        else:
            cart = request.session.get('cart', [])
            item_found = False
            for item in cart:
                if item['id'] == product.id and item.get('size') == size:
                    item['quantity'] += quantity  # Update quantity for guest user
                    item_found = True
                    break
            if not item_found:
                cart.append({
                    'id': product.id,
                    'name': product.name,
                    'price': float(product.price),
                    'quantity': quantity,
                    'size': size,
                    'image_url': product.image.url if product.image else '/media/default.png'
                })
            request.session['cart'] = cart
            request.session.modified = True
            cart_count = sum(i['quantity'] for i in cart)

        return JsonResponse({'success': True, 'cartCount': cart_count})

    return JsonResponse({'success': False, 'error': 'Invalid request method'})

# -------------------------
# Update Cart
# -------------------------
def update_cart(request):
    if request.method == 'POST':
        product_id = request.POST.get('productId')
        size = request.POST.get('size', '')
        quantity = int(request.POST.get('quantity', 1))
        product = get_object_or_404(Product, id=product_id)

        if request.user.is_authenticated:
            try:
                cart_item = CartItem.objects.get(user=request.user, product=product, size=size)
                cart_item.quantity = quantity
                cart_item.save()
                return JsonResponse({'success': True})
            except CartItem.DoesNotExist:
                return JsonResponse({'success': False, 'error': 'Item not found in cart'})
        else:
            cart = request.session.get('cart', [])
            item_found = False
            for item in cart:
                if item['id'] == product.id and item.get('size') == size:
                    item['quantity'] = quantity  # Update quantity for guest user
                    item_found = True
                    break
            if not item_found:
                return JsonResponse({'success': False, 'error': 'Item not found in cart'})
            
            request.session['cart'] = cart
            request.session.modified = True
            return JsonResponse({'success': True})

    return JsonResponse({'success': False, 'error': 'Invalid request method'})

# -------------------------
# Remove from Cart
# -------------------------
def remove_from_cart(request):
    if request.method == 'POST':
        product_id = request.POST.get('productId')
        size = request.POST.get('size', '')
        product = get_object_or_404(Product, id=product_id)

        if request.user.is_authenticated:
            CartItem.objects.filter(user=request.user, product=product, size=size).delete()
        else:
            cart = request.session.get('cart', [])
            cart = [item for item in cart if not (item['id'] == product.id and item.get('size') == size)]
            request.session['cart'] = cart
            request.session.modified = True

        return JsonResponse({'success': True})

    return JsonResponse({'success': False, 'error': 'Invalid request method'})

# -------------------------
# Checkout Page (unchanged)
# -------------------------
# Example: your checkout page
def checkout(request):
    cart = request.session.get('cart', [])  # your cart logic
    total = sum(item['price'] * item['quantity'] for item in cart)
    return render(request, 'store/checkout.html', {
        'cart_items': cart,
        'total_price': total
    })

def process_order(request):
    if request.method == "POST":
        # Customer info
        customer_data = {
            "full_name": request.POST.get("fullName"),
            "email": request.POST.get("email"),
            "phone": request.POST.get("phone"),
            "address": request.POST.get("address"),
            "city": request.POST.get("city"),
            "province": request.POST.get("province"),
            "zip": request.POST.get("zip"),
            "payment_method": request.POST.get("paymentMethod")
        }

        # Cart items
        cart = request.session.get('cart', [])
        items_payload = [{"id": item['id'], "quantity": item['quantity']} for item in cart]
        payload = {"items": items_payload, "customer": customer_data}

        # POST request sa FastAPI
        try:
            res = requests.post("http://127.0.0.1:8001/orders", json=payload)
            res.raise_for_status()
        except requests.exceptions.RequestException as e:
            messages.error(request, f"Order failed: {e}")
            return redirect('checkout')

        # Clear cart
        request.session['cart'] = []

        return render(request, 'store/checkout.html', {
            'cart_items': [],
            'total_price': 0,
            'success': True
        })

    return redirect('checkout')

# -------------------------
# Login / Register
# -------------------------
def login_register_view(request):
    if request.method == "POST":
        if "username" in request.POST and "password" in request.POST and "email" not in request.POST:
            username = request.POST.get("username")
            password = request.POST.get("password")
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                # Merge session cart into DB cart
                session_cart = request.session.get('cart', [])
                for item in session_cart:
                    product = get_object_or_404(Product, id=item['id'])
                    cart_item, created = CartItem.objects.get_or_create(
                        user=user,
                        product=product,
                        size=item.get('size', '')
                    )
                    if created:
                        cart_item.quantity = item['quantity']  # Set to session quantity for new items
                    else:
                        cart_item.quantity += item['quantity']  # Increment existing quantity
                    cart_item.save()
                request.session['cart'] = []
                return redirect('home')
            else:
                messages.error(request, "Invalid username or password")
        else:
            # Registration code (unchanged)
            username = request.POST.get('username')
            email = request.POST.get('email')
            password1 = request.POST.get('password1')
            password2 = request.POST.get('password2')

            if password1 != password2:
                messages.error(request, "Passwords do not match.")
                return redirect('login')

            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already taken.")
                return redirect('login')

            if User.objects.filter(email=email).exists():
                messages.error(request, "Email already in use.")
                return redirect('login')

            user = User.objects.create_user(username=username, email=email, password=password1)
            user.save()
            messages.success(request, "Account created successfully. You can now login.")
            return redirect('login')

    return render(request, "store/login.html")

# -------------------------
# Logout
# -------------------------
def logout_page(request):
    return render(request, 'store/logout.html')

def logout_user(request):
    logout(request)
    request.session.flush()
    return redirect('login')

# -------------------------
# Category Shortcuts
# -------------------------
def bracelets(request):
    return category_detail(request, 'bracelets')

def earrings(request):
    return category_detail(request, 'earrings')

def rings(request):
    return category_detail(request, 'rings')

def necklaces(request):
    return category_detail(request, 'necklaces')