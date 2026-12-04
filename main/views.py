import cloudinary
import cloudinary.uploader
import cloudinary.api
import razorpay
from razorpay.errors import BadRequestError
import json
import uuid

from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

from django.utils.text import slugify
from .models import Course, Enrollment, Payment

from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User

from django.contrib.auth.decorators import login_required

from .forms import CourseEditForm
from django.contrib.auth.models import User, Group

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

import pytz

def get_razorpay_client():
    razorpay_key_id = getattr(settings, 'RAZORPAY_KEY_ID', None)
    razorpay_key_secret = getattr(settings, 'RAZORPAY_KEY_SECRET', None)
    if not razorpay_key_id or not razorpay_key_secret:
        raise ValueError('Razorpay API credentials are not configured.')
    return razorpay.Client(auth=(razorpay_key_id, razorpay_key_secret))

# Create your views here.


def index(request):
    courses = Course.objects.all()[:6]
    return render(request, 'index.html', {'courses': courses})

@login_required
def initiate_payment(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    user = request.user
    
    # Check if user is already enrolled and paid
    existing_enrollment = Enrollment.objects.filter(course=course, student=user, is_paid=True).first()
    if existing_enrollment:
        messages.info(request, 'You are already enrolled in this course')
        return redirect('course_details', instructor=course.instructor.username, slug=course.slug)
    
    # Create a Razorpay Order
    amount = int(float(course.price) * 100)  # Convert to paise
    currency = 'INR'
    
    # Create a unique order ID
    receipt = f"order_{uuid.uuid4().hex[:8]}"
    
    # Create Razorpay Order
    try:
        razorpay_client = get_razorpay_client()
        razorpay_order = razorpay_client.order.create({
            'amount': amount,
            'currency': currency,
            'receipt': receipt,
        })
    except (BadRequestError, ValueError) as e:
        messages.error(request, 'Payment gateway authentication failed. Please verify Razorpay API keys.')
        return redirect('course_details', instructor=course.instructor.username, slug=course.slug)
    except Exception as e:
        messages.error(request, 'Unable to initiate payment at this time. Please try again later.')
        return redirect('course_details', instructor=course.instructor.username, slug=course.slug)
    
    # Create payment record in database
    payment = Payment.objects.create(
        user=user,
        course=course,
        order_id=razorpay_order['id'],
        amount=course.price,
        currency=currency,
        status='pending'
    )
    
    # Create context for the template
    context = {
        'course': course,
        'razorpay_order_id': razorpay_order['id'],
        'razorpay_merchant_key': settings.RAZORPAY_KEY_ID,
        'razorpay_amount': amount,
        'currency': currency,
        'callback_url': request.build_absolute_uri('/payment/callback/'),
        'user': user
    }
    
    return render(request, 'payment.html', context)

@csrf_exempt
def payment_callback(request):
    if request.method == "POST":
        payment_id = request.POST.get('razorpay_payment_id', '')
        order_id = request.POST.get('razorpay_order_id', '')
        signature = request.POST.get('razorpay_signature', '')
        
        # Verify the payment signature
        params_dict = {
            'razorpay_payment_id': payment_id,
            'razorpay_order_id': order_id,
            'razorpay_signature': signature
        }
        
        try:
            razorpay_client = get_razorpay_client()
            razorpay_client.utility.verify_payment_signature(params_dict)
            
            # Update payment status
            payment = Payment.objects.get(order_id=order_id)
            payment.payment_id = payment_id
            payment.status = 'completed'
            payment.save()
            
            # Create or update enrollment
            enrollment, created = Enrollment.objects.get_or_create(
                course=payment.course,
                student=payment.user,
                defaults={'is_paid': True, 'payment': payment}
            )
            
            if not created:
                enrollment.is_paid = True
                enrollment.payment = payment
                enrollment.save()
            
            # Add student to course
            payment.course.students.add(payment.user)
            
            messages.success(request, 'Payment successful! You are now enrolled in the course.')
            return redirect('course_details', instructor=payment.course.instructor.username, slug=payment.course.slug)
            
        except Exception as e:
            # Payment verification failed
            payment = Payment.objects.filter(order_id=order_id).first()
            if payment:
                payment.status = 'failed'
                payment.save()
            
            messages.error(request, 'Payment verification failed. Please try again.')
            return redirect('courses')
    
    return redirect('courses')


def about(request):
    return render(request, 'about.html')


def contact(request):
    return render(request, 'contact.html')


def courses(request):
    courses = Course.objects.all()
    return render(request, 'courses.html', {'courses': courses})

# def profile(request):
#     user = request.user
#     if user.is_authenticated:
#         # get first and last name
#         first_name = user.first_name
#         last_name = user.last_name

#         # get username and email
#         username = user.username
#         email = user.email

#         # get profile picture
#         profile_picture = None
#         if hasattr(user, 'profile'):
#             profile_picture = user.profile.picture

#         return render(request, 'account/dashboard/profile.html', {'first_name': first_name, 'last_name': last_name, 'username': username, 'email': email, 'profile_picture': profile_picture})
#     else:
#         return redirect('account_login')


@login_required
def dashboard_home(request):
    user = request.user
    courses_uploaded = Course.objects.filter(instructor=user)
    num_courses_uploaded = courses_uploaded.count()
    courses_enrolled = Course.objects.filter(students=user)
    num_courses_enrolled = courses_enrolled.count()
    num_students = Enrollment.objects.filter(course__in=courses_uploaded).values('student').distinct().count()
    
    instructor = request.user
    courses = Course.objects.filter(instructor=instructor)

    enrollments = []
    ist_tz = pytz.timezone('Asia/Kolkata')

    for course in courses:
        course_enrollments = Enrollment.objects.filter(course=course)
        for enrollment in course_enrollments:
            student = enrollment.student
            enrollment_date_ist = enrollment.enrolled_at.astimezone(ist_tz)
            enrollment_date = enrollment_date_ist.strftime('%d %B %Y %H:%M:%S')
            enrollments.append({'course_title': course.title, 'student_name': student.username, 'enrollment_date': enrollment_date})

    context = {
        'courses_uploaded': courses_uploaded,
        'num_courses_uploaded': num_courses_uploaded,
        'num_courses_enrolled': num_courses_enrolled,
        'num_students': num_students,
        'enrollments': enrollments,
        'is_instructor': request.user.groups.filter(name='Instructor').exists(),
    }
    return render(request, 'dashboard/home.html', context)


@login_required
def profile(request):
    user = request.user
    email = user.email
    full_name = f"{user.first_name} {user.last_name}"
    username = user.username
    return render(request, 'dashboard/profile.html', {'email': email, 'full_name': full_name, 'username': username, 'is_instructor': request.user.groups.filter(name='Instructor').exists()})


@login_required
def courses_enrolled(request):
    user = request.user
    courses = Course.objects.filter(students=user)
    context = {
        'courses': courses,
        'is_instructor': request.user.groups.filter(name='Instructor').exists()
    }
    return render(request, 'dashboard/courses-enrolled.html', context)


@login_required
def courses_uploaded(request):
    courses = Course.objects.filter(instructor=request.user)
    return render(request, 'dashboard/courses-uploaded.html', {'courses': courses, 'is_instructor': request.user.groups.filter(name='Instructor').exists()})

# 🔹 Show all users + search
@login_required
def logged_users(request):

    if not request.user.groups.filter(name='Instructor').exists():
        messages.error(request, "Access denied")
        return redirect('dashboard-home')

    query = request.GET.get('q')

    if query:
        users = User.objects.filter(username__icontains=query)
    else:
        users = User.objects.all()

    # Annotate users with their group information
    users_with_groups = []
    for user in users:
        user.is_instructor = user.groups.filter(name='Instructor').exists()
        users_with_groups.append(user)

    context = {
        'users': users_with_groups,
        'is_instructor': request.user.groups.filter(name='Instructor').exists()
    }
    return render(request, 'dashboard/logged_users.html', context)


# 🔹 Make Instructor
@login_required
def make_instructor(request, user_id):

    if not request.user.groups.filter(name='Instructor').exists():
        messages.error(request, "Access denied")
        return redirect('dashboard-home')

    user = get_object_or_404(User, id=user_id)

    instructor_group, created = Group.objects.get_or_create(name='Instructor')
    user.groups.add(instructor_group)

    messages.success(request, f"{user.username} is now an Instructor")

    return redirect('logged-users')


# 🔹 Remove Instructor
@login_required
def remove_instructor(request, user_id):

    if not request.user.groups.filter(name='Instructor').exists():
        messages.error(request, "Access denied")
        return redirect('dashboard-home')

    user = get_object_or_404(User, id=user_id)

    instructor_group = Group.objects.get(name='Instructor')
    user.groups.remove(instructor_group)

    messages.success(request, f"{user.username} is removed from Instructor")

    return redirect('logged-users')

@login_required
def enroll_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    user = request.user
    
    # Check if user is already enrolled
    if user in course.students.all():
        messages.info(request, 'You are already enrolled in this course')
        return redirect('course_details', instructor=course.instructor.username, slug=course.slug)
    
    # If course has a price, redirect to payment
    if course.price > 0:
        return redirect('initiate_payment', course_id=course.id)
    
    # For free courses, enroll directly
    course.students.add(user)
    Enrollment.objects.create(course=course, student=user, is_paid=True)
    messages.success(request, 'You have successfully enrolled in this course')
    return redirect('course_details', instructor=course.instructor.username, slug=course.slug)

@login_required
def upload(request):

    # ✅ FIRST: Instructor check
    if not request.user.groups.filter(name='Instructor').exists():
        messages.error(request, "Only instructors can upload courses.")
        return redirect('dashboard-home')

    # ✅ THEN: POST logic
    if request.method == 'POST':
        title = request.POST['title']
        description = request.POST['description']
        thumbnail = request.FILES['thumbnail']
        featured_video = request.FILES['featured_video']
        instructor = request.user
        duration = request.POST['duration']
        level = request.POST['level']
        requirements = request.POST['requirements']
        content = request.POST['content']
        category = request.POST['category']
        price = int(request.POST['price'])
        discount = int(request.POST['discount'])   # ✅ FIXED

        lesson_title = request.POST['lesson_title']
        lesson_video = request.FILES['lesson_video']

        discounted_price = (discount / 100) * price
        price = price - discounted_price

        requirements_list = [r.strip() for r in requirements.split(', ')]
        content_list = [c.strip() for c in content.split(', ')]

        thumbnail_upload = cloudinary.uploader.upload(thumbnail)
        featured_video_upload = cloudinary.uploader.upload(
            featured_video, resource_type="video")

        lesson_video_upload = cloudinary.uploader.upload(
            lesson_video, resource_type="video")

        course = Course(
            title=title,
            description=description,
            thumbnail=thumbnail_upload['secure_url'],
            featured_video=featured_video_upload['secure_url'],
            instructor=instructor,
            duration=duration,
            level=level,
            requirements=requirements_list,
            content=content_list,
            category=category,
            price=price,
            discount=discount,
            lesson_title=lesson_title,
            lesson_video=lesson_video_upload['secure_url'],
        )
        course.save()

        messages.success(request, "Course uploaded successfully!")
        return redirect('courses-uploaded')

    return render(request, 'dashboard/upload.html', {'is_instructor': request.user.groups.filter(name='Instructor').exists()})


# def course_details(request, instructor, slug):
#     instructor_obj = get_object_or_404(User, username=instructor)
#     course = get_object_or_404(Course, slug=slug, instructor=instructor_obj)
#     context = {
#         'course': course
#     }
#     return render(request, 'course.html', context)



def course_details(request, instructor, slug):
    instructor_obj = get_object_or_404(User, username=instructor)
    course = get_object_or_404(Course, slug=slug, instructor=instructor_obj)
    category_courses = Course.objects.filter(category__iexact=course.category).exclude(id=course.id)[:3]

    enrolled = False
    
    if request.user.is_authenticated:
        enrolled = course.students.filter(id=request.user.id).exists()

    if request.method == 'POST' and not enrolled:
        user = request.user
        # Check if course has a price
        if course.price > 0:
            # Redirect to payment page
            return redirect('initiate_payment', course_id=course.id)
        else:
            # For free courses, enroll directly
            course.students.add(user)
            enrollment = Enrollment(student=user, course=course, is_paid=True)
            enrollment.save()
            messages.success(request, 'You have enrolled in this course!')
            return redirect('course_details', instructor=instructor, slug=slug)

    context = {
        'course': course,
        'enrolled': enrolled,
        'category_courses': category_courses
    }
    return render(request, 'course.html', context)

@login_required
def course_edit(request, slug):
    course = get_object_or_404(Course, slug=slug, instructor=request.user)
    if request.method == 'POST':
        form = CourseEditForm(request.POST, request.FILES, instance=course)
        if form.is_valid():
            form.save()
    else:
        form = CourseEditForm(instance=course)
    return render(request, 'dashboard/course-edit.html', {'form': form, 'course': course, 'is_instructor': request.user.groups.filter(name='Instructor').exists()})

@login_required
def delete_course(request, slug):
    course = get_object_or_404(Course, slug=slug, instructor=request.user)
    if request.method == 'POST':
        course.delete()
        return redirect('/dashboard/courses-uploaded')
    context = {
        'course': course,
        'is_instructor': request.user.groups.filter(name='Instructor').exists()
    }
    return render(request, 'dashboard/course-edit.html', context)

def category(request, category):
    courses = Course.objects.filter(category__iexact=category)
    context = {
        'category': category,
        'courses': courses
    }
    return render(request, 'category.html', context)