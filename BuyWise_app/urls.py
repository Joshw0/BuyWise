from django.urls import path
from django.conf import settings 
from django.conf.urls.static import static
from .import views
urlpatterns=[
    path('', views.index, name='index'),
    path('index/', views.index, name='index'),
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('reset/', views.reset, name='reset'),
    path('profile/', views.profile, name='profile'),
    path('front/', views.front, name='front'),
    path('editprofile/', views.editprofile, name='editprofile'),
    path('adminlogin/',views.adminlogin, name='adminlogin'),
    path('adminhome/', views.adminhome, name='adminhome'),
    path('userlist/', views.userlist, name='userlist'),
    path('delete-user/<int:id>/', views.delete_user, name='delete_user'),
    path('logout/', views.logout, name='logout'),

    path('price-alerts/', views.manage_alerts, name='manage_alerts'),

    path('delete-alert/<int:alert_id>/', views.delete_alert, name='delete_alert'),
    # path("price-history/", views.price_history, name="price_history"),
    path("search-history/", views.search_history, name="search_history"),
    path("analyze-product/", views.analyze_product, name="analyze_product"),

    path("delete-history/<int:id>/", views.delete_history, name="delete_history"),
    path("clear-history/", views.clear_history, name="clear_history"),
    
    path('privacy/', views.privacy_policy, name='privacy'),
    path('terms/', views.terms_service, name='terms'),
    path('contact/', views.contact_us, name='contact'),
    path('help/', views.help_center, name='help'),
    path("features/", views.features, name="features"),







]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)