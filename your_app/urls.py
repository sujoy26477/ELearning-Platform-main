from django.urls import path, include

urlpatterns = [
    path('', include('your_app.urls')),
]