from django.db import models

class SavedEvent(models.Model):
    event_id = models.CharField(max_length=100)
    name = models.CharField(max_length=200)
    venue = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    date = models.DateField()


    image = models.URLField(max_length=1000, blank=True)
    url = models.URLField(max_length=1000, blank=True)
    seatmap = models.URLField(max_length=1000, blank=True)
    address = models.CharField(max_length=300, blank=True)
    state = models.CharField(max_length=100, blank=True)
    time=models.CharField(max_length=50, blank=True)

    notes = models.TextField(blank=True)

    def __str__(self):
        return self.name