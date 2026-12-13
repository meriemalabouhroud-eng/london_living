from django.shortcuts import render, redirect, get_object_or_404
from .models import University
from .forms import UniversityForm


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
