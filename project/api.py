# File: project/api.py
# Author: Trevor Stellmach, tstell@bu.edu (12/6/26)
# Description: handles api usage in project

import requests
from datetime import date
from django.conf import settings

# Jambase API url
BASE_URL = "https://api.data.jambase.com/v3/events"

def search_concerts(artist=""):
    """returns list of concerts for an artist"""

    # API parameters
    params = {
        "eventType": "concert",
        "artistName": artist
    }

    # make request to API 
    resp = requests.get(
        BASE_URL,
        params=params,
        headers={"Authorization": f"Bearer {settings.JAMBASE_API_KEY}"},
        timeout=10
    )

    # checks if request failed
    resp.raise_for_status()

    # scrape response for each event
    results = []
    for e in resp.json().get("events", []):
        performers = e.get("performer", [])
        venue = e.get("location", {})
        address = venue.get("address", {})
        event_date = e["startDate"][:10]
        parsed_date = date.fromisoformat(event_date)

        # add to results list
        results.append({
            "artist": performers[0]["name"] if performers else e["name"],
            "opener": performers[1]["name"] if len(performers) > 1 else "", # blank if no opener
            "venue": venue.get("name", ""),
            "city": address.get("addressLocality", ""),
            "state": address.get("addressRegion", {}).get("alternateName", ""),
            "date": event_date,
            "month": parsed_date.strftime("%b").upper(),
            "day": parsed_date.day,
            "year": parsed_date.year,
            "url": e.get("url", ""),    # url to ticket site
        })
    return results


    

    

