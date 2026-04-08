from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # Main
    path('', views.home_view, name='home'),
    path('vehicles/', views.vehicle_list_view, name='vehicle_list'),
    path('vehicles/<str:lot_number>/', views.vehicle_detail_view, name='vehicle_detail'),

    # Bidding
    path('vehicles/<str:lot_number>/bid/', views.place_bid_view, name='place_bid'),
    path('vehicles/<str:lot_number>/watch/', views.toggle_watchlist_view, name='toggle_watchlist'),

    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # API
    path('api/vehicles/<str:lot_number>/status/', views.auction_status_api, name='auction_status_api'),
    path('api/notifications/', views.notifications_api, name='notifications_api'),
]
