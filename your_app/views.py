from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect
from .models import Course

def is_instructor(user):
    return user.groups.filter(name='Instructor').exists()

@login_required
@user_passes_test(is_instructor)
def upload_course(request):
    if request.method == 'POST':
        title = request.POST['title']
        description = request.POST['description']
        price = request.POST['price']

        Course.objects.create(
            title=title,
            description=description,
            price=price,
            instructor=request.user
        )
        return redirect('dashboard')

    return render(request, 'upload_course.html')