# File: project/models.py
# Author: Trevor Stellmach, tstell@bu.edu (12/1/26)
# Description: defines view classes for project

from django.shortcuts import render
from django.views.generic import *
from .models import *
from .forms import *

# Create your views here.
class ConcertListView(ListView):
    """View to display list of concerts"""

    model = Concert
    template_name = "project/index.html"
    context_object_name = "concerts"

class ConcertCreateView(CreateView):
    """View to create new Concert instance"""

    form_class = CreateConcertForm
    template_name = "project/create_concert_form.html"

class ConcertDetailView(DetailView):
    """View to see specific concert record"""

    model = Concert
    template_name = "project/concert_detail.html"
    context_object_name = "concert"

class SavedConcertListView(ListView):
    """View to display list of saved upcoming concerts"""

    model = Concert
    template_name = "project/saved.html"
    context_object_name = "concerts"


