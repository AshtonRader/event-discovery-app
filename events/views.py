import os
import requests
from datetime import datetime
from django.shortcuts import render, redirect, get_object_or_404
from .models import SavedEvent
from django.http import JsonResponse
from django.core.exceptions import ValidationError


def home(request):
    events = []
    error = ''
    searched = False

    classification = request.GET.get('classification', '').strip()
    city = request.GET.get('city', '').strip()

    if classification and city:
        searched = True

        url = 'https://app.ticketmaster.com/discovery/v2/events.json'

        params = {
            'apikey': os.environ.get('TICKETMASTER_API_KEY', ''),
            'classificationName': classification,
            'city': city,
            'sort': 'date,asc',
            'size': 20
        }

        try:
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()

            data = response.json()

            for event in data.get('_embedded', {}).get('events', []):
                images = event.get('images', [])
                image = {}

                for img in images:
                    if img.get('width', 0) * img.get('height', 0) > image.get('width', 0) * image.get('height', 0):
                        image = img

                venues = event.get('_embedded', {}).get('venues', [])
                venue = venues[0] if venues else {}

                start = event.get('dates', {}).get('start', {})

                date = start.get('localDate', '')
                time = start.get('localTime', '')

                formatted_date = 'Date TBA'
                formatted_time = 'Time TBA'

                if date:
                    formatted_date = datetime.strptime(date, '%Y-%m-%d').strftime('%a %b %d %Y')

                if time:
                    formatted_time = datetime.strptime(time, '%H:%M:%S').strftime('%I:%M %p').lstrip('0')

                events.append({
                    'id': event.get('id', ''),
                    'name': event.get('name', 'Event name unavailable'),
                    'image': image.get('url', ''),
                    'url': event.get('url', ''),
                    'date': formatted_date,
                    'raw_date': date,
                    'time': formatted_time,
                    'venue': venue.get('name', 'Venue TBA'),
                    'city': venue.get('city', {}).get('name', ''),
                    'state': venue.get('state', {}).get('name', ''),
                    'address': venue.get('address', {}).get('line1', ''),
                    'seatmap': event.get('seatmap', {}).get('staticUrl', '')
                })

        except requests.RequestException:
            error = 'Unable to retrieve events. Please try again.'

    elif classification or city:
        error = 'Please enter both a classification and city.'

    saved_ids = list(SavedEvent.objects.values_list('event_id', flat=True))

    context = {
        'events': events,
        'classification': classification,
        'city': city,
        'error': error,
        'searched': searched,
        'saved_ids': saved_ids
    }

    return render(request, 'ticketmaster.html', context)

def save_event(request):
    if request.method == 'POST':

        existing_event = SavedEvent.objects.filter(
            event_id=request.POST.get('event_id', '')
        ).first()

        if existing_event:
            existing_event.delete()
            return JsonResponse({'success': True, 'saved': False})

        event = SavedEvent(
            event_id=request.POST.get('event_id', ''),
            name=request.POST.get('name', ''),
            venue=request.POST.get('venue', ''),
            city=request.POST.get('city', ''),
            date=request.POST.get('date', ''),

            image=request.POST.get('image', ''),
            url=request.POST.get('url', ''),
            seatmap=request.POST.get('seatmap', ''),
            address=request.POST.get('address', ''),
            state=request.POST.get('state', ''),
            time=request.POST.get('time', ''),
        )

        try:
            event.full_clean()
        except ValidationError as e:
            print(e.message_dict)
            return JsonResponse({'success': False}, status=400)

        SavedEvent.objects.get_or_create(
            event_id=event.event_id,
            defaults={
                'name': event.name,
                'venue': event.venue,
                'city': event.city,
                'date': event.date,

                'image': event.image,
                'url': event.url,
                'seatmap': event.seatmap,
                'address': event.address,
                'state': event.state,
                'time': event.time,
            }
        )

        return JsonResponse({'success': True, 'saved': True})

    return JsonResponse({'success': False}, status=405)

def saved_events(request):
    events = SavedEvent.objects.all()

    context = {
        'events': events
    }

    return render(request, 'saved_events.html', context)

def update_event(request, event_id):
    event = get_object_or_404(SavedEvent, pk=event_id)

    if request.method == 'POST':
        event.notes = request.POST.get('notes', '')
        event.save()

    return redirect('saved_events')

def delete_event(request, event_id):
    event = get_object_or_404(SavedEvent, pk=event_id)

    if request.method == 'POST':
        event.delete()

    return redirect('saved_events')