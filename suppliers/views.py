from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404

from suppliers.models import Supplier
from suppliers.forms import SupplierForm


@login_required
def supplier_list(request):
    suppliers = Supplier.objects.all()
    search = request.GET.get("q", "").strip()

    if search:
        suppliers = suppliers.filter(
            Q(name__icontains=search) |
            Q(contact_person__icontains=search) |
            Q(email__icontains=search) |
            Q(phone__icontains=search)
        )

    paginator = Paginator(suppliers, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "suppliers/supplier_list.html", {
        "page_obj": page_obj,
        "search": search,
    })


@login_required
def supplier_create(request):
    form = SupplierForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        supplier = form.save()
        messages.success(request, f"{supplier.name} added successfully.")
        return redirect("suppliers:supplier_list")

    return render(request, "suppliers/supplier_form.html", {
        "form": form,
        "page_title": "Add Supplier",
    })


@login_required
def supplier_update(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    form = SupplierForm(request.POST or None, instance=supplier)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Supplier updated successfully.")
        return redirect("suppliers:supplier_list")

    return render(request, "suppliers/supplier_form.html", {
        "form": form,
        "page_title": "Edit Supplier",
    })


@login_required
def supplier_delete(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)

    if request.method == "POST":
        name = supplier.name
        try:
            supplier.delete()
            messages.success(request, f"{name} deleted successfully.")
        except ProtectedError:
            messages.error(request, "This supplier has linked records and cannot be deleted.")
        return redirect("suppliers:supplier_list")

    return render(request, "suppliers/supplier_confirm_delete.html", {
        "supplier": supplier,
    })
