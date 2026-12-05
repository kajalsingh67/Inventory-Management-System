from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404

from customers.models import Customer
from customers.forms import CustomerForm


@login_required
def customer_list(request):
    customers = Customer.objects.all()
    search = request.GET.get("q", "").strip()

    if search:
        customers = customers.filter(
            Q(name__icontains=search) |
            Q(email__icontains=search) |
            Q(phone__icontains=search) |
            Q(tax_number__icontains=search)
        )

    paginator = Paginator(customers, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "customers/customer_list.html", {
        "page_obj": page_obj,
        "search": search,
    })


@login_required
def customer_create(request):
    form = CustomerForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        customer = form.save()
        messages.success(request, f"{customer.name} added successfully.")
        return redirect("customers:customer_list")

    return render(request, "customers/customer_form.html", {
        "form": form,
        "page_title": "Add Customer",
    })


@login_required
def customer_update(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    form = CustomerForm(request.POST or None, instance=customer)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Customer updated successfully.")
        return redirect("customers:customer_list")

    return render(request, "customers/customer_form.html", {
        "form": form,
        "page_title": "Edit Customer",
    })


@login_required
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)

    if request.method == "POST":
        name = customer.name
        try:
            customer.delete()
            messages.success(request, f"{name} deleted successfully.")
        except ProtectedError:
            messages.error(request, "This customer has linked records and cannot be deleted.")
        return redirect("customers:customer_list")

    return render(request, "customers/customer_confirm_delete.html", {
        "customer": customer,
    })


@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    return render(request, "customers/customer_detail.html", {
        "customer": customer,
    })
