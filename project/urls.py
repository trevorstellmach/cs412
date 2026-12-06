# File: project/urls.py
# Author: Trevor Stellmach, tstell@bu.edu (12/1/26)
# Description: defines models for project

from django.urls import path
from django.conf import settings
from . import views
from .views import *
from django.contrib.auth import views as auth_views
from django.conf.urls.static import static

urlpatterns = [
    path('', ConcertListView.as_view(), name="home"), # all logged concerts
    path('create_concert', ConcertCreateView.as_view(), name="create_concert_form"), # create concert form
    path('concert/<int:pk>', ConcertDetailView.as_view(), name="concert"), # concert detail
    path('saved', SavedConcertListView.as_view(), name="saved"), # saved concerts
    path('concert/<int:pk>/delete', DeleteConcertView.as_view(), name="delete_concert"), # delete concert
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


