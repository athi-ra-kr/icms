from django.urls import path
from .import views

urlpatterns=[
    path('',views.log,name='log'),
    path('admindashboard/', views.admindashboard, name='admindashboard'),
    path('institutedashboard/', views.institutedashboard, name='institutedashboard'),
    path('studentdashboard/', views.studentdashboard, name='studentdashboard'),
    path('institution_list/', views.institution_list, name='institution_list'),
    path('add_institution/', views.add_institution, name='add_institution'),
    path('edit_institution/<int:pk>/', views.edit_institution, name='edit_institution'),
    path('delete/<int:pk>/', views.delete_institution, name='delete_institution'),
    path('api/institutes/count/', views.institution_count),
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.student_add, name='student_add'),
    path('students/edit-password/<int:pk>/', views.edit_password, name='edit_password'),
    # path('students/delete/<int:pk>/', views.student_delete, name='student_delete'),
    path('goodsandservicetax/', views.goodsandservicetax, name='goodsandservicetax'),
    path('course/', views.course_overview, name='course_overview'),
    path('gov/', views.gov, name='gov'),
    path('course/topic/<int:topic_id>/', views.course_topic_detail, name='course_topic_detail'),
    path('gstq/', views.gstq, name='gstq'),
    # Registration step 1 - Initial form
    path('register/', views.registration_step1, name='registration_step1'),
    # Registration step 2 - OTP verification
    path('register/verify/', views.registration_step2, name='registration_step2'),
    # Registration success page
    path('register/success/', views.registration_success, name='registration_success'),
    # AJAX endpoints
    path('api/get-districts/', views.get_districts, name='get_districts'),
    path('api/resend-otp/', views.resend_otp, name='resend_otp'),
    path('trn/', views.trn_page, name='trn_page'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('resend-otp/', views.resend_otp, name='resend_otp'),
    path('gstdashboard/', views.gst_dashboard, name='gst_dashboard'),
    path('registration_form/', views.registration_form, name='registration_form'),
    path('course1/', views.course_overview1, name='course_overview1'),
    path('course1/topic/<int:topic_id>/', views.course_topic_detail1, name='course_topic_detail1'),
    path('gov1/', views.gov1, name='gov1'),
    path('NIL_Return_Filinglog/', views.NIL_Return_Filinglog, name='NIL_Return_Filinglog'),
    path('trn_dashboard/', views.trn_dashboard, name='trn_dashboard'),
    path('gst_ledger_dashboard/', views.gst_ledger_dashboard, name='gst_ledger_dashboard'),
    path('file-returns/', views.file_returns, name='file_returns'),
    path('returns/gstr1/', views.gstr1_summary, name='gstr1_summary'),
    path('gst_outward_supplies/', views.gst_outward_supplies, name='gst_outward_supplies'),
    path('file-gstr1/', views.file_gstr1, name='file_gstr1'),
    path('gstr3b_return/', views.gstr3b_return, name='gstr3b_return'),
    path('gstr3b_filing/', views.gstr3b_filing, name='gstr3b_filing'),
    path('course2/', views.course_overview2, name='course_overview2'),
    path('course2/topic/<int:topic_id>/', views.course_topic_detail2, name='course_topic_detail2'),
    path('gov2/', views.gov2, name='gov2'),
    path('NIL_Return_Filinglog1/', views.NIL_Return_Filinglog1, name='NIL_Return_Filinglog1'),
    path('trn_dashboard1/', views.trn_dashboard1, name='trn_dashboard1'),
    path('gst_ledger_dashboard1/', views.gst_ledger_dashboard1, name='gst_ledger_dashboard1'),
    path('file-returns1/', views.file_returns1, name='file_returns1'),
    path('register1/success/', views.registration_success1, name='registration_success1'),
    path('returns1/gstr1/', views.gstr1_summary1, name='gstr1_summary1'),
    path('gstr_b2b_invoices/', views.gstr_b2b_invoices, name='gstr_b2b_invoices'),
    path('gstinvoiceform/', views.gstinvoiceform, name='gstinvoiceform'),
    path('invoice_listing/', views.invoice_listing, name='invoice_listing'),
    path('gstr_b2b_invoices1/', views.gstr_b2b_invoices1, name='gstr_b2b_invoices1'),
    path('invoices/b2cl-entry/', views.b2cl_invoice_entry_view, name='b2cl_invoice_entry'),
    path('summary_page/', views.summary_page, name='summary_page'),
    path('gstr_3b/', views.gstr_3b, name='gstr_3b'),
    path('gstr3b_filing_portal/', views.gstr3b_filing_porta1, name='gstr3b_filing_portal'),
    path('gst_payment_interface/', views.gst_payment_interface, name='gst_payment_interface'),
    path('logout/', views.user_logout, name='logout'),
    path('page3b/', views.page3b, name='page3b'),


]
    



