from django.conf import settings
from django.db import models


class Topic(models.Model):
    slug = models.SlugField(max_length=64, unique=True)
    title = models.CharField(max_length=200)
    summary = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return self.title


class Question(models.Model):
    topic = models.ForeignKey(Topic, related_name="questions", on_delete=models.CASCADE)
    external_id = models.CharField(max_length=32, unique=True)
    prompt = models.TextField()
    explanation = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "external_id"]

    def __str__(self):
        return self.external_id


class Choice(models.Model):
    question = models.ForeignKey(Question, related_name="choices", on_delete=models.CASCADE)
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.text


class Attempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="attempts", on_delete=models.CASCADE)
    question = models.ForeignKey(Question, related_name="attempts", on_delete=models.CASCADE)
    choice = models.ForeignKey(Choice, related_name="attempts", on_delete=models.PROTECT)
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        mark = "верно" if self.is_correct else "ошибка"
        return f"{self.user} · {self.question.external_id} · {mark}"
