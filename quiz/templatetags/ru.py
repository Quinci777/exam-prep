from django import template

register = template.Library()


@register.filter
def ru_attempts(value):
    number = int(value)
    last = number % 10
    last_two = number % 100
    if last == 1 and last_two != 11:
        word = "попытка"
    elif last in (2, 3, 4) and last_two not in (12, 13, 14):
        word = "попытки"
    else:
        word = "попыток"
    return f"{number} {word}"
