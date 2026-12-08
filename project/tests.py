from django.test import TestCase
from django.urls import reverse
from datetime import date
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
