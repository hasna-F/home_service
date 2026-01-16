from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils import timezone
from .forms import (
    CustomerRegisterForm, 
    WorkerRegistrationForm,
    LoginForm
)
from .models import Worker ,ServiceRequest,Service
from django.views.generic import ListView
import razorpay
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt

def homepage(request):
    return render(request, "home.html")


# ------------ CUSTOMER REGISTER -------------
class CustomerRegisterView(View):
    def get(self, request):
        form = CustomerRegisterForm()
        return render(request, "customer_register.html", {"form": form})

    def post(self, request):
        form = CustomerRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password"])
            user.save()

            messages.success(request, "Customer registered successfully.")
            return redirect("customer_login")

        return render(request, "customer_register.html", {"form": form})


# ------------ WORKER REGISTER ------------#

class WorkerRegisterView(View):
    template_name = "worker_register.html"

    def get(self, request):
        form = WorkerRegistrationForm()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = WorkerRegistrationForm(request.POST, request.FILES)

        if form.is_valid():

            # Get user fields from cleaned_data
            username = form.cleaned_data["username"]
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password"]

            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
            )

            # Create worker profile
            worker = form.save(commit=False)
            worker.user = user
            worker.email = email  # Save email in worker table also
            worker.save()

            messages.success(request, "Worker registered successfully!")
            return redirect("worker_login")

        messages.error(request, "Please correct the errors below.")
        return render(request, self.template_name, {"form": form})



# ------------ CUSTOMER LOGIN -------------
class CustomerLoginView(View):
    def get(self, request):
        form = LoginForm()
        return render(request, "customer_login.html", {"form": form})

    def post(self, request):
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                username=form.cleaned_data["username"],
                password=form.cleaned_data["password"]
            )
            if user:
                login(request, user)
                return redirect("homepage")

        messages.error(request, "Invalid login")
        return render(request, "customer_login.html", {"form": form})


# ------------ WORKER LOGIN -------------
class WorkerLoginView(View):
    def get(self, request):
        form = LoginForm()
        return render(request, "worker_login.html", {"form": form})

    def post(self, request):
        form = LoginForm(request.POST)

        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]

            user = authenticate(username=username, password=password)

            if user:
                worker = Worker.objects.filter(user=user).first()

                # Check if worker exists and is approved
                if worker:
                    if worker.is_approved:
                        login(request, user)
                        return redirect("worker_dashboard")
                    else:
                        messages.error(request, "Your account is not approved by admin yet.")
                        return render(request, "worker_login.html", {"form": form})

                else:
                    messages.error(request, "You are not registered as a worker.")
                    return render(request, "worker_login.html", {"form": form})

        # Invalid credentials
        messages.error(request, "Invalid username or password.")
        return render(request, "worker_login.html", {"form": form})

# ------------ LOGOUT -------------
class LogoutView(View):
    def get(self, request):
        logout(request)
        return redirect("homepage")





class WorkerDashboardView(LoginRequiredMixin, TemplateView):
    template_name = "worker_dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        worker = Worker.objects.get(user=self.request.user)
        requests = ServiceRequest.objects.filter(worker=worker)
        context["requests"] = requests
        return context

# views.py
from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from .models import Service, ServiceRequest, Worker
from django.utils import timezone

# --------------------------
# Customer Dashboard
# --------------------------
class CustomerDashboardView(LoginRequiredMixin, View):
    def get(self, request):
        # All available services
        services = Service.objects.all()
        # All service requests of the logged-in customer
        requests = ServiceRequest.objects.filter(customer=request.user).exclude(status='cancelled').order_by('-request_date')
        context = {
            "services": services,
            "requests": requests
        }
        return render(request, "customer_dashboard.html", context)


# --------------------------
# Request a Service
# --------------------------
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from .models import Service, ServiceRequest, Worker
from django.utils import timezone
from django.conf import settings
import razorpay

# Razorpay client




class RequestServiceView(LoginRequiredMixin, View):
    login_url = 'customer_login'

    def get(self, request, service_id):
        service = get_object_or_404(Service, id=service_id)
        # Only show approved workers for this service's designation
        workers = Worker.objects.filter(is_approved=True)
        return render(request, "request_service.html", {
            "service": service,
            "workers": workers
        })

    def post(self, request, service_id):
        service = get_object_or_404(Service, id=service_id)
        worker_id = request.POST.get("worker")
        customer_address = request.POST.get("customer_address")
        preferred_date = request.POST.get("preferred_date")
        preferred_time = request.POST.get("preferred_time")
        description = request.POST.get("description")

        worker = get_object_or_404(Worker, id=worker_id)

        # Save service request WITHOUT payment
        ServiceRequest.objects.create(
            customer=request.user,
            worker=worker,
            service=service,
            customer_address=customer_address,
            preferred_date=preferred_date,
            preferred_time=preferred_time,
            description=description,
            request_date=timezone.now(),
            status="pending",  # request submitted but not yet accepted
            is_paid=False ,     # payment not done yet
                     
        )

        messages.success(request, f"Service request for {service.name} submitted successfully!")
        return redirect("customer_dashboard")
    
client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

class PayServiceView(View):
    def get(self, request, request_id):
        service_request = get_object_or_404(ServiceRequest, id=request_id, customer=request.user)
        if service_request.is_paid:
            return redirect("customer_dashboard")

        amount = int(service_request.service.price * 100)  # in paise
        razorpay_order = client.order.create(dict(amount=amount, currency="INR", payment_capture="1"))

        # Save the order id to the request
        service_request.razorpay_order_id = razorpay_order['id']
        service_request.save()

        context = {
            "service_request": service_request,
            "order": razorpay_order,
            "RAZORPAY_KEY_ID": settings.RAZORPAY_KEY_ID
        }
        return render(request, "payment.html", context)

# --------------------------
# Give Feedback
# --------------------------
class FeedbackView(LoginRequiredMixin, View):
    def get(self, request, request_id):
        service_request = get_object_or_404(ServiceRequest, id=request_id, customer=request.user)
        return render(request, "feedback.html", {"request_obj": service_request})

    def post(self, request, request_id):
        service_request = get_object_or_404(ServiceRequest, id=request_id, customer=request.user)
        rating = request.POST.get("rating")
        feedback = request.POST.get("feedback")
        service_request.rating = rating
        service_request.feedback = feedback
        service_request.save()
        messages.success(request, "Feedback submitted successfully!")
        return redirect("customer_dashboard")

class WorkerFeedbackListView(LoginRequiredMixin, View):
    def get(self, request):
        worker = Worker.objects.get(user=request.user)

        feedbacks = ServiceRequest.objects.filter(
            worker=worker,
            rating__isnull=False  # Only show completed rated jobs
        )

        return render(request, "worker_feedbacks.html", {"feedbacks": feedbacks})

# --------------------------
# Worker Profile View
# --------------------------
class WorkerProfileView(LoginRequiredMixin, View):
    def get(self, request, worker_id):
        worker = get_object_or_404(Worker, id=worker_id)
        return render(request, "worker_profile.html", {"worker": worker})


class WorkerEditProfileView(LoginRequiredMixin, View):
    def get(self, request):
        worker = request.user.worker
        return render(request, "worker_edit_profile.html", {"worker": worker})

    def post(self, request):
        worker = request.user.worker

        worker.full_name = request.POST.get("full_name")
        worker.email = request.POST.get("email")
        worker.contact = request.POST.get("contact")
        worker.address = request.POST.get("address")

        if request.FILES.get("photo"):
            worker.photo = request.FILES["photo"]

        worker.save()
        messages.success(request, "Profile updated successfully!")
        return redirect("worker_profile", worker.id)


class CustomerServicesView(ListView):
    model = Service
    template_name = "customer_services.html"
    context_object_name = "services"


class PaymentSuccessView(View):
    def post(self, request):
        payment_id = request.POST.get("razorpay_payment_id")
        order_id = request.POST.get("razorpay_order_id")

        service_request = get_object_or_404(ServiceRequest, razorpay_order_id=order_id)
        service_request.is_paid = True
        service_request.razorpay_payment_id = payment_id
        service_request.status = "accepted"
        service_request.save()

        messages.success(request, f"Payment successful for {service_request.service.name}!")
        return redirect("customer_dashboard")
    
class WorkerDashboardView(LoginRequiredMixin, View):
    login_url = 'worker_login'

    def get(self, request):
        worker = get_object_or_404(Worker, user=request.user)
        requests = ServiceRequest.objects.filter(worker=worker).exclude(status="completed").order_by('-request_date')
        return render(request, "worker_dashboard.html", {"requests": requests})
    
class MarkRequestCompletedView(LoginRequiredMixin, View):
    login_url = 'worker_login'

    def post(self, request, request_id):
        service_request = get_object_or_404(ServiceRequest, id=request_id, worker__user=request.user)
        service_request.status = "completed"
        service_request.completed_at = timezone.now()
        service_request.save()
        messages.success(request, "You have marked the service as completed.")
        return redirect("worker_dashboard")

class CustomerCancelRequestView(LoginRequiredMixin, View):
    def post(self, request, pk):
        req = get_object_or_404(ServiceRequest, id=pk, customer=request.user)
        if req.status in ["pending", "accepted"] and not req.is_paid:
            req.status = "cancelled"
            req.save()
        return redirect("customer_dashboard")