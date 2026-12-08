from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.management import call_command
from django.template import Context, Template
from django.test import TestCase

from quiz.models import Attempt, Question
from quiz.services import STATS_KEY, get_global_stats


class ExamFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_exam")

    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user("tester", password="tester-pass-9")
        self.client.force_login(self.user)

    def test_home_lists_topics(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Реляционная модель")
        self.assertContains(response, "Нормализация")

    def test_correct_answer_is_stored(self):
        question = Question.objects.get(external_id="rel-01")
        choice = question.choices.get(is_correct=True)
        response = self.client.post(
            "/topics/relational/answer/",
            {"question_id": question.id, "choice_id": choice.id},
        )
        self.assertEqual(response.status_code, 302)
        attempt = Attempt.objects.get(user=self.user, question=question)
        self.assertTrue(attempt.is_correct)
        result = self.client.get(response["Location"])
        self.assertContains(result, "Верно")

    def test_wrong_choice_is_rejected_by_lookup(self):
        question = Question.objects.get(external_id="rel-01")
        other = Question.objects.get(external_id="sql-01").choices.first()
        response = self.client.post(
            "/topics/relational/answer/",
            {"question_id": question.id, "choice_id": other.id},
        )
        self.assertEqual(response.status_code, 404)
        self.assertFalse(Attempt.objects.filter(user=self.user).exists())

    def test_stats_land_in_cache(self):
        stats = get_global_stats()
        self.assertFalse(stats["from_cache"])
        self.assertIsNotNone(cache.get(STATS_KEY))
        again = get_global_stats()
        self.assertTrue(again["from_cache"])

    def test_attempt_count_is_declined(self):
        rendered = Template("{% load ru %}{{ n|ru_attempts }}").render(Context({"n": 1}))
        self.assertEqual(rendered, "1 попытка")

    def test_practice_requires_login(self):
        self.client.logout()
        response = self.client.get("/topics/sql/practice/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])
