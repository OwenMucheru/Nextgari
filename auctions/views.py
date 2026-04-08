from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Q, Count, Max
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from decimal import Decimal
import json

from .models import (
    Buyer, Vehicle, VehicleCategory, GovernmentAgency,
    Bid, Watchlist, Notification, AuctionResult, VehicleImage
)
from .forms import BuyerRegistrationForm, LoginForm, BidForm


# ─── Authentication ───────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        id_number = form.cleaned_data['id_number']
        password = form.cleaned_data['password']
        user = authenticate(request, username=id_number, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Karibu, {user.full_name}!')
            return redirect(request.GET.get('next', 'home'))
        else:
            messages.error(request, 'Invalid National ID or password. Please try again.')

    return render(request, 'auctions/login.html', {'form': form})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = BuyerRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f'Account created successfully! Karibu NextGari, {user.full_name}!')
        return redirect('home')

    return render(request, 'auctions/register.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out. Kwa heri!')
    return redirect('login')


# ─── Main Pages ───────────────────────────────────────────────────────────────

@login_required
def home_view(request):
    now = timezone.now()
    active_vehicles = Vehicle.objects.filter(
        status='active', auction_end__gt=now
    ).select_related('category', 'agency', 'current_winner').order_by('auction_end')[:8]

    ending_soon = Vehicle.objects.filter(
        status='active',
        auction_end__gt=now,
        auction_end__lte=now + timezone.timedelta(hours=24)
    ).order_by('auction_end')[:4]

    upcoming = Vehicle.objects.filter(
        status='upcoming', auction_start__gt=now
    ).order_by('auction_start')[:4]

    categories = VehicleCategory.objects.annotate(
        vehicle_count=Count('vehicle')
    ).filter(vehicle_count__gt=0)

    stats = {
        'active_auctions': Vehicle.objects.filter(status='active', auction_end__gt=now).count(),
        'total_vehicles': Vehicle.objects.exclude(status='withdrawn').count(),
        'registered_buyers': Buyer.objects.filter(is_active=True).count(),
        'completed_auctions': AuctionResult.objects.count(),
    }

    notifications = []
    if request.user.is_authenticated:
        notifications = Notification.objects.filter(
            buyer=request.user, is_read=False
        )[:5]

    return render(request, 'auctions/home.html', {
        'active_vehicles': active_vehicles,
        'ending_soon': ending_soon,
        'upcoming': upcoming,
        'categories': categories,
        'stats': stats,
        'notifications': notifications,
    })


@login_required
def vehicle_list_view(request):
    now = timezone.now()
    vehicles = Vehicle.objects.select_related('category', 'agency', 'current_winner')

    # Filters
    status = request.GET.get('status', 'active')
    category_id = request.GET.get('category')
    search = request.GET.get('q')
    sort = request.GET.get('sort', 'ending_soon')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    condition = request.GET.get('condition')
    fuel = request.GET.get('fuel')

    if status == 'active':
        vehicles = vehicles.filter(status='active', auction_end__gt=now)
    elif status == 'upcoming':
        vehicles = vehicles.filter(status='upcoming')
    elif status == 'completed':
        vehicles = vehicles.filter(status='sold')
    else:
        vehicles = vehicles.exclude(status='withdrawn')

    if category_id:
        vehicles = vehicles.filter(category_id=category_id)

    if search:
        vehicles = vehicles.filter(
            Q(title__icontains=search) |
            Q(make__icontains=search) |
            Q(model__icontains=search) |
            Q(lot_number__icontains=search) |
            Q(registration_plate__icontains=search)
        )

    if min_price:
        vehicles = vehicles.filter(minimum_bid__gte=min_price)
    if max_price:
        vehicles = vehicles.filter(minimum_bid__lte=max_price)
    if condition:
        vehicles = vehicles.filter(condition=condition)
    if fuel:
        vehicles = vehicles.filter(fuel_type=fuel)

    sort_map = {
        'ending_soon': 'auction_end',
        'price_low': 'minimum_bid',
        'price_high': '-minimum_bid',
        'newest': '-created_at',
        'most_bids': '-bid_count',
    }
    vehicles = vehicles.order_by(sort_map.get(sort, 'auction_end'))

    paginator = Paginator(vehicles, 12)
    page = paginator.get_page(request.GET.get('page'))

    categories = VehicleCategory.objects.all()

    return render(request, 'auctions/vehicle_list.html', {
        'page_obj': page,
        'categories': categories,
        'current_status': status,
        'current_category': category_id,
        'current_sort': sort,
        'search_query': search,
    })


@login_required
def vehicle_detail_view(request, lot_number):
    vehicle = get_object_or_404(Vehicle, lot_number=lot_number)
    vehicle.views_count += 1
    vehicle.save(update_fields=['views_count'])

    recent_bids = vehicle.bids.select_related('bidder').order_by('-placed_at')[:10]
    gallery = vehicle.images.all()
    is_watching = False
    user_bid = None

    if request.user.is_authenticated:
        is_watching = Watchlist.objects.filter(
            buyer=request.user, vehicle=vehicle
        ).exists()
        user_bid = vehicle.bids.filter(bidder=request.user).order_by('-placed_at').first()

    min_next_bid = (vehicle.current_bid or vehicle.minimum_bid) + vehicle.bid_increment
    if vehicle.current_bid == 0:
        min_next_bid = vehicle.minimum_bid

    related = Vehicle.objects.filter(
        category=vehicle.category, status='active'
    ).exclude(pk=vehicle.pk)[:4]

    return render(request, 'auctions/vehicle_detail.html', {
        'vehicle': vehicle,
        'recent_bids': recent_bids,
        'gallery': gallery,
        'is_watching': is_watching,
        'user_bid': user_bid,
        'min_next_bid': min_next_bid,
        'related_vehicles': related,
    })


# ─── Bidding ──────────────────────────────────────────────────────────────────

@login_required
@require_POST
def place_bid_view(request, lot_number):
    vehicle = get_object_or_404(Vehicle, lot_number=lot_number)

    if not vehicle.is_active:
        return JsonResponse({'success': False, 'error': 'This auction is not currently active.'})

    try:
        data = json.loads(request.body)
        amount = Decimal(str(data.get('amount', 0)))
    except (json.JSONDecodeError, Exception):
        return JsonResponse({'success': False, 'error': 'Invalid bid amount.'})

    # Validation
    min_valid = vehicle.minimum_bid
    if vehicle.current_bid > 0:
        min_valid = vehicle.current_bid + vehicle.bid_increment

    if amount < min_valid:
        return JsonResponse({
            'success': False,
            'error': f'Minimum bid is KES {min_valid:,.0f}'
        })

    # Outbid previous leader
    if vehicle.current_winner and vehicle.current_winner != request.user:
        prev_bids = Bid.objects.filter(
            vehicle=vehicle, bidder=vehicle.current_winner, status='active'
        )
        prev_bids.update(status='outbid')
        Notification.objects.create(
            buyer=vehicle.current_winner,
            vehicle=vehicle,
            notification_type='outbid',
            message=f'You have been outbid on {vehicle.year} {vehicle.make} {vehicle.model}. '
                    f'New bid: KES {amount:,.0f}'
        )

    # Create bid
    bid = Bid.objects.create(
        vehicle=vehicle,
        bidder=request.user,
        amount=amount,
        ip_address=request.META.get('REMOTE_ADDR'),
        status='active'
    )

    # Update vehicle
    vehicle.current_bid = amount
    vehicle.current_winner = request.user
    vehicle.save(update_fields=['current_bid', 'current_winner'])

    # Update buyer stats
    request.user.total_bids_placed += 1
    request.user.save(update_fields=['total_bids_placed'])

    # Confirm notification
    Notification.objects.create(
        buyer=request.user,
        vehicle=vehicle,
        notification_type='bid_confirmed',
        message=f'Your bid of KES {amount:,.0f} on {vehicle.year} {vehicle.make} {vehicle.model} '
                f'has been confirmed. You are the current highest bidder!'
    )

    return JsonResponse({
        'success': True,
        'message': f'Bid of KES {amount:,.0f} placed successfully!',
        'new_bid': float(amount),
        'bid_count': vehicle.bid_count,
        'winner_name': request.user.full_name,
    })


# ─── Watchlist ────────────────────────────────────────────────────────────────

@login_required
@require_POST
def toggle_watchlist_view(request, lot_number):
    vehicle = get_object_or_404(Vehicle, lot_number=lot_number)
    wl, created = Watchlist.objects.get_or_create(buyer=request.user, vehicle=vehicle)

    if not created:
        wl.delete()
        vehicle.watchers_count = max(0, vehicle.watchers_count - 1)
        vehicle.save(update_fields=['watchers_count'])
        return JsonResponse({'watching': False, 'message': 'Removed from watchlist'})

    vehicle.watchers_count += 1
    vehicle.save(update_fields=['watchers_count'])
    return JsonResponse({'watching': True, 'message': 'Added to watchlist'})


# ─── Dashboard ────────────────────────────────────────────────────────────────

@login_required
def dashboard_view(request):
    user = request.user
    now = timezone.now()

    my_bids = Bid.objects.filter(bidder=user).select_related('vehicle').order_by('-placed_at')
    active_bids = my_bids.filter(vehicle__status='active', vehicle__auction_end__gt=now)
    won_auctions = AuctionResult.objects.filter(winner=user).select_related('vehicle')
    watchlist = Watchlist.objects.filter(buyer=user).select_related('vehicle')
    notifications = Notification.objects.filter(buyer=user)

    # Mark notifications read
    notifications.filter(is_read=False).update(is_read=True)

    # Leading bids
    leading = []
    for bid in active_bids:
        if bid.vehicle.current_winner == user:
            leading.append(bid)

    return render(request, 'auctions/dashboard.html', {
        'user': user,
        'active_bids': active_bids[:10],
        'leading_bids': leading,
        'won_auctions': won_auctions,
        'watchlist': watchlist,
        'notifications': notifications[:20],
        'all_bids': my_bids[:20],
    })


# ─── API Endpoints ────────────────────────────────────────────────────────────

def auction_status_api(request, lot_number):
    """Live auction status for polling."""
    vehicle = get_object_or_404(Vehicle, lot_number=lot_number)
    return JsonResponse({
        'current_bid': float(vehicle.current_bid),
        'minimum_bid': float(vehicle.minimum_bid),
        'bid_count': vehicle.bid_count,
        'time_remaining': vehicle.time_remaining_seconds,
        'status': vehicle.status,
        'winner': vehicle.current_winner.full_name if vehicle.current_winner else None,
        'is_active': vehicle.is_active,
        'min_next_bid': float(
            (vehicle.current_bid + vehicle.bid_increment)
            if vehicle.current_bid > 0 else vehicle.minimum_bid
        ),
    })


def notifications_api(request):
    if not request.user.is_authenticated:
        return JsonResponse({'count': 0, 'notifications': []})
    notifs = Notification.objects.filter(buyer=request.user, is_read=False)[:5]
    return JsonResponse({
        'count': notifs.count(),
        'notifications': [
            {
                'id': n.id,
                'type': n.notification_type,
                'message': n.message,
                'created_at': n.created_at.isoformat(),
            }
            for n in notifs
        ]
    })
