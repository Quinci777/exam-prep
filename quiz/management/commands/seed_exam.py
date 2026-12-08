import json

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from quiz.models import Choice, Question, Topic
from quiz.services import invalidate_after_attempt


class Command(BaseCommand):
    help = "Загружает банк вопросов и демо-пользователей."

    def handle(self, *args, **options):
        bank = json.loads(settings.BANK_PATH.read_text(encoding="utf-8"))
        created_questions = 0
        for index, topic_data in enumerate(bank["topics"], start=1):
            topic, _ = Topic.objects.update_or_create(
                slug=topic_data["slug"],
                defaults={
                    "title": topic_data["title"],
                    "summary": topic_data["summary"],
                    "order": index,
                },
            )
            for q_index, question_data in enumerate(topic_data["questions"], start=1):
                question, created = Question.objects.get_or_create(
                    external_id=question_data["id"],
                    defaults={
                        "topic": topic,
                        "prompt": question_data["prompt"],
                        "explanation": question_data["explanation"],
                        "order": q_index,
                    },
                )
                if not created:
                    question.topic = topic
                    question.prompt = question_data["prompt"]
                    question.explanation = question_data["explanation"]
                    question.order = q_index
                    question.save(update_fields=["topic", "prompt", "explanation", "order"])
                    continue
                for choice_index, choice_data in enumerate(question_data["choices"], start=1):
                    Choice.objects.create(
                        question=question,
                        text=choice_data["text"],
                        is_correct=choice_data["correct"],
                        order=choice_index,
                    )
                created_questions += 1

        if not User.objects.filter(username="student").exists():
            User.objects.create_user("student", password="student")
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin")

        invalidate_after_attempt(0)
        self.stdout.write(self.style.SUCCESS(f"Новых вопросов: {created_questions}"))
