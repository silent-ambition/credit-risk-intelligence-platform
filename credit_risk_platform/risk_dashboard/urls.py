from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('borrowers/', views.borrower_list, name='borrower_list'),
    path('borrowers/new/', views.borrower_create, name='borrower_create'),
    path('loans/', views.loan_list, name='loan_list'),
    path('loan/<int:pk>/', views.loan_detail, name='loan_detail'),
    path('loan/new/', views.loan_create, name='loan_create'),
    path('loan/<int:pk>/update/', views.loan_update, name='loan_update'),
    path('loan/<int:pk>/delete/', views.loan_delete, name='loan_delete'),
    path('payments/', views.payment_list, name='payment_list'),
    path('payments/<int:pk>/', views.payment_detail, name='payment_detail'),
    path('payments/new/', views.payment_create, name='payment_create'),
    path('payments/<int:pk>/update/', views.payment_update, name='payment_update'),
    path('payments/<int:pk>/delete/', views.payment_delete, name='payment_delete'),
    path('loans/<int:loan_id>/payments/new/', views.payment_create, name='payment_create_for_loan'),
    path('report/', views.report, name='report'),
]