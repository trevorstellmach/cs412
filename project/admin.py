# File: project/admin.py
# Author: Trevor Stellmach, tstell@bu.edu (09/29/26)
# Description: project site admin file

from django.contrib import admin

# Register your models here.
from .models import Concert
admin.site.register(Concert)

from .models import Venue
admin.site.register(Venue)

from .models import Photo
admin.site.register(Photo)

from .models import Artist
admin.site.register(Artist)