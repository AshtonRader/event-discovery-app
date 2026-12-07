from django.urls import path
from events import views

urlpatterns = [
    path('', views.home, name='home'),
    path('save/', views.save_event, name='save_event'),
    path('saved/', views.saved_events, name='saved_events'),
    path('update/<int:event_id>/', views.update_event, name='update_event'),
    path('delete/<int:event_id>/', views.delete_event, name='delete_event'),
]