from django.db import models
class University(models.Model):
    name = models.CharField(max_length=150, unique=True)
    address = models.CharField(max_length=255)
    website = models.URLField(blank=True)

    def __str__(self):
        return self.name
class Student(models.Model):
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

    def __str__(self):
        return f"{self.student} - {self.room} ({self.start_date})"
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