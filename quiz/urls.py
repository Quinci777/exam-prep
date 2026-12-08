from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("health/", views.health, name="health"),
    path("progress/", views.progress, name="progress"),
    path("topics/<slug:slug>/", views.topic_detail, name="topic"),
    path("topics/<slug:slug>/practice/", views.practice, name="practice"),
    path("topics/<slug:slug>/answer/", views.submit_answer, name="submit"),
    path("attempts/<int:attempt_id>/", views.attempt_detail, name="attempt"),
]
