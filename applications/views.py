from accounts.decorators import role_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q, ProtectedError
from .models import University, Student, Guarantor, Document, Application, Booking, Decision
from .forms import UniversityForm, StudentForm, GuarantorForm, DocumentForm, ApplicationForm, ChoiceFormSet, DecisionForm, OfferForm, MyGuarantorForm
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.contrib.auth import login
from .forms import SignupForm, MyProfileForm, MyApplicationForm
from accounts.utils import log_action
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404
from properties.services import change_room_status

@role_required("Accommodation Officer")
def university_list(request):
    query = request.GET.get("search", "")
    universities = University.objects.filter(name__icontains=query).order_by("name")
    return render(request, "university_list.html",
                  {"universities": universities, "query": query})


@role_required("Accommodation Officer")
def university_add(request):
    if request.method == "POST":
        form = UniversityForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("university_list")
    else:
        form = UniversityForm()
    return render(request, "university_form.html", {"form": form})


@role_required("Accommodation Officer")
def university_edit(request, pk):
    university = get_object_or_404(University, id=pk)
    if request.method == "POST":
        form = UniversityForm(request.POST, instance=university)
        if form.is_valid():
            form.save()
            return redirect("university_list")
    else:
        form = UniversityForm(instance=university)
    return render(request, "university_form.html", {"form": form})


@role_required("Accommodation Officer")
def university_delete(request, pk):
    university = get_object_or_404(University, id=pk)
    error = ""
    if request.method == "POST":
        try:
            university.delete()
            log_action(request, "delete", student)
            return redirect("university_list")
        except ProtectedError:
            error = "This university has students and cannot be deleted."
    return render(request, "university_delete.html",
                  {"university": university, "error": error})
@role_required("Accommodation Officer", "Reception", "Residence Manager")
def student_list(request):
    query = request.GET.get("search", "")
    university = request.GET.get("university", "")
    students = Student.objects.filter(
        Q(first_name__icontains=query) | Q(last_name__icontains=query) | Q(email__icontains=query)
    ).order_by("last_name")
    if university:
        students = students.filter(university_id=university)
    return render(request, "student_list.html", {"students": students, "query": query,
                                                 "universities": University.objects.order_by("name")})

@role_required("Accommodation Officer")
def student_form(request, pk=None):
    student = get_object_or_404(Student, id=pk) if pk else None
    form = StudentForm(request.POST or None, instance=student)
    if form.is_valid():
        form.save()
        return redirect("student_list")
    return render(request, "student_form.html", {"form": form})

@role_required("Accommodation Officer")
def student_delete(request, pk):
    student = get_object_or_404(Student, id=pk)
    error = ""
    if request.method == "POST":
        try:
            student.delete()
            log_action(request, "delete", student)
            return redirect("student_list")
        except ProtectedError:
            error = "This student has linked records and cannot be deleted."
    return render(request, "student_delete.html", {"student": student, "error": error})
@role_required("Accommodation Officer")
def guarantor_list(request):
    query = request.GET.get("search", "")
    status = request.GET.get("status", "")
    guarantors = Guarantor.objects.filter(name__icontains=query).order_by("name")
    if status:
        guarantors = guarantors.filter(status=status)
    return render(request, "guarantor_list.html", {"guarantors": guarantors, "query": query,
                                                   "statuses": Guarantor.STATUS_CHOICES})

@role_required("Accommodation Officer")
def guarantor_form(request, pk=None):
    guarantor = get_object_or_404(Guarantor, id=pk) if pk else None
    form = GuarantorForm(request.POST or None, request.FILES or None, instance=guarantor)
    if form.is_valid():
        form.save()
        return redirect("guarantor_list")
    return render(request, "guarantor_form.html", {"form": form})

@role_required("Accommodation Officer")
def guarantor_delete(request, pk):
    guarantor = get_object_or_404(Guarantor, id=pk)
    if request.method == "POST":
        log_action(request, "delete", guarantor)
        guarantor.delete()
        return redirect("guarantor_list")
    return render(request, "guarantor_delete.html", {"guarantor": guarantor})
@role_required("Accommodation Officer")
def document_list(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    form = DocumentForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        document = form.save(commit=False)
        document.student = student
        document.save()
        return redirect("document_list", student_id=student.id)
    return render(request, "document_list.html", {"student": student, "form": form})

@role_required("Accommodation Officer")
def document_delete(request, pk):
    document = get_object_or_404(Document, id=pk)
    if request.method == "POST":
        log_action(request, "delete", document)
        document.delete()
    return redirect("document_list", student_id=document.student_id)
def sync_room_status(booking, user):
    # A confirmed booking reserves the room; a cancelled one frees it again
    room = booking.room
    if booking.status == "confirmed" and room.status == "available":
        change_room_status(room, "reserved", user, f"Booking {booking.id} confirmed")
    elif (booking.status == "cancelled" and room.status == "reserved"
          and not room.booking_set.filter(status="confirmed").exists()):
        change_room_status(room, "available", user, f"Booking {booking.id} cancelled")
@role_required("Accommodation Officer", "Reception", "Residence Manager")
def application_list(request):
    q = request.GET.get("search", "")
    status = request.GET.get("status", "")
    borough = request.GET.get("borough", "")
    applications = Application.objects.filter(
        Q(student__first_name__icontains=q) | Q(student__last_name__icontains=q)
    ).order_by("-created_at")
    if status:
        applications = applications.filter(status=status)
    if borough:
        applications = applications.filter(
            Q(choices__borough__icontains=borough) | Q(choices__residence__borough__icontains=borough)
        ).distinct()
    return render(request, "application_list.html",
                  {"applications": applications, "statuses": Application.STATUS_CHOICES})

@role_required("Accommodation Officer")
def application_form(request, pk=None):
    application = get_object_or_404(Application, id=pk) if pk else Application()
    form = ApplicationForm(request.POST or None, instance=application)
    formset = ChoiceFormSet(request.POST or None, instance=application)
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        form.save()
        formset.save()
        return redirect("application_detail", pk=application.id)
    return render(request, "application_form.html", {"form": form, "formset": formset})

@role_required("Accommodation Officer")
def application_detail(request, pk):
    application = get_object_or_404(Application, id=pk)
    form = DecisionForm(request.POST or None)
    if form.is_valid():
        decision = form.save(commit=False)
        decision.application = application
        decision.save()
        application.status = decision.status
        application.save()
        log_action(request, "update", application)
        return redirect("application_detail", pk=application.id)
    return render(request, "application_detail.html",
                  {"application": application, "form": form})
@role_required("Accommodation Officer")
def offer_add(request, application_id):
    application = get_object_or_404(Application, id=application_id, status="accepted")
    booking = Booking(student=application.student, application=application,
                      start_date=application.arrival_date, end_date=application.end_date)
    form = OfferForm(request.POST or None, instance=booking)
    if form.is_valid():
        booking = form.save()
        log_action(request, "create", booking)
        return redirect("booking_list")
    return render(request, "offer_form.html", {"form": form, "application": application})

@role_required("Accommodation Officer", "Reception", "Residence Manager")
def booking_list(request):
    q = request.GET.get("search", "")
    status = request.GET.get("status", "")
    date = request.GET.get("date", "")
    bookings = Booking.objects.filter(
        Q(student__first_name__icontains=q) | Q(student__last_name__icontains=q)
    ).order_by("-start_date")
    if status:
        bookings = bookings.filter(status=status)
    if date:
        bookings = bookings.filter(start_date__lte=date, end_date__gte=date)
    return render(request, "booking_list.html",
                  {"bookings": bookings, "statuses": Booking.STATUS_CHOICES})

@role_required("Accommodation Officer")
def booking_status(request, pk, status):
    booking = get_object_or_404(Booking, id=pk)
    if request.method == "POST" and status in ["confirmed", "cancelled"]:
        booking.status = status
        try:
            booking.full_clean()
            booking.save()
            sync_room_status(booking, request.user)
            log_action(request, "update", booking)
        except ValidationError as error:
            messages.warning(request, " ".join(error.messages))
    return redirect("booking_list")
def signup(request):
    form = SignupForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("my_profile")
    return render(request, "signup.html", {"form": form})

@role_required("Student")
def my_profile(request):
    student = get_object_or_404(Student, user=request.user)
    form = MyProfileForm(request.POST or None, instance=student)
    if form.is_valid():
        form.save()
        return redirect("my_profile")
    return render(request, "my_profile.html", {"form": form, "student": student})

@role_required("Student")
def my_documents(request):
    student = get_object_or_404(Student, user=request.user)
    form = DocumentForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        document = form.save(commit=False)
        document.student = student
        document.save()
        return redirect("my_documents")
    return render(request, "my_documents.html", {"form": form, "student": student})

@role_required("Student")
def my_applications(request):
    student = get_object_or_404(Student, user=request.user)
    return render(request, "my_applications.html", {"student": student})

@role_required("Student")
def my_application_add(request):
    student = get_object_or_404(Student, user=request.user)
    application = Application(student=student)
    form = MyApplicationForm(request.POST or None, instance=application)
    formset = ChoiceFormSet(request.POST or None, instance=application)
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        form.save()
        formset.save()
        return redirect("my_applications")
    return render(request, "application_form.html", {"form": form, "formset": formset})
@role_required("Student")
def my_guarantor(request):
    student = get_object_or_404(Student, user=request.user)
    form = MyGuarantorForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        student.guarantors.add(form.save())
        return redirect("my_guarantor")
    return render(request, "my_guarantor.html", {"form": form, "student": student})
@role_required("Student")
def my_bookings(request):
    student = get_object_or_404(Student, user=request.user)
    return render(request, "my_bookings.html", {"bookings": student.booking_set.all()})

@role_required("Student")
def my_booking_answer(request, pk, status):
    # The student can only answer their own pending offer
    booking = get_object_or_404(Booking, id=pk, student__user=request.user, status="pending")
    if request.method == "POST" and status in ["confirmed", "cancelled"]:
        booking.status = status
        try:
            booking.full_clean()
            booking.save()
            sync_room_status(booking, request.user)
            log_action(request, "update", booking)
        except ValidationError as error:
            messages.warning(request, " ".join(error.messages))
    return redirect("my_bookings")

@role_required("Student")
def my_application_withdraw(request, pk):
    application = get_object_or_404(Application, id=pk, student__user=request.user)
    if request.method == "POST" and application.status not in ["refused", "withdrawn"]:
        application.status = "withdrawn"
        application.save()
        log_action(request, "update", application)
        Decision.objects.create(application=application, status="withdrawn")
        application.booking_set.filter(status="pending").update(status="cancelled")
    return redirect("my_applications")
def private_file(request, folder, filename):
    # Uploaded documents are personal: only officers and their owner may open them
    if not request.user.is_authenticated:
        return redirect("login")
    name = f"{folder}/{filename}"
    if folder == "students":
        record = Document.objects.filter(file=name).first()
        owned = record and record.student.user_id == request.user.id
    else:
        record = Guarantor.objects.filter(document=name).first()
        owned = record and record.students.filter(user=request.user).exists()
    if not record:
        raise Http404("File not found")
    officer = request.user.is_superuser or request.user.groups.filter(name="Accommodation Officer").exists()
    if not (officer or owned):
        raise PermissionDenied
    field = record.file if folder == "students" else record.document
    return FileResponse(field.open("rb"))