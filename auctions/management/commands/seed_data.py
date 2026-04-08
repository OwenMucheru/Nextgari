"""
Seed NextGari with sample government vehicles, categories, agencies, and a demo user.
Run: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random


class Command(BaseCommand):
    help = 'Seed the database with sample NextGari data'

    def handle(self, *args, **kwargs):
        from auctions.models import (
            Buyer, VehicleCategory, GovernmentAgency, Vehicle, Bid
        )

        self.stdout.write('🌱 Seeding NextGari database...')

        # ── CATEGORIES ────────────────────────────────────────────────────
        categories_data = [
            ('Saloon / Sedan', 'saloon', '🚗'),
            ('SUV / 4x4', 'suv', '🚙'),
            ('Pickup / Truck', 'pickup', '🛻'),
            ('Minibus / Van', 'minibus', '🚐'),
            ('Motorcycle', 'motorcycle', '🏍️'),
            ('Bus / Coach', 'bus', '🚌'),
            ('Heavy Machinery', 'machinery', '🚜'),
        ]
        cats = {}
        for name, slug, icon in categories_data:
            cat, _ = VehicleCategory.objects.get_or_create(slug=slug, defaults={'name': name, 'icon': icon})
            cats[slug] = cat
        self.stdout.write(f'  ✅ {len(cats)} categories created')

        # ── AGENCIES ──────────────────────────────────────────────────────
        agencies_data = [
            ('Kenya Revenue Authority', 'KRA', 'Ministry of Finance'),
            ('Kenya Power and Lighting Company', 'KPLC', 'Ministry of Energy'),
            ('Kenya National Highways Authority', 'KeNHA', 'Ministry of Transport'),
            ('National Intelligence Service', 'NIS', 'Office of the President'),
            ('Kenya Ports Authority', 'KPA', 'Ministry of Transport'),
            ('Kenya Broadcasting Corporation', 'KBC', 'Ministry of ICT'),
            ('Kenya Forest Service', 'KFS', 'Ministry of Environment'),
            ('National Police Service', 'NPS', 'Ministry of Interior'),
            ('Kenya Prison Service', 'KPS', 'Ministry of Interior'),
            ('Kenya National Audit Office', 'KENAO', 'Office of the President'),
        ]
        agencies = []
        for name, abbr, ministry in agencies_data:
            ag, _ = GovernmentAgency.objects.get_or_create(
                abbreviation=abbr, defaults={'name': name, 'ministry': ministry}
            )
            agencies.append(ag)
        self.stdout.write(f'  ✅ {len(agencies)} agencies created')

        # ── DEMO BUYER ────────────────────────────────────────────────────
        if not Buyer.objects.filter(id_number='12345678').exists():
            buyer = Buyer.objects.create_user(
                id_number='12345678',
                full_name='John Kamau Waweru',
                password='demo1234',
                phone_number='0712345678',
                email='john.kamau@example.com',
                county='Nairobi',
            )
            self.stdout.write('  ✅ Demo buyer: ID=12345678 / Password=demo1234')
        else:
            buyer = Buyer.objects.get(id_number='12345678')
            self.stdout.write('  ℹ️  Demo buyer already exists (ID=12345678)')

        # ── ADMIN ─────────────────────────────────────────────────────────
        if not Buyer.objects.filter(id_number='00000001').exists():
            admin = Buyer.objects.create_superuser(
                id_number='00000001',
                full_name='NextGari Admin',
                password='admin1234',
            )
            self.stdout.write('  ✅ Admin: ID=00000001 / Password=admin1234')

        # ── VEHICLES ──────────────────────────────────────────────────────
        now = timezone.now()
        vehicles_data = [
            # (lot, title, make, model, year, color, plate, km, engine, trans, fuel, condition, min_bid, agency_idx, cat_slug, start_offset_hrs, duration_hrs)
            ('NG-2024-001', '2019 Toyota Land Cruiser V8', 'Toyota', 'Land Cruiser V8', 2019, 'White', 'KCB 123X', 85000, 4500, 'automatic', 'diesel', 'good', 2500000, 0, 'suv', -2, 72),
            ('NG-2024-002', '2018 Mitsubishi Pajero', 'Mitsubishi', 'Pajero', 2018, 'Silver', 'KDA 456Y', 120000, 3500, 'automatic', 'diesel', 'good', 1800000, 1, 'suv', -5, 48),
            ('NG-2024-003', '2017 Toyota Hilux Double Cab', 'Toyota', 'Hilux', 2017, 'White', 'KCF 789Z', 95000, 2700, 'manual', 'diesel', 'fair', 1200000, 2, 'pickup', -1, 96),
            ('NG-2024-004', '2020 Nissan Patrol', 'Nissan', 'Patrol', 2020, 'Black', 'KDE 321A', 65000, 5600, 'automatic', 'petrol', 'excellent', 3200000, 3, 'suv', -3, 24),
            ('NG-2024-005', '2016 Toyota Prado TX', 'Toyota', 'Prado TX', 2016, 'Grey', 'KCH 654B', 145000, 3000, 'automatic', 'diesel', 'good', 1600000, 4, 'suv', -8, 16),
            ('NG-2024-006', '2018 Isuzu D-Max', 'Isuzu', 'D-Max', 2018, 'White', 'KCN 987C', 105000, 2500, 'manual', 'diesel', 'good', 1100000, 5, 'pickup', 2, 72),
            ('NG-2024-007', '2015 Toyota Noah', 'Toyota', 'Noah', 2015, 'Silver', 'KBZ 147D', 180000, 2000, 'automatic', 'petrol', 'fair', 850000, 6, 'minibus', 4, 48),
            ('NG-2024-008', '2019 Subaru Forester', 'Subaru', 'Forester', 2019, 'Blue', 'KCT 258E', 78000, 2000, 'automatic', 'petrol', 'excellent', 2100000, 7, 'suv', 24, 72),
            ('NG-2024-009', '2017 Toyota Premio', 'Toyota', 'Premio', 2017, 'White', 'KCW 369F', 90000, 1500, 'automatic', 'petrol', 'good', 920000, 8, 'saloon', 6, 48),
            ('NG-2024-010', '2016 Mercedes-Benz E200', 'Mercedes-Benz', 'E200', 2016, 'Black', 'KCX 741G', 110000, 2000, 'automatic', 'petrol', 'good', 1750000, 9, 'saloon', 48, 72),
            ('NG-2024-011', '2018 Land Rover Discovery', 'Land Rover', 'Discovery', 2018, 'White', 'KCY 852H', 95000, 3000, 'automatic', 'diesel', 'good', 2800000, 0, 'suv', -10, 4),
            ('NG-2024-012', '2021 Toyota Hilux Single Cab', 'Toyota', 'Hilux SC', 2021, 'White', 'KDG 963I', 45000, 2700, 'manual', 'diesel', 'excellent', 1550000, 1, 'pickup', 72, 96),
            ('NG-2024-013', '2015 Isuzu NPR Bus', 'Isuzu', 'NPR', 2015, 'White', 'KBX 159J', 220000, 5200, 'manual', 'diesel', 'fair', 1200000, 2, 'bus', -6, 36),
            ('NG-2024-014', '2017 Yamaha Motorcycle', 'Yamaha', 'XT660R', 2017, 'Red', 'KMCD 456', 25000, 660, 'manual', 'petrol', 'good', 280000, 3, 'motorcycle', 12, 48),
            ('NG-2024-015', '2019 Ford Ranger', 'Ford', 'Ranger', 2019, 'Grey', 'KDA 753K', 88000, 3200, 'automatic', 'diesel', 'good', 1650000, 4, 'pickup', -4, 32),
        ]

        created = 0
        for vdata in vehicles_data:
            (lot, title, make, model, year, color, plate, km, engine,
             trans, fuel, cond, min_bid, ag_idx, cat_slug, start_offset, duration) = vdata

            if Vehicle.objects.filter(lot_number=lot).exists():
                continue

            start = now + timedelta(hours=start_offset)
            end = start + timedelta(hours=duration)
            status = 'active' if start <= now <= end else ('upcoming' if now < start else 'sold')

            v = Vehicle.objects.create(
                lot_number=lot,
                title=title,
                make=make,
                model=model,
                year=year,
                color=color,
                registration_plate=plate,
                mileage_km=km,
                engine_cc=engine,
                transmission=trans,
                fuel_type=fuel,
                condition=cond,
                minimum_bid=min_bid,
                bid_increment=random.choice([10000, 25000, 50000]),
                current_bid=0,
                auction_start=start,
                auction_end=end,
                status=status,
                category=cats[cat_slug],
                agency=agencies[ag_idx % len(agencies)],
                description=f'This {year} {make} {model} was previously in service with the {agencies[ag_idx % len(agencies)].name}. '
                           f'It has covered {km:,} km and is being sold as-is. Inspection is available by appointment at the designated yard. '
                           f'Winning bidder must arrange collection within 7 working days of payment.',
                features=f'Power steering, Air conditioning, Central locking, {trans.title()} gearbox, Service history available',
            )

            # Add some bids to active vehicles
            if status == 'active':
                bid_count = random.randint(3, 12)
                current = min_bid
                for i in range(bid_count):
                    current += random.randint(10000, 100000)
                    b = Bid.objects.create(
                        vehicle=v,
                        bidder=buyer,
                        amount=current,
                        status='outbid' if i < bid_count - 1 else 'active',
                    )
                v.current_bid = current
                v.current_winner = buyer
                v.save(update_fields=['current_bid', 'current_winner'])

            created += 1

        self.stdout.write(f'  ✅ {created} vehicles created')
        self.stdout.write('\n✨ NextGari database seeded successfully!')
        self.stdout.write('\n📋 Login credentials:')
        self.stdout.write('   Demo User: ID=12345678 / Password=demo1234')
        self.stdout.write('   Admin:     ID=00000001 / Password=admin1234')
        self.stdout.write('\n🚀 Run: python manage.py runserver')
