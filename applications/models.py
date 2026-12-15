from django.db import models
from django.core.exceptions import ValidationError
from django.conf import settings
class University(models.Model):
    name = models.CharField(max_length=150, unique=True)
    address = models.CharField(max_length=255)
    website = models.URLField(blank=True)

    def __str__(self):
        return self.name
class Student(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                null=True, blank=True, related_name="student")
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    date_of_birth = models.DateField()
    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=255, blank=True)
    university = models.ForeignKey(University, on_delete=models.PROTECT, null=True, blank=True)
    student_number = models.CharField(max_length=30, blank=True)
    programme = models.CharField(max_length=100, blank=True)
    level = models.CharField(max_length=30, blank=True)
    academic_period = models.CharField(max_length=30, blank=True)
    study_start_date = models.DateField(null=True, blank=True)
    arrival_date = models.DateField(null=True, blank=True)
    emergency_name = models.CharField(max_length=100, blank=True)
    emergency_phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Booking(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("cancelled", "Cancelled"),
    ]
    student = models.ForeignKey(Student, on_delete=models.PROTECT)
    room = models.ForeignKey("properties.Room", on_delete=models.PROTECT)
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    application = models.ForeignKey("Application", on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.student} - {self.room} ({self.start_date})"

    def clean(self):
        if not (self.start_date and self.end_date and self.room_id):
            return
        if self.end_date <= self.start_date:
            raise ValidationError("End date must be after start date.")
        if self.status == "cancelled":
            return
        if self.room.status in ["under_maintenance", "unavailable"]:
            raise ValidationError("This room is not available.")
        policy = GuarantorPolicy.objects.filter(accommodation_type=self.room.accommodation_type_id).first()
        if (self.status == "confirmed" and policy and policy.requirement == "required"
                and not self.student.guarantors.filter(status="accepted").exists()):
            raise ValidationError("An accepted guarantor is required for this accommodation type.")
        overlapping = Booking.objects.filter(
            status="confirmed", start_date__lt=self.end_date,
            end_date__gt=self.start_date).exclude(pk=self.pk)
        if overlapping.filter(room_id=self.room_id).exists():
            raise ValidationError("This room is already booked for these dates.")
        if overlapping.filter(student_id=self.student_id).exists():
            raise ValidationError("This student already has a booking for these dates.")
class Guarantor(models.Model):
    STATUS_CHOICES = [("pending", "Pending"), ("incomplete", "More information needed"),
                      ("accepted", "Accepted"), ("rejected", "Rejected")]
    name = models.CharField(max_length=100)
    relationship = models.CharField(max_length=50)
    address = models.CharField(max_length=255)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    document = models.FileField(upload_to="guarantors/", blank=True)
    students = models.ManyToManyField(Student, blank=True, related_name="guarantors")

    def __str__(self):
        return self.name
  
class Document(models.Model):
    TYPE_CHOICES = [("enrolment", "Proof of enrolment"),
                    ("admission", "Admission letter"), ("other", "Other")]
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="documents")
    doc_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    file = models.FileField(upload_to="students/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

class Application(models.Model):
    STATUS_CHOICES = [("new", "New"), ("incomplete", "To complete"), ("review", "Under review"),
                      ("accepted", "Accepted"), ("refused", "Refused"),
                      ("waiting", "Waiting list"), ("withdrawn", "Withdrawn")]
    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name="applications")
    arrival_date = models.DateField()
    end_date = models.DateField()
    weekly_budget = models.DecimalField(max_digits=8, decimal_places=2)
    preferences = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    created_at = models.DateTimeField(auto_now_add=True)

    def missing_items(self):
        s = self.student
        fields = ["phone", "address", "university", "student_number", "programme", "level"]
        missing = [f.replace("_", " ") for f in fields if not getattr(s, f)]
        if not s.documents.filter(doc_type__in=["enrolment", "admission"]).exists():
            missing.append("proof of enrolment or admission letter")
        return missing

class ApplicationChoice(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="choices")
    rank = models.PositiveSmallIntegerField()
    room_type = models.CharField(max_length=30)
    residence = models.ForeignKey("properties.Residence", on_delete=models.PROTECT, null=True, blank=True)
    borough = models.CharField(max_length=50, blank=True)

    class Meta:
        ordering = ["rank"]
        unique_together = ["application", "rank"]
    def clean(self):
        # A choice must say where the student wants to live
        if not self.residence_id and not self.borough:
            raise ValidationError("Choose a residence or give a borough.")
class Decision(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="decisions")
    status = models.CharField(max_length=20, choices=Application.STATUS_CHOICES)
    comment = models.TextField(blank=True)
    decided_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-decided_at"]
class GuarantorPolicy(models.Model):
    REQUIREMENT_CHOICES = [("required", "Required"), ("optional", "Optional"),
                           ("not_required", "Not required")]
    accommodation_type = models.OneToOneField("properties.AccommodationType", on_delete=models.CASCADE)
    requirement = models.CharField(max_length=20, choices=REQUIREMENT_CHOICES, default="optional")

    def __str__(self):
        return f"{self.accommodation_type} : {self.get_requirement_display()}"