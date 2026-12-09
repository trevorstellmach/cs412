"""Replace all concerts in the database with the ones in a CSV file.

WARNING: every existing concert (past and upcoming) and its photo records are
deleted first. Artists and venues are kept.

Required columns: artist, venue, city, state, date
Optional columns: opener, rating, notes, companions, genre, is_upcoming
"""
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from project.models import Artist, Venue, Concert

REQUIRED = {"artist", "venue", "city", "state", "date"}


def parse_date(text):
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"unrecognized date '{text}'")


def parse_rating(text):
    if not text:
        return None
    try:
        return Decimal(text)
    except InvalidOperation:
        raise ValueError(f"rating '{text}' is not a number")


def parse_upcoming(text, date):
    """Use the is_upcoming column if filled in, otherwise go by the date."""
    if not text:
        return date > timezone.localdate()
    if text.lower() in ("true", "yes", "y", "1"):
        return True
    if text.lower() in ("false", "no", "n", "0"):
        return False
    raise ValueError(f"is_upcoming '{text}' should be yes or no")


def find_or_create(model, **fields):
    """Match ignoring capitalization, so 'Muse' and 'muse' are one artist."""
    lookup = {f"{key}__iexact": value for key, value in fields.items()}
    existing = model.objects.filter(**lookup).first()
    if existing:
        return existing
    obj = model(**fields)
    obj.full_clean()
    obj.save()
    return obj


def get_artist(name, genre=""):
    artist = find_or_create(Artist, name=name)
    if genre and not artist.genre:
        artist.genre = genre
        artist.save()
    return artist


class Command(BaseCommand):
    help = "Delete all concerts, then import them from a CSV file"

    def add_arguments(self, parser):
        parser.add_argument("csv_path")
        parser.add_argument("--dry-run", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        created = skipped = 0

        with open(options["csv_path"], newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            reader.fieldnames = [h.strip().lower() for h in reader.fieldnames or []]
            missing = REQUIRED - set(reader.fieldnames)
            if missing:
                raise CommandError(f"Missing columns: {', '.join(sorted(missing))}")

            # Inside the transaction: undone if the import fails or is a dry run.
            _, counts = Concert.objects.all().delete()
            deleted = counts.get(Concert._meta.label, 0)
            deleted_photos = counts.get("project.Photo", 0)

            for line, row in enumerate(reader, start=2):
                row = {k: (v or "").strip() for k, v in row.items() if k}
                if not any(row.values()):
                    continue  # blank row

                try:
                    date = parse_date(row["date"])
                    artist = get_artist(row["artist"], row.get("genre", ""))
                    venue = find_or_create(
                        Venue, name=row["venue"], city=row["city"], state=row["state"])

                    if Concert.objects.filter(artist=artist, venue=venue, date=date).exists():
                        skipped += 1  # same show listed twice in the CSV
                        continue

                    opener = row.get("opener", "")
                    concert = Concert(
                        artist=artist,
                        opener=get_artist(opener) if opener else None,
                        venue=venue,
                        date=date,
                        rating=parse_rating(row.get("rating", "")),
                        notes=row.get("notes", ""),
                        companions=row.get("companions", ""),
                        is_upcoming=parse_upcoming(row.get("is_upcoming", ""), date),
                    )
                    concert.full_clean()  # enforces the rating rules in models.py
                    concert.save()
                    created += 1
                except (ValueError, ValidationError) as e:
                    # stops the import and undoes everything
                    raise CommandError(f"Line {line}: {e}")

        if not created:
            raise CommandError("No concerts found in the CSV, so nothing was deleted")

        summary = (f"{deleted} concerts and {deleted_photos} photos deleted, "
                   f"{created} concerts added, {skipped} duplicate rows skipped")
        if options["dry_run"]:
            transaction.set_rollback(True)
            summary += " (dry run, nothing changed)"
        self.stdout.write(summary)