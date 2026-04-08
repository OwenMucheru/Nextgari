from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    Buyer, Vehicle, VehicleCategory, GovernmentAgency,
    VehicleImage, Bid, Watchlist, Notification, AuctionResult
)


@admin.register(Buyer)
class BuyerAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'id_number', 'phone_number', 'county', 'date_registered', 'is_active']
    list_filter = ['is_active', 'county', 'date_registered']
    search_fields = ['full_name', 'id_number', 'phone_number', 'email']
    readonly_fields = ['date_registered', 'total_bids_placed', 'auctions_won']
    fieldsets = (
        ('Personal Info', {'fields': ('full_name', 'id_number', 'phone_number', 'email', 'county')}),
        ('Account', {'fields': ('password', 'is_active', 'is_staff', 'is_superuser', 'is_verified')}),
        ('Stats', {'fields': ('total_bids_placed', 'auctions_won', 'date_registered')}),
    )


class VehicleImageInline(admin.TabularInline):
    model = VehicleImage
    extra = 3


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ['lot_number', 'title', 'make', 'model', 'year', 'status', 'minimum_bid', 'current_bid', 'auction_end']
    list_filter = ['status', 'condition', 'fuel_type', 'category', 'agency']
    search_fields = ['lot_number', 'title', 'make', 'model', 'registration_plate']
    readonly_fields = ['views_count', 'created_at', 'updated_at']
    inlines = [VehicleImageInline]
    fieldsets = (
        ('Lot Info', {'fields': ('lot_number', 'title', 'category', 'agency', 'status')}),
        ('Vehicle Details', {'fields': ('make', 'model', 'year', 'color', 'registration_plate', 'mileage_km', 'engine_cc', 'transmission', 'fuel_type', 'condition', 'vin', 'description', 'features')}),
        ('Auction Pricing', {'fields': ('minimum_bid', 'reserve_price', 'bid_increment', 'current_bid', 'current_winner')}),
        ('Timing', {'fields': ('auction_start', 'auction_end')}),
        ('Media', {'fields': ('primary_image',)}),
        ('Stats', {'fields': ('views_count', 'watchers_count', 'created_at', 'updated_at')}),
    )


@admin.register(VehicleCategory)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'icon']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(GovernmentAgency)
class AgencyAdmin(admin.ModelAdmin):
    list_display = ['abbreviation', 'name', 'ministry']


@admin.register(Bid)
class BidAdmin(admin.ModelAdmin):
    list_display = ['vehicle', 'bidder', 'amount', 'status', 'placed_at']
    list_filter = ['status', 'placed_at']
    search_fields = ['vehicle__lot_number', 'bidder__full_name']
    readonly_fields = ['placed_at']


@admin.register(AuctionResult)
class AuctionResultAdmin(admin.ModelAdmin):
    list_display = ['vehicle', 'winner', 'winning_bid', 'payment_status', 'transfer_completed']
    list_filter = ['payment_status', 'transfer_completed']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['buyer', 'notification_type', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read']


admin.site.site_header = 'NextGari — Admin Portal'
admin.site.site_title = 'NextGari'
admin.site.index_title = 'Government Vehicle Auction Management'
