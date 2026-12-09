from django.test import TestCase
from django.urls import reverse
from datetime import date
from decimal import Decimal
from .forms import CreateConcertForm
from .models import Artist, Concert, Venue


class DeleteConcertViewTests(TestCase):
    def setUp(self):
        self.headliner = Artist.objects.create(name="Headliner")
        self.opener = Artist.objects.create(name="Opener")
        self.venue = Venue.objects.create(name="Venue", city="Town", state="CA")
        self.concert = Concert.objects.create(
            artist=self.headliner,
            opener=self.opener,
            venue=self.venue,
            date=date(2026, 12, 8),
        )

    def test_deleting_concert_removes_artists_with_no_other_concerts(self):
        response = self.client.post(
            reverse("delete_concert", args=[self.concert.pk])
        )

        self.assertRedirects(response, reverse("home"))
        self.assertFalse(Concert.objects.filter(pk=self.concert.pk).exists())
        self.assertFalse(Artist.objects.filter(pk=self.headliner.pk).exists())
        self.assertFalse(Artist.objects.filter(pk=self.opener.pk).exists())

    def test_deleting_concert_keeps_artists_used_by_other_concerts(self):
        other_concert = Concert.objects.create(
            artist=self.opener,
            venue=self.venue,
            date=date(2026, 12, 9),
        )

        self.client.post(reverse("delete_concert", args=[self.concert.pk]))

        self.assertTrue(Artist.objects.filter(pk=self.opener.pk).exists())
        self.assertTrue(Concert.objects.filter(pk=other_concert.pk).exists())
        self.assertFalse(Artist.objects.filter(pk=self.headliner.pk).exists())


class ConcertCreateViewTests(TestCase):
    def setUp(self):
        self.artist = Artist.objects.create(name="Artist")
        self.venue = Venue.objects.create(name="Venue", city="Town", state="CA")

    def concert_form_data(self):
        return {
            "artist": self.artist.pk,
            "opener": "",
            "venue": self.venue.pk,
            "rating": "",
            "date": "2026-12-10",
            "notes": "",
            "companions": "",
        }

    def test_create_from_saved_page_saves_upcoming_concert(self):
        response = self.client.post(
            reverse("create_upcoming_concert_form"),
            self.concert_form_data(),
        )

        self.assertRedirects(response, reverse("saved"))
        self.assertTrue(Concert.objects.get().is_upcoming)

    def test_create_from_log_saves_past_concert(self):
        response = self.client.post(
            reverse("create_concert_form"),
            self.concert_form_data(),
        )

        self.assertRedirects(response, reverse("home"))
        self.assertFalse(Concert.objects.get().is_upcoming)

    def test_create_concert_form_accepts_half_point_rating(self):
        data = self.concert_form_data()
        data["rating"] = "8.5"
        form = CreateConcertForm(data)

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["rating"], Decimal("8.5"))

    def test_create_concert_form_rejects_non_half_point_rating(self):
        data = self.concert_form_data()
        data["rating"] = "8.3"
        form = CreateConcertForm(data)

        self.assertFalse(form.is_valid())
