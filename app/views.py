from django.shortcuts import redirect, render
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.http import JsonResponse
from django.db.models import F
import pandas as pd

from . models import Student,Class_room,Education,Documents,Marksheet, StudentFees
import re

from . import models

# Create your views here.

def get_class_number(class_name):
    """
    Extract first valid class number from class_name
    Supports class 1 to 99 automatically
    """
    match = re.search(r'\b([1-9][0-9]?)\b', class_name)
    if match:
        return int(match.group(1))
    return None


def login_user(request):
    if request.method=='POST':
        username=request.POST.get('username')
        password=request.POST.get('password')

        user=authenticate(request,username=username,password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request,'Invalid user ')

    return render(request,'pages/login.html')

@login_required(login_url='login_user')
def dashboard(request):
    data=Student.objects.all()
    all_count=data.count()

    data1=Class_room.objects.all()
    # print(count)
    # class_8=Student.objects.filter(class_id='class 8')
    # print(class_8)
    context={
        'all_count':all_count,
        'data1':data1
    }
    return render(request,'pages/dashboard.html',context)


@login_required(login_url='login_user')
def add(request):
    class_data=Class_room.objects.all()
    if request.method=='POST':
        first=request.POST.get('f_name')
        midle=request.POST.get('m_name')
        last=request.POST.get('l_name')
        dob=request.POST.get('dob')
        gender=request.POST.get('gender')
        age=request.POST.get('age')
        phone=request.POST.get('phone')
        email=request.POST.get('email')
        addmission_date=request.POST.get('addmission')
        class_selected=request.POST.get('class_id')
        p_address=request.POST.get('p_adress')
        r_address=request.POST.get('r_address')

        class_obj=Class_room.objects.get(id=class_selected)
        students=Student.objects.create(
            f_name=first,
            m_name=midle,
            l_name=last,
            dob=dob,
            gender=gender,
            age=age,
            phone=phone,
            email=email,
            addmission=addmission_date,
            class_id=class_obj,
            p_adress=p_address,
            r_address=r_address
        )
        Education.objects.create(
            student=students,
            school_name=request.POST.get('school_name'),
            college_name=request.POST.get('college_name')
        )
        Documents.objects.create(
            student=students,
            photo=request.FILES.get('student_photo'),
            aadhaar=request.FILES.get('aadhaar_image'),
            sign=request.FILES.get('signature_image')
        )
        class_number = get_class_number(class_obj.class_name)

        if class_number and class_number > 10:
            for i in range(10, class_number):
                file = request.FILES.get(f"marksheet_{i}")
                if file:
                    Marksheet.objects.create(
                    student=students,
                    class_level=i,
                    marksheet=file
                )

        return redirect('dashboard')
    context={
        'class_data':class_data
    }
    return render(request,'pages/add.html',context)

def logout_user(request):
    logout(request)
    return redirect('login_user')


@login_required(login_url='login_user')
def listall(request):
    return render(request, 'pages/listall.html')

@login_required(login_url='login_user')
def students_data(request):
    data = Student.objects.select_related('class_id').values(
        'id',
        'f_name',
        'm_name',
        'l_name',
        'dob',
        'gender',
        'age',
        'phone',
        'email',
        'addmission',
        'p_adress',
        'r_address',
        class_name=F('class_id__class_name')
    )
    return JsonResponse(list(data), safe=False)

@login_required(login_url='login_user')
def students_delete(request,id):
    student=Student.objects.filter(id=id).first()
    student.delete()
    return redirect('listall')

@login_required(login_url='login_user')
def students_update(request,id):
    student=Student.objects.filter(id=id).first()
    class_obj=Class_room.objects.all()
    if request.method=='POST':
        first=request.POST.get('f_name')
        midle=request.POST.get('m_name')
        last=request.POST.get('l_name')
        dob=request.POST.get('dob')
        gender=request.POST.get('gender')
        age=request.POST.get('age')
        phone=request.POST.get('phone')
        email=request.POST.get('email')
        addmission_date=request.POST.get('addmission')
        class_selected=request.POST.get('class_id')
        p_address=request.POST.get('p_adress')
        r_address=request.POST.get('r_address')

        student.f_name=first
        student.m_name=midle
        student.l_name=last
        student.dob=dob
        student.gender=gender
        student.age=age
        student.phone=phone
        student.email=email
        student.addmission=addmission_date
        student.class_id=Class_room.objects.get(id=class_selected)
        student.p_adress=p_address
        student.r_address=r_address

        student.save()
        return redirect('listall')

    context={
        'student':student,
        'class_obj':class_obj
    } 

    return render(request,'pages/update.html',context)

@login_required(login_url='login_user')
def excel_add(request):
    if request.method == "POST":

        excel_file = request.FILES.get("excel_file")

        if not excel_file:
            messages.error(request, "Please upload an Excel file")
            return redirect("import_students")

        try:
            df = pd.read_excel(excel_file)

            for _, row in df.iterrows():

                # 🔹 CLASS OBJECT (ForeignKey)
                class_obj = Class_room.objects.filter(
                    class_name=row["class_name"]
                ).first()

                if not class_obj:
                    continue  # agar class nahi mili to skip

                # 🔹 STUDENT CREATE
                Student.objects.create(
                    f_name=row["f_name"],
                    m_name=row.get("m_name", ""),
                    l_name=row["l_name"],
                    dob=row["dob"],
                    gender=row["gender"],
                    age=row["age"],
                    phone=str(row["phone"]),
                    email=row["email"],
                    addmission=row["addmission"],
                    class_id=class_obj,
                    p_adress=row["p_adress"],
                    r_address=row["r_address"],
                )

            messages.success(request, "Students imported successfully!")
            return redirect("listall")

        except Exception as e:
            messages.error(request, f"Error: {e}")
            return redirect("import_students")

    return render(request,'pages/excel.html')

@login_required(login_url='login_user')
def fees(request):
    students = Student.objects.select_related('class_id')
    classes = Class_room.objects.all()

    if request.method == "POST":
        student_id = request.POST.get("student_id")
        paid_amount = int(request.POST.get("paid_amount"))
        payment_mode = request.POST.get("payment_mode")

        # ✅ Student object
        student = Student.objects.get(id=student_id)

        # ✅ CLASS ALWAYS FROM STUDENT
        class_room = student.class_id

        total_fees = class_room.fees
        balance_amount = total_fees - paid_amount

        StudentFees.objects.create(
            student=student,
            class_room=class_room,
            total_fees=total_fees,
            paid_amount=paid_amount,
            balance_amount=balance_amount,
            payment_mode=payment_mode
        )

        return redirect("dashboard")


    context={
        'student':students,
        'classes':classes
    }
    return render(request,'pages/fees.html',context)

@login_required(login_url='login_user')
def fees_view(request):
    return render(request,'pages/feeslist.html')

@login_required(login_url='login_user')
def fees_data(request):
    data = StudentFees.objects.select_related(
        "student", "class_room"
    ).values(
        "id",
        "total_fees",
        "paid_amount",
        "balance_amount",
        "payment_mode",
        "paid_date",
        student_name=F("student__f_name"),
        student_last=F("student__l_name"),
        class_name=F("class_room__class_name"),
    )
    return JsonResponse(list(data), safe=False)


