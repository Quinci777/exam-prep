from django.core.cache import cache
from django.db.models import Count

from .models import Attempt, Question, Topic

TOPICS_KEY = "topics:v1"
STATS_KEY = "stats:global:v1"
TTL = 60


def _topic_key(slug):
    return f"topic:{slug}:questions:v1"


def _progress_key(user_id):
    return f"progress:{user_id}:v1"


def get_topics():
    cached = cache.get(TOPICS_KEY)
    if cached is not None:
        return cached, True
    rows = Topic.objects.annotate(question_count=Count("questions")).order_by("order", "title")
    payload = [
        {
            "slug": topic.slug,
            "title": topic.title,
            "summary": topic.summary,
            "question_count": topic.question_count,
        }
        for topic in rows
    ]
    cache.set(TOPICS_KEY, payload, TTL)
    return payload, False


def get_topic_card(slug):
    key = _topic_key(slug)
    cached = cache.get(key)
    if cached is not None:
        return cached, True
    topic = Topic.objects.get(slug=slug)
    payload = {
        "slug": topic.slug,
        "title": topic.title,
        "summary": topic.summary,
        "questions": [
            {"id": question.id, "external_id": question.external_id, "prompt": question.prompt}
            for question in topic.questions.order_by("order", "external_id")
        ],
    }
    cache.set(key, payload, TTL)
    return payload, False


def get_global_stats():
    cached = cache.get(STATS_KEY)
    if cached is not None:
        return {**cached, "from_cache": True}
    attempts = Attempt.objects.count()
    correct = Attempt.objects.filter(is_correct=True).count()
    stats = {
        "topics": Topic.objects.count(),
        "questions": Question.objects.count(),
        "attempts": attempts,
        "accuracy": round(100 * correct / attempts, 1) if attempts else 0.0,
    }
    cache.set(STATS_KEY, stats, TTL)
    return {**stats, "from_cache": False}


def get_user_progress(user):
    key = _progress_key(user.id)
    cached = cache.get(key)
    if cached is not None:
        return {**cached, "from_cache": True}

    topics = []
    for topic in Topic.objects.annotate(question_count=Count("questions", distinct=True)).order_by("order"):
        solved = (
            Attempt.objects.filter(user=user, is_correct=True, question__topic=topic)
            .values("question_id")
            .distinct()
            .count()
        )
        topics.append(
            {
                "slug": topic.slug,
                "title": topic.title,
                "question_count": topic.question_count,
                "solved": solved,
            }
        )
    attempts = Attempt.objects.filter(user=user).count()
    correct = Attempt.objects.filter(user=user, is_correct=True).count()
    payload = {
        "topics": topics,
        "attempts": attempts,
        "accuracy": round(100 * correct / attempts, 1) if attempts else 0.0,
        "recent": [
            {
                "id": attempt.id,
                "prompt": attempt.question.prompt,
                "topic": attempt.question.topic.title,
                "is_correct": attempt.is_correct,
                "created_at": attempt.created_at,
            }
            for attempt in Attempt.objects.filter(user=user).select_related("question__topic")[:8]
        ],
    }
    cache.set(key, payload, TTL)
    return {**payload, "from_cache": False}


def invalidate_after_attempt(user_id):
    slugs = list(Topic.objects.values_list("slug", flat=True))
    cache.delete_many(
        [TOPICS_KEY, STATS_KEY, _progress_key(user_id), *[_topic_key(slug) for slug in slugs]]
    )


def next_question(user, topic):
    solved_ids = Attempt.objects.filter(user=user, is_correct=True, question__topic=topic).values_list(
        "question_id", flat=True
    )
    pending = topic.questions.exclude(id__in=solved_ids).order_by("order", "external_id")
    question = pending.first()
    if question is None:
        question = topic.questions.order_by("?").first()
    return question


def record_attempt(user, question, choice):
    if choice.question_id != question.id:
        raise ValueError("вариант не относится к вопросу")
    attempt = Attempt.objects.create(
        user=user,
        question=question,
        choice=choice,
        is_correct=choice.is_correct,
    )
    invalidate_after_attempt(user.id)
    return attempt

