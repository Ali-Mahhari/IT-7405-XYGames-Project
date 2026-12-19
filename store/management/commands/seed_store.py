"""
Loads sample data for demonstrations:  python manage.py seed_store
Creates the products from Task 2, a staff account, two customers and two trade-in requests
Running it again does not create duplicates.
"""
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from store.models import Product, TradeIn

PRODUCTS = [
    # title, platform, genre, type, condition, price, quantity, description
    ("The Legend of Zelda: Tears of the Kingdom", "Nintendo Switch", "Adventure", "Game", "New", "59.99", 8, "Open-world adventure set in Hyrule."),
    ("Mario Kart 8 Deluxe", "Nintendo Switch", "Racing", "Game", "New", "49.99", 12, "Kart racing for up to 4 players."),
    ("Minecraft", "Nintendo Switch", "Sandbox", "Game", "New", "29.99", 15, "Build and explore."),
    ("Super Mario Bros. Wonder", "Nintendo Switch", "Platformer", "Game", "Pre-owned", "34.99", 1, "Pre-owned, disc in good condition."),
    ("Elden Ring", "PS5", "RPG", "Game", "New", "49.99", 5, "Action RPG."),
    ("Elden Ring", "PS5", "RPG", "Game", "Pre-owned", "29.99", 2, "Pre-owned copy."),
    ("Marvel's Spider-Man 2", "PS5", "Action", "Game", "New", "69.99", 6, "Open-world action."),
    ("Gran Turismo 7", "PS5", "Racing", "Game", "Pre-owned", "24.99", 1, "Pre-owned copy."),
    ("EA Sports FC 25", "PS5", "Sports", "Game", "New", "59.99", 0, "Football simulation."),
    ("Final Fantasy VII Rebirth", "PS5", "RPG", "Game", "New", "69.99", 4, "Story-driven RPG."),
    ("PlayStation 5 Slim Console", "PS5", "Hardware", "Console", "New", "499.99", 3, "1TB console with disc drive."),
    ("DualSense Wireless Controller", "PS5", "Hardware", "Accessory", "New", "69.99", 10, "Official PS5 controller."),
    ("Halo Infinite", "Xbox Series X|S", "Shooter", "Game", "Pre-owned", "17.99", 3, "Pre-owned copy, case and disc included."),
    ("Forza Horizon 5", "Xbox Series X|S", "Racing", "Game", "New", "34.99", 4, "Open-world racing."),
    ("Xbox Wireless Controller", "Xbox Series X|S", "Hardware", "Accessory", "New", "59.99", 2, "Official Xbox controller."),
    ("Nintendo Switch OLED Console", "Nintendo Switch", "Hardware", "Console", "New", "349.99", 2, "7-inch OLED screen model."),
]

STAFF = ("staff_ali", "Ali", "ali@xygames.com", "XYstaff@2026")
CUSTOMERS = [
    ("sara", "Sara", "sara@example.com", "XYgames@2026"),
    ("omar", "Omar", "omar@example.com", "XYgames@2026"),
]


class Command(BaseCommand):
    help = "Load sample products, users and trade-ins for XY Games"

    def handle(self, *args, **options):
        # Products
        if Product.objects.exists():
            self.stdout.write("Products already exist - skipped.")
        else:
            for title, platform, genre, ptype, cond, price, qty, desc in PRODUCTS:
                Product.objects.create(
                    title=title, platform=platform, genre=genre, product_type=ptype,
                    condition=cond, price=Decimal(price), quantity=qty, description=desc,
                )
            self.stdout.write(self.style.SUCCESS(f"Created {len(PRODUCTS)} products."))

        # Staff account (also a superuser so it can use the Django admin site)
        username, first, email, password = STAFF
        if not User.objects.filter(username=username).exists():
            User.objects.create_superuser(username=username, email=email,
                                          password=password, first_name=first)
            self.stdout.write(self.style.SUCCESS(f"Created staff user {username} / {password}"))

        # Customer accounts
        for username, first, email, password in CUSTOMERS:
            if not User.objects.filter(username=username).exists():
                User.objects.create_user(username=username, email=email,
                                         password=password, first_name=first)
                self.stdout.write(self.style.SUCCESS(f"Created customer {username} / {password}"))

        # Two trade-in requests waiting for review
        if not TradeIn.objects.exists():
            sara = User.objects.get(username="sara")
            omar = User.objects.get(username="omar")
            TradeIn.objects.create(user=sara, title="The Last of Us Part II", platform="PS4",
                                   condition="Good", notes="Disc and case, no manual.")
            TradeIn.objects.create(user=omar, title="Halo 5: Guardians", platform="Xbox One",
                                   condition="Fair", notes="Light scratches on disc.")
            self.stdout.write(self.style.SUCCESS("Created 2 trade-in requests."))

        self.stdout.write(self.style.SUCCESS("Sample data ready."))