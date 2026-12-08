from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import SignUpForm
from .models import Attempt, Choice, Question, Topic
from .services import (
    get_global_stats,
    get_topic_card,
    get_topics,
    get_user_progress,
    next_question,
    record_attempt,
)


def health(request):
    from django.core.cache import cache
    from django.db import connection

    connection.ensure_connection()
    cache.set("health:ping", "ok", 10)
    cache_ok = cache.get("health:ping") == "ok"
    return JsonResponse({"status": "ok" if cache_ok else "degraded", "database": "up", "cache": "up" if cache_ok else "down"})


def home(request):
    topics, topics_cached = get_topics()
    return render(
        request,
        "quiz/home.html",
        {"topics": topics, "stats": get_global_stats(), "topics_cached": topics_cached},
    )


def topic_detail(request, slug):
    get_object_or_404(Topic, slug=slug)
    card, from_cache = get_topic_card(slug)
    return render(request, "quiz/topic.html", {"topic": card, "from_cache": from_cache})


@login_required
def practice(request, slug):
    topic = get_object_or_404(Topic, slug=slug)
    question = next_question(request.user, topic)
    if question is None:
        return render(request, "quiz/practice.html", {"topic": topic, "question": None})
    return render(
        request,
        "quiz/practice.html",
        {"topic": topic, "question": question, "choices": question.choices.all()},
    )


@login_required
@require_http_methods(["POST"])
def submit_answer(request, slug):
    topic = get_object_or_404(Topic, slug=slug)
    question = get_object_or_404(Question, pk=request.POST.get("question_id"), topic=topic)
    choice = get_object_or_404(Choice, pk=request.POST.get("choice_id"), question=question)
    attempt = record_attempt(request.user, question, choice)
    return redirect("attempt", attempt_id=attempt.id)


@login_required
def attempt_detail(request, attempt_id):
    attempt = get_object_or_404(
        Attempt.objects.select_related("question__topic", "choice"),
        pk=attempt_id,
        user=request.user,
    )
    correct = attempt.question.choices.get(is_correct=True)
    return render(
        request,
        "quiz/result.html",
        {"attempt": attempt, "correct": correct, "topic": attempt.question.topic},
    )


@login_required
def progress(request):
    return render(request, "quiz/progress.html", {"progress": get_user_progress(request.user)})


def signup(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("home")
    return render(request, "registration/signup.html", {"form": form})
