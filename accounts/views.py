from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.core.paginator import Paginator
from .models import *
from django.shortcuts import get_object_or_404
from django.conf import settings


 # STUDENT REGISTER
def student_register(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = CustomUser.objects.create_user(
            username=email,
            email=email,
            password=password,
            role='student'
        )

        StudentProfile.objects.create(
            user=user,
            roll_number=request.POST.get('roll'),
            department=request.POST.get('department'),
            year_of_admission=request.POST.get('year')
        )

        messages.success(request, "Student Registered Successfully")
        return redirect('login')

    return render(request, 'accounts/student_register.html')


# TEACHER REGISTER
def teacher_register(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        CustomUser.objects.create_user(
            username=email,
            email=email,
            password=password,
            role='teacher'
        )

        messages.success(request, "Teacher Registered Successfully")
        return redirect('login')

    return render(request, 'accounts/teacher_register.html')

# LOGIN
def user_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)

            if user.role == 'student':
                return redirect('student_dashboard')
            elif user.role == 'teacher':
                return redirect('teacher_dashboard')
        else:
            messages.error(request, "Invalid Credentials")

    return render(request, 'accounts/login.html')


# LOGOUT
@login_required
def user_logout(request):
    logout(request)
    return redirect('login')

# STUDENT DASHBOARD
@login_required
def student_dashboard(request):
    if request.user.role != 'student':
        return redirect('login')

    return render(request, 'accounts/student_dashboard.html')


# TEACHER DASHBOARD
@login_required
def teacher_dashboard(request):
    if request.user.role != 'teacher':
        return redirect('login')

    return render(request, 'accounts/teacher_dashboard.html')



# STUDENT PROFILE 
@login_required
def student_profile(request):
    if request.user.role != 'student':
        return redirect('login')

    profile, created = StudentProfile.objects.get_or_create(user=request.user)

    return render(request, 'accounts/student_profile.html', {
        'profile': profile
    })


# EDIT STUDENT PROFILE
@login_required
def edit_student_profile(request):
    if request.user.role != 'student':
        return redirect('login')

    profile = get_object_or_404(StudentProfile, user=request.user)

    if request.method == 'POST':
        request.user.email = request.POST.get('email')
        request.user.save()

        profile.roll_number = request.POST.get('roll')
        profile.department = request.POST.get('department')
        profile.year_of_admission = request.POST.get('year')
        profile.phone = request.POST.get('phone')
        profile.address = request.POST.get('address')

        if request.FILES.get('profile_pic'):
            profile.profile_pic = request.FILES.get('profile_pic')

        profile.save()

        messages.success(request, "Profile Updated Successfully")
        return redirect('student_profile')

    return render(request, 'accounts/edit_student_profile.html', {
        'profile': profile
    })


# COURSE LIST
@login_required
def course_list(request):

    # STUDENT 
    if request.user.role == 'student':
        profile = get_object_or_404(StudentProfile, user=request.user)

        enrollments = Enrollment.objects.filter(
            student=profile
        ).select_related('course')

        return render(request, 'accounts/course_list.html', {
            'enrollments': enrollments,
            'is_student': True
        })

    # TEACHER 
    elif request.user.role == 'teacher':
        courses = Course.objects.all()

        return render(request, 'accounts/course_list.html', {
            'courses': courses,
            'is_teacher': True
        })

    return redirect('login')

# DELETE COURSE 
@login_required
def delete_course(request, course_id):
    if request.user.role != 'teacher':
        return redirect('login')

    course = get_object_or_404(Course, id=course_id)

    if request.method == "POST":
        course.delete()
        messages.success(request, "Course Deleted Successfully")
        return redirect('course_list')

    return redirect('course_list')

# STUDENT LIST 
@login_required
def student_list(request):
    if request.user.role != 'teacher':
        return redirect('login')

    students = StudentProfile.objects.all()

    query = request.GET.get('q')
    if query:
        students = students.filter(user__email__icontains=query)

    paginator = Paginator(students, 5)
    page = request.GET.get('page')
    students = paginator.get_page(page)

    return render(request, 'accounts/student_list.html', {
        'students': students
    })

# EDIT COURSE 
@login_required
def edit_course(request, course_id):
    if request.user.role != 'teacher':
        return redirect('login')

    course = get_object_or_404(Course, id=course_id)

    if request.method == 'POST':
        course.title = request.POST.get('title')
        course.description = request.POST.get('description')
        course.duration = request.POST.get('duration')
        course.save()

        messages.success(request, "Course Updated Successfully")
        return redirect('course_list')

    return render(request, 'accounts/edit_course.html', {'course': course})


# ASSIGN COURSE 
@login_required
def assign_course(request, student_id, course_id):
    if request.user.role != 'teacher':
        return redirect('login')

    student = get_object_or_404(StudentProfile, id=student_id)
    course = get_object_or_404(Course, id=course_id)

    Enrollment.objects.get_or_create(student=student, course=course)

    send_mail(
        subject="Course Assigned",
        message=f"You have been assigned to {course.title}",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[student.user.email],
        fail_silently=True
    )

    messages.success(request, "Course Assigned Successfully")
    return redirect('student_list')

# EDIT STUDENT 
@login_required
def edit_student(request, id):
    if request.user.role != 'teacher':
        return redirect('login')

    student = get_object_or_404(StudentProfile, id=id)
    courses = Course.objects.all()

    if request.method == 'POST':
        student.phone = request.POST.get('phone')
        student.address = request.POST.get('address')
        student.save()

        selected_courses = request.POST.getlist('courses')

        Enrollment.objects.filter(student=student).delete()

        for course_id in selected_courses:
            course = Course.objects.get(id=course_id)
            Enrollment.objects.create(student=student, course=course)

        messages.success(request, "Student Updated Successfully")
        return redirect('student_list')

    enrolled_courses = Enrollment.objects.filter(
        student=student
    ).values_list('course_id', flat=True)

    return render(request, 'accounts/edit_student.html', {
        'student': student,
        'courses': courses,
        'enrolled_courses': enrolled_courses
    })

# ADD COURSE 
@login_required
def add_course(request):
    if request.user.role != 'teacher':
        return redirect('login')

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        duration = request.POST.get('duration')

        if title and description and duration:
            Course.objects.create(
                title=title,
                description=description,
            )

            messages.success(request, "Course Added Successfully")
            return redirect('course_list')
        else:
            messages.error(request, "All fields are required.")

    return render(request, 'accounts/add_course.html')

# COURSE DETAIL
@login_required
def course_detail(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    # STUDENT VIEW 
    if request.user.role == 'student':
        profile = get_object_or_404(StudentProfile, user=request.user)

        is_enrolled = Enrollment.objects.filter(
            student=profile,
            course=course
        ).exists()

        if not is_enrolled:
            messages.error(request, "You are not enrolled in this course.")
            return redirect('course_list')

        return render(request, 'accounts/course_detail.html', {
            'course': course,
            'is_student': True
        })
    
    # TEACHER VIEW 
    elif request.user.role == 'teacher':

        enrollments = Enrollment.objects.filter(
            course=course
        ).select_related('student__user')

        return render(request, 'accounts/course_detail.html', {
            'course': course,
            'enrollments': enrollments,
            'is_teacher': True
        })

    return redirect('login')