"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from django.shortcuts import redirect

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)

def home(request):
    return redirect('swagger-ui')

def health_check(request):
    return JsonResponse({
        "status": "success",
        "message": "Tomato Live API is running"
    })



urlpatterns = [
    path('', home, name='home'),
    path('admin/', admin.site.urls),
    path('api/health/', health_check, name='health-check'),

    path('api/restaurants/', include('restaurants.urls')),
    path('api/orders/', include('orders.urls')),
    path('api/riders/', include('riders.urls')),
    path('api/', include('dispatch.urls')),
    path('api/payments/', include('payments.urls')),
    path('api/tracking/', include('tracking.urls')),
    path('api/support/', include('support.urls')),

    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),

path(
    'docs/',
    SpectacularSwaggerView.as_view(url_name='schema'),
    name='swagger-ui'
),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
