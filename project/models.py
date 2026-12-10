# File: project/models.py
# Author: Trevor Stellmach, tstell@bu.edu (12/1/26)
# Description: defines models for project

from decimal import Decimal

from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator, StepValueValidator
from django.db import models

# Create your models here.
class Artist(models.Model):
    """Artist model"""
    name = models.TextField(blank=False)    # artist name
    genre = models.TextField(blank=True)    # artist genre

    def __str__(self):
        """defines string representation"""
        return f'{self.name}'

    def times_seen(self):
        """returns number of times seen in concert"""
        past = Concert.objects.filter(is_upcoming=False)
        return past.filter(artist=self).count() + past.filter(opener=self).count()
    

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
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE, related_name='concerts')
    opener = models.ForeignKey(Artist, null=True, blank=True, on_delete=models.SET_NULL, related_name="opening_concerts")
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE)
    # ratings are 0-10 in increments of 0.5
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(Decimal("0")),
            MaxValueValidator(Decimal("10")),
            StepValueValidator(Decimal("0.5")),
        ],
    )
    date = models.DateField(blank=False)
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
