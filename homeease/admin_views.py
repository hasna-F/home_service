from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from django.db.models import Sum, F
from .models import Worker, Service, ServiceRequest
from django.contrib.auth.models import User


# -------------------------------
# Admin check decorator
# -------------------------------
def admin_required(view_func):
    return user_passes_test(lambda u: u.is_superuser, login_url='customer_login')(view_func)

# -------------------------------
# Admin Dashboard
# -------------------------------
@admin_required
def admin_dashboard(request):
    total_workers = Worker.objects.count()
    
    total_customers = User.objects.filter(is_superuser=False).exclude(worker__isnull=False).count()
    total_services = Service.objects.count()
    total_bookings = ServiceRequest.objects.count()
    
    total_revenue = ServiceRequest.objects.filter(is_paid=True).aggregate(
        total=Sum(F('service__price'))
    )['total'] or 0

    pending_payouts = ServiceRequest.objects.filter(worker_paid=False, worker_amount__isnull=False).aggregate(
        total=Sum('worker_amount')
    )['total'] or 0

    context = {
        "total_workers": total_workers,
        "total_customers": total_customers,
        "total_services": total_services,
        "total_bookings": total_bookings,
        "total_revenue": total_revenue,
        "pending_payouts": pending_payouts,
    }
    return render(request, "admin/dashboard.html", context)

# -------------------------------
# Workers Management
# -------------------------------
@admin_required
def admin_workers(request):
    workers = Worker.objects.all()
    return render(request, "admin/workers.html", {"workers": workers})

@admin_required
def approve_worker(request, id):
    worker = get_object_or_404(Worker, id=id)
    worker.is_approved = True
    worker.save()
    messages.success(request, f"Worker {worker.user.username} approved successfully!")
    return redirect("admin_workers")
@admin_required
def reject_worker(request, id):
    worker = get_object_or_404(Worker, id=id)
    if not worker.is_approved:
        worker.delete()
        messages.success(request, f"Worker {worker.user.username} has been rejected and removed!")
    else:
        messages.error(request, f"Cannot reject an already approved worker.")
    return redirect("admin_workers")
# -------------------------------
# Customers Management
# -------------------------------
@admin_required
def admin_customers(request):
    customers = User.objects.filter(is_superuser=False).exclude(worker__isnull=False)
    return render(request, "admin/customers.html", {"customers": customers})

# -------------------------------
# Services Management
# -------------------------------
@admin_required
def admin_services(request):
    services = Service.objects.all()
    return render(request, "admin/services.html", {"services": services})


@admin_required
def delete_service(request, id):from .forms import ServiceForm
@admin_required
def add_service(request):
    if request.method == "POST":
        name = request.POST.get("name")
        description = request.POST.get("description")
        price = request.POST.get("price")
        image = request.FILES.get("image")

        Service.objects.create(
            name=name,
            description=description,
            price=price,
            image=image
        )
        messages.success(request, f"Service {name} added successfully!")
        return redirect("admin_services")

    return render(request, "admin/add_service.html")

@admin_required
def edit_service(request, id):
    service = get_object_or_404(Service, id=id)
    worker_types = ["Electrician","Plumber","Carpenter","Painter","AC Technician","Mechanic","House Cleaner"]

    if request.method == "POST":
        service.name = request.POST.get("name")
        service.description = request.POST.get("description")
        service.price = request.POST.get("price")
        if request.FILES.get("image"):
            service.image = request.FILES.get("image")
        service.save()
        messages.success(request, f"Service {service.name} updated successfully!")
        return redirect("admin_services")

    return render(request, "admin/edit_service.html", {"service": service, "worker_types": worker_types})


    service = get_object_or_404(Service, id=id)
    service.delete()
    messages.success(request, f"Service {service.name} deleted successfully!")
    return redirect("admin_services")

# -------------------------------
# Bookings Management
# -------------------------------
@admin_required
def admin_bookings(request):
    bookings = ServiceRequest.objects.all().order_by("-request_date")
    return render(request, "admin/bookings.html", {"bookings": bookings})

# -------------------------------
# Payments Management
# -------------------------------
@admin_required
def admin_payments(request):
    payments = ServiceRequest.objects.filter(is_paid=True)
    return render(request, "admin/payments.html", {"payments": payments})

@admin_required
def mark_worker_paid(request, id):
    job = get_object_or_404(ServiceRequest, id=id)
    job.worker_paid = True
    job.save()
    messages.success(request, f"Worker {job.worker.user.username} marked as paid for booking {job.id}.")
    return redirect("admin_payments")
