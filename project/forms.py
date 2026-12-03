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