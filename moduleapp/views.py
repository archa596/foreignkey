from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.http import JsonResponse
from .models import CustomUser, Teacher, Student
import re
import random
import string
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings


def home(request):
    return render(request, 'home.html')





def login_view(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:

            login(request, user)

            # ADMIN
            if user.is_superuser:
                return redirect('admin_dashboard')

            # TEACHER
            elif user.user_type == '2':
                if user.status == 1:
                    return redirect('teacher_dashboard')
                else:
                    messages.error(request, "Wait for admin approval")
                    return redirect('login')

            # STUDENT
            elif user.user_type == '3':
                if user.status == 1:
                    return redirect('student_dashboard')
                else:
                    messages.error(request, "Wait for admin approval")
                    return redirect('login')

        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'login.html')
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.contrib import messages
from django.conf import settings
import random
import string

from .models import CustomUser


def generate_password():
    chars = string.ascii_letters + string.digits + "@#$!"
    return ''.join(random.choice(chars) for _ in range(8))


from django.contrib.auth.decorators import login_required
from .models import CustomUser

@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('login')

    page = request.GET.get('page', 'dashboard')

    users = CustomUser.objects.filter(
        user_type__in=['2', '3']
    )

    pending_count = users.filter(status=0).count()

    context = {
        'page': page,
        'users': users,
        'pending_count': pending_count,
        'total_teachers': users.filter(user_type='2', status=1).count(),
        'total_students': users.filter(user_type='3', status=1).count(),
    }

    return render(request, 'admin_dashboard.html', context)





@login_required
def approve_user(request, id):
    user = get_object_or_404(CustomUser, id=id)

    password = generate_password()
    user.set_password(password)
    user.status = 1
    user.save()

    # Mail (safe – console)
    send_mail(
        subject='Account Approved',
        message=f"""
Hello {user.username},

Your account has been approved.

Username: {user.username}
Password: {password}

Please login and change your password.
""",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],  
        fail_silently=True
    )

    messages.success(request, 'User approved successfully')
    return redirect('/admin-dashboard/?page=approve')


@login_required
def disapprove_user(request, id):
    user = get_object_or_404(CustomUser, id=id)

   
    send_mail(
        subject='Account Disapproved',
        message=f"""
Hello {user.username},

We regret to inform you that your account request has been disapproved by the admin.

If you believe this was a mistake, please contact support.

Thank you.
""",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=True
    )

    # Now delete user
    user.delete()

    messages.error(request, 'User disapproved')
    return redirect('/admin-dashboard/?page=approve')










# =========================
# TEACHER SIGNUP
# =========================
def teacher_signup(request):

    if request.method == 'POST':

        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        age = request.POST.get('age')
        phone = request.POST.get('phone')
        course = request.POST.get('course')
        image = request.FILES.get('image')

        # ---------- FIRST NAME ----------
        if not re.match(r'^[A-Za-z]{2,20}$', first_name):
            messages.error(request, "Invalid first name")
            return redirect('teacher_signup')

        # ---------- LAST NAME ----------
        if not re.match(r'^[A-Za-z]{1,20}$', last_name):
            messages.error(request, "Invalid last name")
            return redirect('teacher_signup')

        # ---------- USERNAME ----------
        if not re.match(r'^[A-Za-z0-9_]{4,15}$', username):
            messages.error(request, "Invalid username format")
            return redirect('teacher_signup')

        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('teacher_signup')

        # ---------- EMAIL ----------
        if not re.match(r'^\S+@\S+\.\S+$', email):
            messages.error(request, "Invalid email")
            return redirect('teacher_signup')

        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect('teacher_signup')

        # ---------- AGE ----------
        try:
            age = int(age)
            if age < 18 or age > 80:
                messages.error(request, "Age must be between 18 and 80")
                return redirect('teacher_signup')
        except:
            messages.error(request, "Invalid age")
            return redirect('teacher_signup')

        # ---------- PHONE ----------
        if not re.match(r'^[0-9]{10}$', phone):
            messages.error(request, "Invalid phone number")
            return redirect('teacher_signup')

        if Teacher.objects.filter(Phone_number=phone).exists():
            messages.error(request, "Phone number already exists")
            return redirect('teacher_signup')

        # ---------- COURSE ----------
        if not course:
            messages.error(request, "Please select course")
            return redirect('teacher_signup')

        # ---------- IMAGE ----------
        if not image:
            messages.error(request, "Image is required")
            return redirect('teacher_signup')


        # ---------- CREATE USER ----------
        user = CustomUser.objects.create_user(
            username=username,
            first_name=first_name,
            last_name=last_name,
            email=email,
            user_type='2'
        )

        # ---------- CREATE TEACHER ----------
        Teacher.objects.create(
            user=user,
            course=course,
            Age=age,
            Phone_number=phone,
            Image=image
        )

        messages.success(request, "Teacher registration successful Please wait for admin approval.")
        return redirect('login')

    return render(request, 'teacher_signup.html')


# =========================
# STUDENT SIGNUP
# =========================
def student_signup(request):

    if request.method == 'POST':

        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        age = request.POST.get('age')
        phone = request.POST.get('phone')
        course = request.POST.get('course')
        image = request.FILES.get('image')

        # ---------- FIRST NAME ----------
        if not re.match(r'^[A-Za-z]{2,20}$', first_name):
            messages.error(request, "Invalid first name")
            return redirect('student_signup')

        # ---------- LAST NAME ----------
        if not re.match(r'^[A-Za-z]{1,20}$', last_name):
            messages.error(request, "Invalid last name")
            return redirect('student_signup')

        # ---------- USERNAME ----------
        if not re.match(r'^[A-Za-z0-9_]{4,15}$', username):
            messages.error(request, "Invalid username format")
            return redirect('student_signup')

        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('student_signup')

        # ---------- EMAIL ----------
        if not re.match(r'^\S+@\S+\.\S+$', email):
            messages.error(request, "Invalid email")
            return redirect('student_signup')

        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect('student_signup')

        # ---------- AGE ----------
        try:
            age = int(age)
            if age < 18 or age > 80:
                messages.error(request, "Age must be between 18 and 80")
                return redirect('student_signup')
        except:
            messages.error(request, "Invalid age")
            return redirect('student_signup')

        # ---------- PHONE ----------
        if not re.match(r'^[0-9]{10}$', phone):
            messages.error(request, "Invalid phone number")
            return redirect('student_signup')

        if Teacher.objects.filter(Phone_number=phone).exists():
            messages.error(request, "Phone number already exists")
            return redirect('student_signup')

        # ---------- COURSE ----------
        if not course:
            messages.error(request, "Please select course")
            return redirect('student_signup')

        # ---------- IMAGE ----------
        if not image:
            messages.error(request, "Image is required")
            return redirect('student_signup')


        # ---------- CREATE USER ----------
        user = CustomUser.objects.create_user(
            username=username,
            first_name=first_name,
            last_name=last_name,
            email=email,
            user_type='3'
        )

      
        Student.objects.create(
            user=user,
            course=course,
            Age=age,
            Phone_number=phone,
            Image=image
        )

        messages.success(request, "Student registration successful Please wait for admin approval.")
        return redirect('login')

    return render(request, 'student_signup.html')

# =========================
# AJAX VALIDATIONS
# =========================

def check_username(request):

    username = request.GET.get('username')

    exists = CustomUser.objects.filter(username=username).exists()

    return JsonResponse({'available': not exists})


def check_email(request):

    email = request.GET.get('email')

    exists = CustomUser.objects.filter(email=email).exists()

    return JsonResponse({'available': not exists})


def check_phone(request):

    phone = request.GET.get('phone')

    exists = Teacher.objects.filter(Phone_number=phone).exists()

    return JsonResponse({'available': not exists})


import re
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

@login_required
def reset_password(request):

    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        # 🔴 current password check
        if not request.user.check_password(current_password):
            messages.error(request, "Current password is incorrect!")
            return redirect('reset_password')

        # 🔴 new password match
        if new_password != confirm_password:
            messages.error(request, "New password and confirm password do not match")
            return redirect('reset_password')

        # 🔴 password strength
        pattern = r'^(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{6,}$'
        if not re.match(pattern, new_password):
            messages.error(
                request,
                "Password must be at least 6 characters long and contain at least one uppercase letter, one digit, and one special character."
            )
            return redirect('reset_password')

        # ✅ set password
        request.user.set_password(new_password)
        request.user.save()

        messages.success(request, "Password reset successful. Please login again.")
        return redirect('login')

    return render(request, 'reset_password.html')

@login_required
def teacher_dashboard(request):
    if request.user.user_type != '2':   # Teacher
        return redirect('login')

    return render(request, 'teacher_dashboard.html')


@login_required
def student_dashboard(request):
    if request.user.user_type != '3':   # Student
        return redirect('login')

    return render(request, 'student_dashboard.html')





from django.contrib.auth import logout

def logout_view(request):
    logout(request)
    return redirect('login')











