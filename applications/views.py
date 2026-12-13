from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q, ProtectedError
from .models import University, Student, Guarantor, Document, Application
from .forms import UniversityForm, StudentForm, GuarantorForm, DocumentForm, ApplicationForm, ChoiceFormSet, DecisionForm


def university_list(request):
    query = request.GET.get("search", "")
    universities = University.objects.filter(name__icontains=query).order_by("name")
    return render(request, "university_list.html",
                  {"universities": universities, "query": query})


def university_add(request):
    if request.method == "POST":
        form = UniversityForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("university_list")
    else:
        form = UniversityForm()
    return render(request, "university_form.html", {"form": form})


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


def university_delete(request, pk):
    university = get_object_or_404(University, id=pk)
    if request.method == "POST":
        university.delete()
        return redirect("university_list")
    return render(request, "university_delete.html", {"university": university})
def student_list(request):
    query = request.GET.get("search", "")
    students = Student.objects.filter(
        Q(first_name__icontains=query) | Q(last_name__icontains=query) | Q(email__icontains=query)
    ).order_by("last_name")
    return render(request, "student_list.html", {"students": students, "query": query})

def student_form(request, pk=None):
    student = get_object_or_404(Student, id=pk) if pk else None
    form = StudentForm(request.POST or None, instance=student)
    if form.is_valid():
        form.save()
        return redirect("student_list")
    return render(request, "student_form.html", {"form": form})

def student_delete(request, pk):
    student = get_object_or_404(Student, id=pk)
    error = ""
    if request.method == "POST":
        try:
            student.delete()
            return redirect("student_list")
        except ProtectedError:
            error = "This student has linked records and cannot be deleted."
    return render(request, "student_delete.html", {"student": student, "error": error})
def guarantor_list(request):
    query = request.GET.get("search", "")
    guarantors = Guarantor.objects.filter(name__icontains=query).order_by("name")
    return render(request, "guarantor_list.html", {"guarantors": guarantors, "query": query})

def guarantor_form(request, pk=None):
    guarantor = get_object_or_404(Guarantor, id=pk) if pk else None
    form = GuarantorForm(request.POST or None, request.FILES or None, instance=guarantor)
    if form.is_valid():
        form.save()
        return redirect("guarantor_list")
    return render(request, "guarantor_form.html", {"form": form})

def guarantor_delete(request, pk):
    guarantor = get_object_or_404(Guarantor, id=pk)
    if request.method == "POST":
        guarantor.delete()
        return redirect("guarantor_list")
    return render(request, "guarantor_delete.html", {"guarantor": guarantor})
def document_list(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    form = DocumentForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        document = form.save(commit=False)
        document.student = student
        document.save()
        return redirect("document_list", student_id=student.id)
    return render(request, "document_list.html", {"student": student, "form": form})

def document_delete(request, pk):
    document = get_object_or_404(Document, id=pk)
    if request.method == "POST":
        document.delete()
    return redirect("document_list", student_id=document.student_id)
def application_list(request):
    status = request.GET.get("status", "")
    applications = Application.objects.order_by("-created_at")
    if status:
        applications = applications.filter(status=status)
    return render(request, "application_list.html",
                  {"applications": applications, "statuses": Application.STATUS_CHOICES})

def application_form(request, pk=None):
    application = get_object_or_404(Application, id=pk) if pk else Application()
    form = ApplicationForm(request.POST or None, instance=application)
    formset = ChoiceFormSet(request.POST or None, instance=application)
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        form.save()
        formset.save()
        return redirect("application_detail", pk=application.id)
    return render(request, "application_form.html", {"form": form, "formset": formset})

def application_detail(request, pk):
    application = get_object_or_404(Application, id=pk)
    form = DecisionForm(request.POST or None)
    if form.is_valid():
        decision = form.save(commit=False)
        decision.application = application
        decision.save()
        application.status = decision.status
        application.save()
        return redirect("application_detail", pk=application.id)
    return render(request, "application_detail.html",
                  {"application": application, "form": form})