# File: project/models.py
# Author: Trevor Stellmach, tstell@bu.edu (12/1/26)
# Description: defines view classes for project

from django.shortcuts import redirect, render
from django.db.models import Count
from django.utils.dateparse import parse_date
from django.views.generic import *
from django.urls import reverse
from decimal import Decimal
from .models import *
from .forms import *
import requests
from .api import *
import plotly
import plotly.graph_objs as go

class ConcertListView(ListView):
    """View to display list of concerts"""

    model = Concert
    template_name = "project/index.html"
    context_object_name = "concerts"
    paginate_by = 10

    def get_context_data(self, **kwargs):
        """returns data to be used in template"""

        # provides all artists/venues to template
        context = super().get_context_data(**kwargs)
        context["artists"] = Artist.objects.all()
        context["venues"] = Venue.objects.all()

        # get active filters from url
        context["selected_artist"] = self.request.GET.get("artist")
        context["selected_opener"] = self.request.GET.get("opener")
        context["selected_venue"] = self.request.GET.get("venue")
        context["selected_rating"] = self.request.GET.get("rating")
        context["selected_sorting"] = self.request.GET.get("sort_by")

        # aggregate ratings from the already-filtered concert list
        ratings = (
            self.object_list.filter(rating__isnull=False)
            .order_by()
            .values("rating")
            .annotate(concert_count=Count("pk"))
        )
        counts_by_rating = {
            Decimal(str(item["rating"])): item["concert_count"]
            for item in ratings
        }
        # include every valid half-point rating
        rating_labels = [str(Decimal("0.0") + Decimal("0.5") * i) for i in range(21)]
        rating_counts = [
            counts_by_rating.get(Decimal(label), 0)
            for label in rating_labels
        ]
        # define chart
        rating_chart = go.Bar(
            x=[float(Decimal(label)) for label in rating_labels],
            y=rating_counts,
            showlegend=False,
            marker_color="#ff4f93",
            marker_line={"color": "#1c1240", "width": 1},
            width=0.42,
            hovertemplate="Rating: %{x}/10<br>Concerts: %{y}<extra></extra>",
        )
        # render chart as HTML
        context["graph_div_rating"] = plotly.offline.plot(
            {
                "data": [rating_chart],
                "layout": {
                    "autosize": True,
                    "height": 300,
                    "margin": {"l": 50, "r": 16, "t": 20, "b": 50},
                    "bargap": 0.2,
                    "xaxis": {
                        "title": "Rating (out of 10)",
                        "dtick": 1,
                        "range": [-0.5, 10.5],
                        "gridcolor": "#e6d9ed",
                        "zerolinecolor": "#594f7c",
                    },
                    "yaxis": {
                        "title": "Number of concerts",
                        "rangemode": "tozero",
                        "gridcolor": "#e6d9ed",
                        "zerolinecolor": "#594f7c",
                    },
                    "paper_bgcolor": "#fdf4ff",
                    "plot_bgcolor": "#fdf4ff",
                    "font": {
                        "color": "#1c1240",
                        "family": "Figtree, Avenir Next, Segoe UI, sans-serif",
                    },
                },
            },
            auto_open=False,
            output_type="div",
            config={"responsive": True, "displayModeBar": False},
        )
        context["rating_distribution_counts"] = rating_counts

        # allow for filtering with pagination
        params = self.request.GET.copy()
        params.pop("page", None)
        context["query_string"] = params.urlencode()

        return context


    def get_queryset(self):
        """returns queryset to be displayed on page"""
        concerts = super().get_queryset().filter(is_upcoming=False)

        print(self.request.GET)

        # look for filters in url
        if 'artist' in self.request.GET:
            artist_act = self.request.GET['artist']
            if artist_act:
                concerts = concerts.filter(artist__name=artist_act)

        if 'opener' in self.request.GET:
            opener = self.request.GET['opener']
            if opener:
                concerts = concerts.filter(opener__name=opener)

        if 'venue' in self.request.GET:
            venue = self.request.GET['venue']
            if venue:
                concerts = concerts.filter(venue__name=venue)

        if 'rating' in self.request.GET:
            rating = self.request.GET['rating']
            if rating:
                concerts = concerts.filter(rating=rating)

        # handle sorting
        concerts = concerts.order_by('-date')
        if 'sort_by' in self.request.GET:
            sort = self.request.GET['sort_by']
            if sort:
                concerts = concerts.order_by(sort)

        return concerts

class ArtistListView(ListView):
    """View to display all saved artists"""

    model = Artist
    template_name = "project/artist_list.html"
    context_object_name = "artists"

    def get_context_data(self, **kwargs):
        """provides context data to be used in template"""
        context = super().get_context_data(**kwargs)
        context["searched_artist"] = self.request.GET.get("artist")
        return context

    def get_queryset(self):
        """limit to artists of past concerts"""

        # allow for artist search
        if "artist" in self.request.GET:
            search = self.request.GET["artist"]
            if search:
                return Artist.objects.filter(name=search)

        headliners = Artist.objects.filter(concerts__is_upcoming=False)
        openers = Artist.objects.filter(opening_concerts__is_upcoming=False)

        # union to account for openers and headliners w/o duplicates
        seen_artists = headliners.union(openers).order_by("name")

        return seen_artists

class ConcertCreateView(CreateView):
    """View to create new Concert instance"""

    form_class = CreateConcertForm
    template_name = "project/create_concert_form.html"
    is_upcoming = False

    def get_context_data(self, **kwargs):
        """provide context variables to be used in template"""
        context = super().get_context_data(**kwargs)
        context.setdefault("artist_form", CreateArtistForm())   # new artist form
        context.setdefault("venue_form", CreateVenueForm())     # new venue form
        return context

    def form_valid(self, form):
        """handles form submission"""

        # sets is_upcoming based on which create concert link was clicked
        form.instance.is_upcoming = self.is_upcoming
        response = super().form_valid(form)

        # pull files from django
        files = self.request.FILES.getlist('image')
        caption = self.request.POST.get("caption", "")

        # create Photo object for each added file
        for img in files:
            Photo.objects.create(
                concert = self.object,
                image = img,
                caption = caption,
            )

        return response

    def get_success_url(self):
        """URL to redirect to after making concert"""

        # if concert is upcoming return to saved else return to home
        return reverse('saved' if self.is_upcoming else 'home')
    
class ArtistCreateView(CreateView):
    """View to create artist record"""

    form_class = CreateArtistForm
    template_name = "project/create_artist_form.html"

    def get_success_url(self):
        """URL to redirect to after making concert"""

        # stay on create concert page
        return reverse('create_concert_form')

class VenueCreateView(CreateView):
    """View to create venue record"""

    form_class = CreateVenueForm
    template_name = "project/create_venue_form.html"

    def get_success_url(self):
        """URL to redirect to after making concert"""

        # stay on create concert page
        return reverse('create_concert_form')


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
    queryset = Concert.objects.filter(is_upcoming=True).order_by("date")

class DeleteConcertView(DeleteView):
    """View to delete concert instance"""

    model = Concert
    template_name = "project/delete_concert_form.html"

    def form_valid(self, form):
        """delete artists only when no remaining concerts reference them"""
        # capture both roles before deleting the concert removes its references
        artist_ids = {self.object.artist_id, self.object.opener_id}
        artist_ids.discard(None)

        response = super().form_valid(form)
        for artist in Artist.objects.filter(pk__in=artist_ids):
            # keep artists still used as a headliner or opener elsewhere
            if not artist.concerts.exists() and not artist.opening_concerts.exists():
                artist.delete()

        return response

    def get_success_url(self):
        """provide URL to return to after deleting concert"""
        return reverse('home')

class ConcertLogView(UpdateView):
    form_class = CreateConcertForm
    template_name = "project/create_concert_form.html"

    def get_queryset(self):
        """limits queryset to upcoming concerts"""
        return Concert.objects.filter(is_upcoming=True)

    def get_initial(self):
        """fill in create concert form with info from previously logged concert"""
        initial = super().get_initial()
        concert = self.object
        initial["artist_name"] = concert.artist.name
        initial["venue_name"] = concert.venue.name
        if concert.opener:
            initial["opener_name"] = concert.opener.name
        else: ""
        return initial

    def get_context_data(self, **kwargs):
        """provides context for create concert form"""
        context = super().get_context_data(**kwargs)
        context["artists"] = Artist.objects.all()
        context["venues"] = Venue.objects.all()
        context["artist_form"] = CreateArtistForm()
        context["venue_form"] = CreateVenueForm()
        return context

    def form_valid(self, form):
        """handles form upon submission"""

        # update 'upcoming' state
        form.instance.is_upcoming = False
        response = super().form_valid(form)

        # account for image uploads
        for img in self.request.FILES.getlist("image"):
            Photo.objects.create(
                concert=self.object,
                image=img,
                caption=self.request.POST.get("caption", ""),
            )
        return response

    def get_success_url(self):
        """provides url to redirect to upon update"""
        return reverse("home")

class ConcertSearchView(TemplateView):
    """Search upcoming concerts by artist or location"""

    template_name = "project/concert_search.html"

    def get_context_data(self, **kwargs):
        """provide context variables to be used in template"""
        context = super().get_context_data(**kwargs)
        artist = self.request.GET.get("artist", "").strip()

        # add artist and results to context
        context.update(artist=artist, results=[])

        # make call to api function
        if artist:
            try:
                context["results"] = search_concerts(artist)
            except requests.RequestException:
                context["error"] = "Couldn't load concerts. Try again."

        return context


class ConcertSaveView(View):
    """Saves a search result as an upcoming Concert"""

    def post(self, request):
        """retrieve data from POST request, convert to new model objects"""
        data = request.POST
        date = parse_date(data.get("date", ""))

        # if artist/venue/opener exists in database, get it, else make new object
        artist, _ = Artist.objects.get_or_create(name=data["artist"])
        venue, _ = Venue.objects.get_or_create(
            name=data["venue"],
            city=data.get("city", ""),
            state=data.get("state", ""),
        )

        # check if concert has opener first
        if data.get("opener"):
            opener, _ = Artist.objects.get_or_create(name=data["opener"])
        else:
            opener = None

        # create new Concert object
        Concert.objects.create(
            artist=artist,
            opener=opener,
            venue=venue,
            date=date,
            is_upcoming=True,
        )

        # return to saved page
        return redirect("saved")

class ArtistDetailView(DetailView):
    """View for an individual artist"""

    model = Artist
    template_name = "project/artist_detail.html"
    context_object_name = "artist"

    def get_context_data(self, **kwargs):
        """provides context variables to be used in template"""
        context = super().get_context_data(**kwargs)

        # retrieve only headlined shows and opened shows using related_name
        context["concerts_headlined"] = self.object.concerts.select_related(
            "venue"
        ).order_by("-date")
        context["concerts_opened"] = self.object.opening_concerts.select_related(
            "artist", "venue"
        ).order_by("-date")
        return context



