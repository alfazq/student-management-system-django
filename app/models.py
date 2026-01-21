from django.db import models

# Create your models here.

def marksheet_upload_path(instance, filename):
    return f"marksheets/class_{instance.class_level}/{filename}"

class Class_room(models.Model):
    class_name=models.CharField()
    fees=models.IntegerField()
    mode=models.CharField(default='Offline')

    def __str__(self):
        return f'{self.class_name}'

class Student(models.Model):
    f_name=models.CharField()
    m_name=models.CharField()
    l_name=models.CharField()
    dob=models.DateField()
    gender=models.CharField()
    age=models.IntegerField()
    phone=models.CharField()
    email=models.EmailField()
    addmission=models.DateField()
    class_id=models.ForeignKey(Class_room,on_delete=models.CASCADE,related_name='student')
    p_adress=models.TextField()
    r_address=models.TextField()

    def __str__(self):
        return f'{self.f_name}'
    

class Education(models.Model):
    student = models.OneToOneField(Student, on_delete=models.CASCADE)
    school_name = models.CharField(max_length=200)
    college_name = models.CharField(max_length=200, blank=True, null=True)

    def __str__(self):
        return f"Education of {self.student}"
    
class Marksheet(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    class_level = models.IntegerField()  # 10, 11, 12, etc.
    marksheet = models.FileField(upload_to=marksheet_upload_path)

    def __str__(self):
        return f"{self.student} - Class {self.class_level}"


class Documents(models.Model):
    student = models.OneToOneField(Student, on_delete=models.CASCADE)
    photo = models.ImageField(upload_to="documents/photo/")
    aadhaar = models.ImageField(upload_to="documents/aadhaar/")
    sign = models.ImageField(upload_to="documents/sign/")

    def __str__(self):
        return f'{self.student}'

class StudentFees(models.Model):

    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    class_room = models.ForeignKey(Class_room, on_delete=models.CASCADE)

    total_fees = models.IntegerField()
    paid_amount = models.IntegerField()
    balance_amount = models.IntegerField()

    payment_mode = models.CharField(max_length=20)  # 👈 simple text
    paid_date = models.DateField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.balance_amount = int(self.total_fees) - int(self.paid_amount)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student} - {self.class_room}"