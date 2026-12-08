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
    path('create_upcoming_concert', ConcertCreateView.as_view(is_upcoming=True), name="create_upcoming_concert_form"), # create upcoming concert
    path('concert/<int:pk>', ConcertDetailView.as_view(), name="concert"), # concert detail
    path('saved', SavedConcertListView.as_view(), name="saved"), # saved concerts
    path('concert/<int:pk>/delete', DeleteConcertView.as_view(), name="delete_concert"), # delete concert
    path('create_artist', ArtistCreateView.as_view(), name="create_artist_form"), # create artist form
    path('create_venue', VenueCreateView.as_view(), name="create_venue_form"), # create venue form
    path("concerts/<int:pk>/log/", views.ConcertLogView.as_view(), name="log_concert"), # log saved concert
    path('artists', ArtistListView.as_view(), name="artist_list"), # all artists
    path('search', ConcertSearchView.as_view(), name="search"), # search for concerts
    path('save_concert', ConcertSaveView.as_view(), name="save_concert"), # save concert
    path('artist/<int:pk>', ArtistDetailView.as_view(), name="artist"), # artist detail

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


