# File: project/models.py
# Author: Trevor Stellmach, tstell@bu.edu (12/1/26)
# Description: defines models for project

from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Artist(models.Model):
    """Artist model"""
    name = models.TextField(blank=False)
    genre = models.TextField(blank=True)

    def __str__(self):
        """defines string representation"""
        return f'{self.name}'

class Venue(models.Model):
    """Venue model"""
    name = models.TextField(blank=False)
    city = models.TextField(blank=False)
    state = models.TextField(blank=False)

    def __str__(self):
        """defines string representation"""
        return f'{self.name}'

class Concert(models.Model):
    """Concert model"""
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE, related_name='concerts')
    opener = models.ForeignKey(Artist, on_delete=models.CASCADE)
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(null=True, blank=True)
    date = models.DateField(blank=True)
    notes = models.TextField(blank=True)
    companions = models.TextField(blank=True)
    is_upcoming = models.BooleanField(default=False)

    def __str__(self):
        """defines string representation"""
        return f'{self.artist} at {self.venue} on {self.date}'

    def get_all_photos(self):
        """returns all photo objects attributed to this concert"""
        photos = Photo.objects.filter(concert=self)
        return photos

class Photo(models.Model):
    """Photo model"""
    concert = models.ForeignKey(Concert, on_delete=models.CASCADE)
    image = models.ImageField(upload_to="project/", blank=True)
    caption = models.TextField(blank=True)
