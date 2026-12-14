from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand

from properties.models import (Residence, Building, AccommodationType, Pricing,
                               Room, RoomStatusHistory, SharedFacility,
                               UnavailablePeriod)

RESIDENCES = [
    ("CAM01", "Camden House", "Camden", "NW1 8AA", "12 Park Street"),
    ("GRE01", "Greenwich Court", "Greenwich", "SE10 9LS", "4 Riverside Walk"),
    ("ISL01", "Islington Lodge", "Islington", "N1 9GU", "27 Upper Street"),
    ("SOU01", "Southwark Hall", "Southwark", "SE1 0AA", "8 Borough Road"),
    ("TOW01", "Tower Hamlets Place", "Tower Hamlets", "E1 6AN", "31 Mile End Road"),
]

TYPES = [
    # name, capacity, area, private_bathroom, accessible, facilities, rate, deposit
    ("Single room", 1, 12, False, False, "Desk, wardrobe, shared kitchen", 190, 300),
    ("En-suite", 1, 16, True, False, "Desk, wardrobe, private bathroom", 250, 400),
    ("Studio", 1, 25, True, True, "Kitchenette, private bathroom, desk", 340, 500),
]

FACILITIES = [("Laundry Room", "laundry"), ("Study Room", "study_room"),
              ("Common Lounge", "lounge")]


class Command(BaseCommand):
    help = "Load demo data for residences, rooms, prices and facilities"

    def handle(self, *args, **options):
        types = {}
        for name, cap, area, bath, acc, fac, rate, dep in TYPES:
            t, _ = AccommodationType.objects.get_or_create(
                name=name,
                defaults=dict(capacity=cap, floor_area=area, private_bathroom=bath,
                              accessible=acc, facilities=fac))
            types[name] = (t, rate, dep)

        count = 0
        for i, (code, name, borough, postcode, address) in enumerate(RESIDENCES):
            res, _ = Residence.objects.get_or_create(
                code=code,
                defaults=dict(name=name, borough=borough, postcode=postcode,
                              address=address, email=f"{code.lower()}@lsl.example"))
            blocks = [Building.objects.get_or_create(residence=res, name=n)[0]
                      for n in ("Block A", "Block B")]

            for tname, (t, rate, dep) in types.items():
                local_rate = Decimal(rate + i * 10)   # small price difference per residence
                Pricing.objects.get_or_create(
                    residence=res, accommodation_type=t,
                    start_date=date(2027, 9, 1),
                    defaults=dict(weekly_rate=local_rate, end_date=date(2028, 6, 30),
                                  deposit=Decimal(dep), bills_included=True))
                for n in range(1, 4):   # 3 rooms per type per residence
                    code_room = f"{code[:3]}-{tname[:2].upper()}{n}"
                    room, created = Room.objects.get_or_create(
                        code=code_room,
                        defaults=dict(residence=res, building=blocks[n % 2],
                                      accommodation_type=t, floor=n,
                                      room_type=tname, weekly_rate=local_rate,
                                      accessible=t.accessible))
                    if created:
                        count += 1
                        RoomStatusHistory.objects.create(
                            room=room, new_status=room.status, note="Demo data")

            for fname, cat in FACILITIES:
                SharedFacility.objects.get_or_create(
                    residence=res, name=fname, defaults=dict(category=cat))

        # one room under repair, to show the unavailable period
        room = Room.objects.filter(code="CAM-SI1").first()
        if room:
            UnavailablePeriod.objects.get_or_create(
                room=room, start_date=date(2027, 1, 10),
                defaults=dict(end_date=date(2027, 1, 20), reason="repair",
                              note="Leaking pipe"))

        self.stdout.write(self.style.SUCCESS(f"Demo data loaded ({count} new rooms)."))