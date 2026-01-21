from django.urls import include, path

from . import views

urlpatterns=[
    path("",views.login_user,name='login_user'),
    path("dashboard",views.dashboard,name='dashboard'),
    path('add',views.add,name='add'),
    path('logout_user',views.logout_user,name='logout_user'),
    path('listall',views.listall,name='listall'),
    path('students/data/', views.students_data, name='students_data'),
    path('students_delete/<int:id>/', views.students_delete, name='students_delete'),
    path('students_update/<int:id>/', views.students_update, name='students_update'),
    path('excel_add', views.excel_add, name='excel_add'),
    path('fees', views.fees, name='fees'),
    path("fees_view", views.fees_view, name="fees_view"),
    path("fees_data", views.fees_data, name="fees_data"),
]