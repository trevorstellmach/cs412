# File: project/urls.py
# Author: Trevor Stellmach, tstell@bu.edu (12/1/26)
# Description: defines models for project

from django.urls import path
from django.conf import settings
from . import views
from .views import *
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', ConcertListView.as_view(), name="home"), # all logged concerts
    path('create_concert', ConcertCreateView.as_view(), name="create_concert_form"), # create concert form
    path('concert/<int:pk>', ConcertDetailView.as_view(), name="concert"), # concert detail
]


