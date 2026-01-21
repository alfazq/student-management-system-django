from django.contrib import admin
from . models import Class_room,Student,Documents,Marksheet,Education,StudentFees

# Register your models here.
admin.site.register(Class_room)
admin.site.register(Student)
admin.site.register(Documents)
admin.site.register(Marksheet)
admin.site.register(Education)
admin.site.register(StudentFees)