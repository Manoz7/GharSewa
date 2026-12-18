"""GharSewa local-development demo data. Run: python seed_data.py --help."""
import argparse
import os
import random
from datetime import timedelta
from getpass import getpass

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "GharSewa.settings")

import django
django.setup()

from django.contrib.auth import get_user_model
from django.db import connection, transaction
from django.utils import timezone
from faker import Faker
from home.models import (
    City, Status, Customer, Service, Service_Man, Booking, BookUpdate, Contact,
)

User = get_user_model()
fake = Faker()
rng = random.Random(42)
fake.seed_instance(42)

CITIES = [
    "Kathmandu", "Pokhara", "Lalitpur", "Bhaktapur", "Bharatpur",
    "Biratnagar", "Birgunj", "Dharan", "Hetauda", "Butwal",
]
SERVICES = {
    "Plumbing": "Tap, pipe and drainage repairs.",
    "Electrical": "Wiring, lighting and electrical repairs.",
    "Cleaning": "Home and office cleaning.",
    "Painting": "Interior and exterior painting.",
    "Carpentry": "Furniture installation and repairs.",
    "Appliance Repair": "Maintenance of household appliances.",
    "Gardening": "Garden maintenance and landscaping.",
    "Pest Control": "Household pest inspection and treatment.",
    "AC Repair": "Air-conditioning maintenance.",
    "Computer Repair": "Computer troubleshooting and maintenance.",
    "Home Moving": "Assistance with household relocation.",
    "Masonry": "Brickwork and minor masonry repairs.",
}
FIRST_NAMES = ["Aarav", "Aayush", "Anisha", "Bikash", "Deepa", "Ishani",
               "Kiran", "Manisha", "Nabin", "Nisha", "Prabin", "Rojina",
               "Sandesh", "Sanjana", "Sujan", "Sushma"]
LAST_NAMES = ["Adhikari", "Bhandari", "Gurung", "Karki", "Khadka",
              "Maharjan", "Rai", "Sharma", "Shrestha", "Thapa"]


def existing_or_create(model, lookup, defaults=None):
    """Preserve existing reference rows, even where uniqueness is not enforced."""
    item = model.objects.filter(**lookup).order_by("pk").first()
    if item is not None:
        return item
    return model.objects.create(**lookup, **(defaults or {}))


def demo_account(role, index, password):
    username = f"demo_{role}_{index:03d}"
    email = f"{username}@example.com"
    user = User.objects.filter(username=username).first()
    if user is not None:
        if user.email != email:
            raise ValueError(f"Username collision: {username}. No data was changed.")
        if role != "admin" and (user.is_staff or user.is_superuser):
            raise ValueError(f"Unexpected privileged account: {username}.")
        if role == "admin" and not user.is_superuser:
            raise ValueError(f"Existing account {username} is not a superuser.")
        return user

    data = dict(username=username, email=email, password=password,
                first_name=rng.choice(FIRST_NAMES), last_name=rng.choice(LAST_NAMES))
    if role == "admin":
        return User.objects.create_superuser(**data)
    return User.objects.create_user(**data)


def phone(index, provider=False):
    # Synthetic local demo values only; do not use for real messages or calls.
    return ("981" if provider else "980") + f"{index:07d}"


def contact_subject(index):
    return f"[GharSewa demo {index:03d}] {fake.sentence(nb_words=8)}"


@transaction.atomic
def seed(args, password, admin_password):
    cities = [existing_or_create(City, {"city": name}) for name in CITIES]
    services = [
        existing_or_create(Service, {"service_name": name},
                           {"service_desc": description})
        for name, description in SERVICES.items()
    ]
    pending = existing_or_create(Status, {"status": "pending"})
    accepted = existing_or_create(Status, {"status": "Accept"})
    rejected = existing_or_create(Status, {"status": "Reject"})

    customers = []
    for i in range(1, args.customers + 1):
        user = demo_account("customer", i, password)
        customer = existing_or_create(Customer, {"user": user}, {
            "phone": phone(i), "address": cities[(i - 1) % len(cities)].city,
        })
        customers.append(customer)

    providers = []
    for i in range(1, args.providers + 1):
        user = demo_account("provider", i, password)
        # Keep the first provider approved for easy workflow demonstrations.
        status = accepted if i % 10 not in (8, 9) else (pending if i % 10 == 8 else rejected)
        provider = existing_or_create(Service_Man, {"user": user}, {
            "phone": phone(i, provider=True),
            "address": cities[(i - 1) % len(cities)].city,
            "city": cities[(i - 1) % len(cities)],
            "service": services[(i - 1) % len(services)],
            "status": status,
            "experience": rng.randint(1, 15),
        })
        providers.append(provider)

    approved = [p for p in providers if p.status_id == accepted.pk]
    if args.bookings and (not customers or not approved):
        raise ValueError("Bookings need at least one customer and one approved provider.")

    # Add only the deficit; repeating the command does not create another batch.
    bookings = list(Booking.objects.filter(customer__in=customers, user__in=providers)
                    .order_by("pk"))
    new_bookings = 0
    for i in range(len(bookings), args.bookings):
        provider = approved[i % len(approved)]
        customer = customers[i % len(customers)]
        # Leave a full week after existing bookings for this provider.
        last_date = (Booking.objects.filter(user=provider)
                     .order_by("-book_date").values_list("book_date", flat=True).first())
        book_date = timezone.localdate() + timedelta(days=2 + i // len(approved))
        if last_date:
            book_date = max(book_date, last_date + timedelta(days=7))

        status = rng.choices([pending, accepted, rejected], weights=[4, 5, 1])[0]
        booking = Booking.objects.create(
            customer=customer, user=provider, status=status,
            book_date=book_date, book_days="2", book_hours="2-4",
        )
        bookings.append(booking)
        new_bookings += 1

    for booking in bookings[:args.bookings]:
        existing_or_create(BookUpdate, {
            "book_id": booking.pk,
            "update_desc": "Demo booking request received.",
        })
        if booking.status_id == accepted.pk:
            existing_or_create(BookUpdate, {
                "book_id": booking.pk,
                "update_desc": "Demo booking approved by service provider.",
            })
        elif booking.status_id == rejected.pk:
            existing_or_create(BookUpdate, {
                "book_id": booking.pk,
                "update_desc": "Demo booking declined by service provider.",
            })

    for i in range(1, args.contacts + 1):
        existing_or_create(Contact, {"email": f"demo_contact_{i:03d}@example.com"}, {
            "name": rng.choice(FIRST_NAMES) + " " + rng.choice(LAST_NAMES),
            "phone": phone(i + 100000),
            "content": contact_subject(i),
        })

    if args.admin:
        demo_account("admin", 1, admin_password)

    return len(customers), len(providers), new_bookings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--customers", type=int, default=100)
    parser.add_argument("--providers", type=int, default=50)
    parser.add_argument("--bookings", type=int, default=300)
    parser.add_argument("--contacts", type=int, default=30)
    parser.add_argument("--admin", action="store_true", help="Also create a demo superuser")
    parser.add_argument("--allow-non-sqlite", action="store_true",
                        help="Allow a non-SQLite development database after confirmation")
    args = parser.parse_args()
    if min(args.customers, args.providers, args.bookings, args.contacts) < 0:
        parser.error("Record counts must be nonnegative.")
    if args.bookings and not (args.customers and args.providers):
        parser.error("Bookings require both customers and providers.")
    if connection.vendor != "sqlite" and not args.allow_non_sqlite:
        parser.error("Non-SQLite database detected. Use --allow-non-sqlite only for development.")

    print(f"Database: {connection.vendor} / {connection.settings_dict['NAME']}")
    print("This creates DEMO data. Existing rows will not be deleted.")
    if input("Confirm this is your DEVELOPMENT database (type SEED): ").strip() != "SEED":
        print("Cancelled. No records changed.")
        return

    password = getpass("Password for new demo customer/provider accounts: ")
    if len(password) < 12:
        parser.error("Use a demo password of at least 12 characters.")
    admin_password = None
    if args.admin:
        admin_password = getpass("Separate password for the new demo administrator: ")
        if len(admin_password) < 12 or admin_password == password:
            parser.error("Choose a different admin password of at least 12 characters.")

    customers, providers, bookings = seed(args, password, admin_password)
    print("\nSeeding complete.")
    print(f"Demo customers available: {customers}")
    print(f"Demo service providers available: {providers}")
    print(f"New bookings created: {bookings}")
    print(f"Reference cities: {len(CITIES)}; services: {len(SERVICES)}")
    print(f"Target demo contact messages: {args.contacts}")
    if customers:
        print("Customer username: demo_customer_001")
    if providers:
        print("Provider username: demo_provider_001")
    if args.admin:
        print("Administrator username: demo_admin_001")
    print("Existing demo passwords are preserved on subsequent runs.")


if __name__ == "__main__":
    main()
