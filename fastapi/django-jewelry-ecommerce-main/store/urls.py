from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('search/', views.search, name='search'),
    path('category/<slug:category_slug>/', views.category_detail, name='category_detail'),

    # Category shortcuts
    path('bracelets/', views.bracelets, name='bracelets'),
    path('earrings/', views.earrings, name='earrings'),
    path('rings/', views.rings, name='rings'),
    path('necklaces/', views.necklaces, name='necklaces'),

    path('product/<int:id>/', views.product_detail, name='product_detail'),

    # Cart
    path('cart/', views.cart_view, name='cart'),
    path('add_to_cart/', views.add_to_cart, name='add_to_cart'),
    path('update_cart/', views.update_cart, name='update_cart'), 
    path('remove_from_cart/', views.remove_from_cart, name='remove_from_cart'),

    path('checkout/', views.checkout, name='checkout'),
    path('process_order/', views.process_order, name='process_order'),
    

# Auth
path("login/", views.login_register_view, name="login"),
path("register/", views.login_register_view, name="register"),


    # Show confirmation page first
    path('logout/', views.logout_page, name='logout_page'),

    # Actually log out after confirmation
    path('logout/confirm/', views.logout_user, name='logout'),



]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
