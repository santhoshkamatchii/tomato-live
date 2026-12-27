from django.urls import path
from .views import SupportAskAPIView

urlpatterns = [
    path(
        'ask/',
        SupportAskAPIView.as_view(),
        name='support-ask'
    ),
]