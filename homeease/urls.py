# from django.urls import path
# from .views import *
# from django.conf import settings
# from django.conf.urls.static import static

# urlpatterns = [
    
#     path('', homepage, name="homepage"),

#     path('customer/register/', CustomerRegisterView.as_view(), name='customer_register'),
#     path('worker/register/', WorkerRegisterView.as_view(), name='worker_register'),
#     path('customer/login/', CustomerLoginView.as_view(), name='customer_login'),
#     path('worker/login/', WorkerLoginView.as_view(), name='worker_login'),
#     path('logout/', LogoutView.as_view(), name='logout'),
#     path("worker/dashboard/", WorkerDashboardView.as_view(), name="worker_dashboard"),
#     path('customer-dashboard/', CustomerDashboardView.as_view(), name='customer_dashboard'),
#     path('give-feedback/<int:request_id>/', FeedbackView.as_view(), name='give_feedback'),
#     path('customer/services/', CustomerServicesView.as_view(), name='services_page'),
#     path('payment/success/', PaymentSuccessView.as_view(), name='payment_success'),
#     path("request-service/<int:service_id>/", RequestServiceView.as_view(), name="request_service"),
#     path("pay-service/<int:request_id>/", PayServiceView.as_view(), name="pay_service"),
#     path('worker/complete/<int:request_id>/', MarkRequestCompletedView.as_view(), name='mark_completed'),
#     path('customer/cancel-request/<int:pk>/', CustomerCancelRequestView.as_view(), name='customer_cancel_request'),
#     path("worker/feedbacks/", WorkerFeedbackListView.as_view(), name="worker_feedbacks"),
#     path("worker/<int:worker_id>/profile/", WorkerProfileView.as_view(), name="worker_profile"),
#     path("worker/profile/edit/", WorkerEditProfileView.as_view(), name="worker_edit_profile"),



# ] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


from django.urls import path
from .views import *
from . import admin_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # -------------------
    # HOME
    # -------------------
    path('', homepage, name="homepage"),

    # -------------------
    # CUSTOMER
    # -------------------
    path('customer/register/', CustomerRegisterView.as_view(), name='customer_register'),
    path('customer/login/', CustomerLoginView.as_view(), name='customer_login'),
    path('customer-dashboard/', CustomerDashboardView.as_view(), name='customer_dashboard'),
    path('customer/services/', CustomerServicesView.as_view(), name='services_page'),
    path('request-service/<int:service_id>/', RequestServiceView.as_view(), name='request_service'),
    path('customer/cancel-request/<int:pk>/', CustomerCancelRequestView.as_view(), name='customer_cancel_request'),
    path('give-feedback/<int:request_id>/', FeedbackView.as_view(), name='give_feedback'),
    path('payment/success/', PaymentSuccessView.as_view(), name='payment_success'),
    path('pay-service/<int:request_id>/', PayServiceView.as_view(), name='pay_service'),

    # -------------------
    # WORKER
    # -------------------
    path('worker/register/', WorkerRegisterView.as_view(), name='worker_register'),
    path('worker/login/', WorkerLoginView.as_view(), name='worker_login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('worker/dashboard/', WorkerDashboardView.as_view(), name='worker_dashboard'),
    path('worker/profile/edit/', WorkerEditProfileView.as_view(), name='worker_edit_profile'),
    path('worker/<int:worker_id>/profile/', WorkerProfileView.as_view(), name='worker_profile'),
    path('worker/complete/<int:request_id>/', MarkRequestCompletedView.as_view(), name='mark_completed'),
    path('worker/feedbacks/', WorkerFeedbackListView.as_view(), name='worker_feedbacks'),

    # -------------------
    # ADMIN
    # -------------------
    # In homeease/urls.py
# Use 'super-admin' or 'dashboard' instead of 'admin'
path('super-admin/dashboard/', admin_views.admin_dashboard, name="admin_dashboard"),
path('super-admin/workers/', admin_views.admin_workers, name="admin_workers"),
path('super-admin/workers/approve/<int:id>/', admin_views.approve_worker, name="approve_worker"),
path('super-admin/workers/reject/<int:id>/', admin_views.reject_worker, name="reject_worker"),
path('super-admin/customers/', admin_views.admin_customers, name="admin_customers"),
path('super-admin/services/', admin_views.admin_services, name="admin_services"),
path('super-admin/services/add/', admin_views.add_service, name="add_service"),
path('super-admin/services/edit/<int:id>/', admin_views.edit_service, name="edit_service"),
path('super-admin/services/delete/<int:id>/', admin_views.delete_service, name="delete_service"),
path('super-admin/bookings/', admin_views.admin_bookings, name="admin_bookings"),
path('super-admin/payments/', admin_views.admin_payments, name="admin_payments"),
path('super-admin/payments/worker-paid/<int:id>/', admin_views.mark_worker_paid, name="mark_worker_paid"),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)







