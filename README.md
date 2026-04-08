# 🚗 NextGari — Kenya Government Vehicle Auction Platform

NextGari is a full-stack Django web application for auctioning decommissioned Kenyan government vehicles online. Inspired by Copart, restricted to Kenyan citizens only.

---

## 🚀 Quick Setup (5 Minutes)

### 1. Prerequisites
- Python 3.10+ installed
- pip package manager

### 2. Install Dependencies
```bash
cd nextgari
pip install -r requirements.txt
```

### 3. Set Up the Database
```bash
python manage.py makemigrations auctions
python manage.py migrate
```

### 4. Seed with Sample Data
```bash
python manage.py seed_data
```
This creates:
- 15 sample government vehicles (active, upcoming, and completed auctions)
- 7 vehicle categories & 10 government agencies
- Demo buyer account: **ID: 12345678 / Password: demo1234**
- Admin account: **ID: 00000001 / Password: admin1234**

### 5. Run the Server
```bash
python manage.py runserver
```
Visit → **http://127.0.0.1:8000**

---

## 🔑 Login Credentials

| Role | National ID | Password |
|------|------------|----------|
| Demo Buyer | `12345678` | `demo1234` |
| Admin | `00000001` | `admin1234` |

**Admin Panel:** http://127.0.0.1:8000/admin/

---

## 📸 Adding Vehicle Photos

1. Place JPG/PNG images anywhere accessible
2. Log in to Admin → Vehicles → Select vehicle → Upload `Primary Image`
3. Or add gallery images via the "Vehicle Images" inline section
4. Images are stored in `media/vehicles/`

---

## 🗂 Project Structure

```
nextgari/
├── manage.py
├── requirements.txt
├── nextgari_db.sqlite3        ← Created after migrate
├── media/                     ← Uploaded vehicle images
│   └── vehicles/
├── static/
│   ├── css/
│   └── js/
├── nextgari/                  ← Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── auctions/                  ← Main app
    ├── models.py              ← Database models
    ├── views.py               ← Page logic
    ├── forms.py               ← Registration & bid forms
    ├── urls.py                ← URL routing
    ├── admin.py               ← Admin panel config
    ├── backends.py            ← Custom ID-based login
    ├── management/commands/
    │   └── seed_data.py       ← Sample data seeder
    └── templates/auctions/
        ├── base.html          ← Shared layout & navbar
        ├── login.html         ← Citizen login page
        ├── register.html      ← New account registration
        ├── home.html          ← Homepage with live auctions
        ├── vehicle_list.html  ← Browse & filter auctions
        ├── vehicle_detail.html← Auction detail + live bidding
        └── dashboard.html     ← User bids, watchlist, wins
```

---

## 🗄 Database Models

| Model | Description |
|-------|-------------|
| `Buyer` | Custom user model — login via National ID |
| `Vehicle` | Car listing with auction timing & pricing |
| `VehicleImage` | Multiple gallery images per vehicle |
| `VehicleCategory` | Saloon, SUV, Pickup, Bus, etc. |
| `GovernmentAgency` | KRA, KPLC, NPS, etc. |
| `Bid` | Individual bid records with timestamps |
| `Watchlist` | User vehicle watch tracking |
| `Notification` | Outbid, won, confirmed alerts |
| `AuctionResult` | Winning bid and payment tracking |

---

## ✨ Features

- 🇰🇪 **Kenya-only registration** — National ID number required
- 🔴 **Live auction timers** — Real-time countdown per vehicle
- 💰 **Live bidding** — AJAX bid placement with instant feedback
- 🔔 **Notifications** — Outbid and confirmation alerts
- 📸 **Photo galleries** — Multiple images per vehicle (add via admin)
- 🔍 **Advanced search & filters** — Category, condition, fuel, price range
- 📊 **Dashboard** — Track bids, leading auctions, watchlist, wins
- 🛡 **Admin panel** — Manage vehicles, bids, buyers, results
- 📱 **Responsive design** — Works on mobile and desktop

---

## ⚙️ Configuration

Edit `nextgari/settings.py`:
- `SECRET_KEY` — Change before deploying to production
- `DEBUG = False` — In production
- `ALLOWED_HOSTS` — Add your domain
- `DATABASES` — Switch to PostgreSQL for production

---

## 🌐 Deploying to Production

1. Set `DEBUG = False` and configure `ALLOWED_HOSTS`
2. Use PostgreSQL: `pip install psycopg2-binary`
3. Run `python manage.py collectstatic`
4. Use Gunicorn + Nginx
5. Set `SECRET_KEY` via environment variable

---

## 📞 Support

NextGari — Kenya Government Vehicle Auction Platform  
Built with Django 4.2 | SQLite (dev) | Fully customizable
