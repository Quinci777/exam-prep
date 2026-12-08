from django.contrib import admin

from .models import Attempt, Choice, Question, Topic


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 0


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ("order", "title", "slug")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("external_id", "topic", "prompt")
    list_filter = ("topic",)
    inlines = [ChoiceInline]


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "question", "is_correct")
    list_filter = ("is_correct", "question__topic")
