from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.utils import timezone
from django.core.validators import RegexValidator
import uuid


# ─── Custom User Manager ───────────────────────────────────────────────────────

class BuyerManager(BaseUserManager):
    def create_user(self, id_number, full_name, password=None, **extra_fields):
        if not id_number:
            raise ValueError('ID number is required')
        user = self.model(id_number=id_number, full_name=full_name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, id_number, full_name, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(id_number, full_name, password, **extra_fields)


# ─── Buyer (Custom User) ───────────────────────────────────────────────────────

class Buyer(AbstractBaseUser):
    """Kenyan citizen buyer account. Login via National ID."""

    id_number = models.CharField(
        max_length=8,
        unique=True,
        validators=[RegexValidator(r'^\d{7,8}$', 'Enter a valid Kenyan National ID (7–8 digits)')],
        verbose_name='National ID Number'
    )
    full_name = models.CharField(max_length=150, verbose_name='Full Name')
    phone_number = models.CharField(
        max_length=15,
        blank=True,
        validators=[RegexValidator(r'^\+?254\d{9}$|^0\d{9}$', 'Enter a valid Kenyan phone number')]
    )
    email = models.EmailField(blank=True)
    county = models.CharField(max_length=100, blank=True)
    date_registered = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=True)  # Auto-verified on registration
    profile_photo = models.ImageField(upload_to='profiles/', blank=True, null=True)

    # Auction stats
    total_bids_placed = models.PositiveIntegerField(default=0)
    auctions_won = models.PositiveIntegerField(default=0)

    USERNAME_FIELD = 'id_number'
    REQUIRED_FIELDS = ['full_name']

    objects = BuyerManager()

    class Meta:
        verbose_name = 'Buyer'
        verbose_name_plural = 'Buyers'
        db_table = 'buyers'

    def __str__(self):
        return f'{self.full_name} ({self.id_number})'

    def has_perm(self, perm, obj=None):
        return self.is_superuser

    def has_module_perms(self, app_label):
        return self.is_superuser

    @property
    def initials(self):
        parts = self.full_name.split()
        return ''.join(p[0].upper() for p in parts[:2])


# ─── Vehicle Category ─────────────────────────────────────────────────────────

class VehicleCategory(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50, default='🚗')

    class Meta:
        verbose_name_plural = 'Vehicle Categories'
        db_table = 'vehicle_categories'

    def __str__(self):
        return self.name


# ─── Government Agency ────────────────────────────────────────────────────────

class GovernmentAgency(models.Model):
    name = models.CharField(max_length=200)
    abbreviation = models.CharField(max_length=20)
    ministry = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name_plural = 'Government Agencies'
        db_table = 'government_agencies'

    def __str__(self):
        return f'{self.abbreviation} – {self.name}'


# ─── Vehicle ──────────────────────────────────────────────────────────────────

class Vehicle(models.Model):
    CONDITION_CHOICES = [
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('poor', 'Poor'),
        ('salvage', 'Salvage / Parts Only'),
    ]
    TRANSMISSION_CHOICES = [
        ('automatic', 'Automatic'),
        ('manual', 'Manual'),
    ]
    FUEL_CHOICES = [
        ('petrol', 'Petrol'),
        ('diesel', 'Diesel'),
        ('electric', 'Electric'),
        ('hybrid', 'Hybrid'),
    ]
    STATUS_CHOICES = [
        ('upcoming', 'Upcoming'),
        ('active', 'Active'),
        ('sold', 'Sold'),
        ('withdrawn', 'Withdrawn'),
    ]

    lot_number = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    category = models.ForeignKey(VehicleCategory, on_delete=models.SET_NULL, null=True)
    agency = models.ForeignKey(GovernmentAgency, on_delete=models.SET_NULL, null=True)

    # Vehicle details
    make = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.PositiveIntegerField()
    color = models.CharField(max_length=50)
    registration_plate = models.CharField(max_length=20)
    mileage_km = models.PositiveIntegerField()
    engine_cc = models.PositiveIntegerField(default=0)
    transmission = models.CharField(max_length=20, choices=TRANSMISSION_CHOICES, default='manual')
    fuel_type = models.CharField(max_length=20, choices=FUEL_CHOICES, default='petrol')
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='good')
    vin = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    features = models.TextField(blank=True, help_text='Comma-separated list of features')

    # Auction pricing
    reserve_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    minimum_bid = models.DecimalField(max_digits=12, decimal_places=2)
    bid_increment = models.DecimalField(max_digits=10, decimal_places=2, default=5000)
    current_bid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    current_winner = models.ForeignKey(
        Buyer, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='leading_auctions'
    )

    # Timing
    auction_start = models.DateTimeField()
    auction_end = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')

    # Media
    primary_image = models.ImageField(upload_to='vehicles/', blank=True, null=True)
    views_count = models.PositiveIntegerField(default=0)
    watchers_count = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'vehicles'
        ordering = ['auction_end']

    def __str__(self):
        return f'[{self.lot_number}] {self.year} {self.make} {self.model}'

    @property
    def is_active(self):
        now = timezone.now()
        return self.auction_start <= now <= self.auction_end and self.status == 'active'

    @property
    def is_upcoming(self):
        return timezone.now() < self.auction_start

    @property
    def time_remaining(self):
        if self.auction_end > timezone.now():
            return self.auction_end - timezone.now()
        return None

    @property
    def time_remaining_seconds(self):
        tr = self.time_remaining
        return int(tr.total_seconds()) if tr else 0

    @property
    def display_bid(self):
        return self.current_bid if self.current_bid > 0 else self.minimum_bid

    @property
    def bid_count(self):
        return self.bids.count()

    @property
    def features_list(self):
        return [f.strip() for f in self.features.split(',') if f.strip()]

    def get_condition_color(self):
        colors = {
            'excellent': '#22c55e',
            'good': '#3b82f6',
            'fair': '#f59e0b',
            'poor': '#ef4444',
            'salvage': '#6b7280',
        }
        return colors.get(self.condition, '#6b7280')


# ─── Vehicle Image ────────────────────────────────────────────────────────────

class VehicleImage(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='vehicles/gallery/')
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'vehicle_images'
        ordering = ['order']

    def __str__(self):
        return f'Image for {self.vehicle.lot_number}'


# ─── Bid ──────────────────────────────────────────────────────────────────────

class Bid(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('outbid', 'Outbid'),
        ('won', 'Won'),
        ('cancelled', 'Cancelled'),
    ]

    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='bids')
    bidder = models.ForeignKey(Buyer, on_delete=models.CASCADE, related_name='bids')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    placed_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    auto_bid_limit = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    class Meta:
        db_table = 'bids'
        ordering = ['-placed_at']

    def __str__(self):
        return f'KES {self.amount:,.0f} by {self.bidder.full_name} on {self.vehicle}'


# ─── Watchlist ────────────────────────────────────────────────────────────────

class Watchlist(models.Model):
    buyer = models.ForeignKey(Buyer, on_delete=models.CASCADE, related_name='watchlist')
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='watchers')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'watchlist'
        unique_together = ['buyer', 'vehicle']

    def __str__(self):
        return f'{self.buyer.full_name} watching {self.vehicle}'


# ─── Notification ─────────────────────────────────────────────────────────────

class Notification(models.Model):
    TYPE_CHOICES = [
        ('outbid', 'You Were Outbid'),
        ('won', 'Auction Won'),
        ('ending_soon', 'Auction Ending Soon'),
        ('new_listing', 'New Listing'),
        ('bid_confirmed', 'Bid Confirmed'),
    ]

    buyer = models.ForeignKey(Buyer, on_delete=models.CASCADE, related_name='notifications')
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, null=True, blank=True)
    notification_type = models.CharField(max_length=30, choices=TYPE_CHOICES)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.notification_type} for {self.buyer.full_name}'


# ─── AuctionResult ────────────────────────────────────────────────────────────

class AuctionResult(models.Model):
    PAYMENT_STATUS = [
        ('pending', 'Pending Payment'),
        ('paid', 'Paid'),
        ('defaulted', 'Defaulted'),
        ('refunded', 'Refunded'),
    ]

    vehicle = models.OneToOneField(Vehicle, on_delete=models.CASCADE, related_name='result')
    winner = models.ForeignKey(Buyer, on_delete=models.SET_NULL, null=True, related_name='won_auctions')
    winning_bid = models.DecimalField(max_digits=12, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    payment_deadline = models.DateTimeField(null=True, blank=True)
    payment_date = models.DateTimeField(null=True, blank=True)
    transfer_completed = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'auction_results'

    def __str__(self):
        return f'{self.vehicle} won by {self.winner} at KES {self.winning_bid:,.0f}'
