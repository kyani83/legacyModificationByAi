from django import template
from django.conf import settings
from django.utils.html import format_html

register = template.Library()


@register.simple_tag
def fontawesome_css():
    """
    Font Awesome CSS 주소를 돌려준다. head.html의 `{% fontawesome_css %}`가 쓴다.
    wagtailfontawesome 패키지를 앱으로 등록하지 않으므로 같은 이름의 태그를 여기서 준다(출력은 원본과 같다).
    """
    return format_html(
        '<link rel="stylesheet" href="{}wagtailfontawesome/css/fontawesome.css">',
        settings.STATIC_URL,
    )
