from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError

class Residence(models.Model):
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    borough = models.CharField(max_length=50)
    postcode = models.CharField(max_length=10)
    address = models.CharField(max_length=200, blank=True, default="")
    phone = models.CharField(max_length=20, blank=True, default="")
    email = models.EmailField(blank=True, default="")
    manager = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Building(models.Model):
    residence = models.ForeignKey(Residence, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.residence.name} - {self.name}"

class AccommodationType(models.Model):
    name = models.CharField(max_length=50, unique=True)   # single, en-suite, studio, shared flat
    capacity = models.PositiveIntegerField(default=1)
    floor_area = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    private_bathroom = models.BooleanField(default=False)
    furnished = models.BooleanField(default=True)
    accessible = models.BooleanField(default=False)
    facilities = models.TextField(blank=True, default="")

    def __str__(self):
        return self.name

class Pricing(models.Model):
    residence = models.ForeignKey(Residence, on_delete=models.CASCADE)
    accommodation_type = models.ForeignKey(AccommodationType, on_delete=models.CASCADE)
    weekly_rate = models.DecimalField(max_digits=8, decimal_places=2)
    start_date = models.DateField()
    end_date = models.DateField()
    bills_included = models.BooleanField(default=True)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    conditions = models.TextField(blank=True, default="")
    deposit = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    def clean(self):
        # skip the checks if required fields are missing (the form shows its own errors)
        if not (self.residence_id and self.accommodation_type_id
                and self.start_date and self.end_date):
            return
        if self.end_date < self.start_date:
            raise ValidationError("End date must not be before the start date.")
        overlap = Pricing.objects.filter(
            residence=self.residence,
            accommodation_type=self.accommodation_type,
            start_date__lte=self.end_date,
            end_date__gte=self.start_date,
        ).exclude(pk=self.pk)
        if overlap.exists():
            raise ValidationError(
                "A price already exists for this residence and type during these dates.")

    def __str__(self):
        return f"{self.residence} / {self.accommodation_type} ({self.start_date})"

class Room(models.Model):
    STATUS_CHOICES = [
        ("available", "Available"),
        ("reserved", "Temporarily reserved"),
        ("occupied", "Occupied"),
        ("being_prepared", "Being prepared"),
        ("under_maintenance", "Under maintenance"),
        ("unavailable", "Unavailable"),
    ]

    code = models.CharField(max_length=20, unique=True)
    residence = models.ForeignKey(Residence, on_delete=models.CASCADE)
    building = models.ForeignKey(Building, on_delete=models.SET_NULL,
                                 null=True, blank=True)
    accommodation_type = models.ForeignKey(AccommodationType, on_delete=models.SET_NULL,
                                           null=True, blank=True)
    floor = models.IntegerField(default=0)
    room_type = models.CharField(max_length=30)
    weekly_rate = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="available")
    furnished = models.BooleanField(default=True)
    accessible = models.BooleanField(default=False)
    description = models.TextField(blank=True, default="")
    photo = models.ImageField(upload_to="rooms/", null=True, blank=True)

    def clean(self):
        # the building must belong to the chosen residence
        if self.building_id and self.residence_id and self.building.residence_id != self.residence_id:
            raise ValidationError("This building does not belong to the selected residence.")

    def __str__(self):
        return self.code

    def clean(self):
        # the building must belong to the chosen residence
        if self.building_id and self.residence_id and self.building.residence_id != self.residence_id:
            raise ValidationError("This building does not belong to the selected residence.")

    def __str__(self):
        return self.code

class RoomStatusHistory(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="status_history")
    old_status = models.CharField(max_length=20, blank=True, default="")
    new_status = models.CharField(max_length=20)
    changed_at = models.DateTimeField(auto_now_add=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                   null=True, blank=True)
    note = models.CharField(max_length=200, blank=True, default="")

    class Meta:
        ordering = ["-changed_at"]

    def __str__(self):
        return f"{self.room} : {self.old_status} -> {self.new_status}"


class SharedFacility(models.Model):
    CATEGORY_CHOICES = [
        ("laundry", "Laundry room"),
        ("study_room", "Study room"),
        ("lounge", "Lounge"),
        ("internet", "Internet"),
        ("reception", "Reception area"),
        ("bicycle_storage", "Bicycle storage"),
        ("other", "Other"),
    ]

    residence = models.ForeignKey(Residence, on_delete=models.CASCADE)
    building = models.ForeignKey(Building, on_delete=models.SET_NULL,
                                 null=True, blank=True)
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="other")
    is_active = models.BooleanField(default=True)

    def clean(self):
        if self.building_id and self.residence_id and self.building.residence_id != self.residence_id:
            raise ValidationError("This building does not belong to the selected residence.")

    def __str__(self):
        return f"{self.name} ({self.residence})"

class UnavailablePeriod(models.Model):
    REASON_CHOICES = [
        ("repair", "Repair"),
        ("maintenance", "Maintenance"),
        ("cleaning", "Deep cleaning"),
        ("renovation", "Renovation"),
        ("other", "Other"),
    ]

    room = models.ForeignKey(Room, on_delete=models.CASCADE,
                             related_name="unavailable_periods")
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.CharField(max_length=20, choices=REASON_CHOICES, default="repair")
    note = models.CharField(max_length=200, blank=True, default="")

    class Meta:
        ordering = ["-start_date"]

    def clean(self):
        if self.start_date and self.start_date.year < 2000:
            raise ValidationError("Please enter a valid start date (year 2000 or later).")
        if self.end_date and self.end_date.year < 2000:
            raise ValidationError("Please enter a valid end date (year 2000 or later).")
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError("End date must not be before the start date.")

    def __str__(self):
        return f"{self.room} unavailable {self.start_date} to {self.end_date}"

class Inspection(models.Model):
    TYPE_CHOICES = [
        ("check_in", "Check-in"),
        ("check_out", "Check-out"),
    ]
    CONDITION_CHOICES = [
        ("good", "Good"),
        ("fair", "Fair"),
        ("poor", "Poor"),
    ]

    room = models.ForeignKey(Room, on_delete=models.CASCADE,
                             related_name="inspections")
    booking = models.ForeignKey("applications.Booking", on_delete=models.SET_NULL,
                                null=True, blank=True, related_name="inspections")                         
    inspection_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    date = models.DateField()
    inspector = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                  null=True, blank=True)
    keys_handed = models.BooleanField(default=False)   # key / access card given (check-in) or returned (check-out)
    condition = models.CharField(max_length=10, choices=CONDITION_CHOICES, default="good")
    damage_description = models.TextField(blank=True, default="")
    notes = models.CharField(max_length=200, blank=True, default="")

    class Meta:
        ordering = ["-date"]

    def clean(self):
        if self.date and self.date.year < 2000:
            raise ValidationError("Please enter a valid date (year 2000 or later).")

    def __str__(self):
        return f"{self.get_inspection_type_display()} {self.room} ({self.date})"

