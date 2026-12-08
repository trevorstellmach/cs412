# File: project/forms.py
# Author: Trevor Stellmach, tstell@bu.edu (12/3/26)
# Description: defines form classes for project

from django import forms
from .models import *

class CreateConcertForm(forms.ModelForm):
    """form to create concert instance"""

    class Meta:
        model = Concert
        fields = ['artist', 'opener', 'venue', 'rating', 'date', 'notes', 'companions']

class CreateArtistForm(forms.ModelForm):
    """form to create artist instance"""

    class Meta:
        model = Artist
        fields = ['name', 'genre']
        # force smaller text input
        widgets = {
            'name': forms.TextInput(),
            'genre': forms.TextInput(),
        }

class CreateVenueForm(forms.ModelForm):
    """form to create venue instance"""

    class Meta:
        model = Venue
        fields = ['name', 'city', 'state']
        # force smaller text input
        widgets = {
            'name': forms.TextInput(),
            'city': forms.TextInput(),
            'state': forms.TextInput(),
        }