"""기능 테스트 도구: 예제 데이터 준비, 시각 고정, 유저가 보는 글 · 순서 · 링크 추출.

- 지키는 것은 「옳은 동작」이 아니라 「지금 동작」이다. 기대값은 원본(legacy-start + .venv)이 낸 출력이다.
- `wagtail` 모듈을 가져오지 않는다(`apps.get_model`만 쓴다). 판이 올라가도 같은 파일로 돈다.
- HTML의 세부(클래스 · 래퍼)가 아니라 글자 · 순서 · 링크를 본다.
"""
import contextlib
import datetime as _dt
import io
import json
import re
import shutil
import tempfile
from pathlib import Path
from unittest import mock

from bs4 import BeautifulSoup
from django.apps import apps
from django.core import mail
from django.core.management import call_command
from django.test import Client, TestCase, override_settings

HOST = '127.0.0.1:8000'  # 예제 데이터의 사이트(Site) 주소
EXPECTED_DIR = Path(__file__).parent / 'expected'
HEADING = re.compile(r'^h[1-6]$')

# 시각을 고정한다. 2022-04-11은 월요일이다.
DEFAULT_NOW = _dt.datetime(2022, 4, 11, 10, 0)
INSTANTS = [
    ('월 03:00', _dt.datetime(2022, 4, 11, 3, 0)),
    ('월 08:00', _dt.datetime(2022, 4, 11, 8, 0)),
    ('월 10:00', _dt.datetime(2022, 4, 11, 10, 0)),
    ('월 18:00', _dt.datetime(2022, 4, 11, 18, 0)),
    ('월 18:01', _dt.datetime(2022, 4, 11, 18, 1)),
    ('화 10:00', _dt.datetime(2022, 4, 12, 10, 0)),
    ('수 10:00', _dt.datetime(2022, 4, 13, 10, 0)),
    ('목 10:00', _dt.datetime(2022, 4, 14, 10, 0)),
    ('금 10:00', _dt.datetime(2022, 4, 15, 10, 0)),
    ('토 10:00', _dt.datetime(2022, 4, 16, 10, 0)),
    ('일 10:00', _dt.datetime(2022, 4, 17, 10, 0)),
]


def clock(moment):
    """앱 코드를 고치지 않고 매장의 「지금」을 고정한다(locations/models.py의 datetime을 바꿔 끼운다)."""
    class Fixed(_dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return moment
    return mock.patch('bakerydemo.locations.models.datetime', Fixed)


def norm(value):
    return re.sub(r'\s+', ' ', value or '').strip()


def soup(response):
    return BeautifulSoup(response.content.decode('utf-8'), 'html.parser')


def text(node):
    return norm(node.get_text(' ')) if node is not None else ''


def main_of(page):
    return page.find('main') or page


def cards(main):
    """제목(머리글)이 든 링크 = 목록의 카드. 제목 · 주소 · 카드에 보이는 글을 순서대로."""
    found = []
    for a in main.find_all('a', href=True):
        heading = a.find(HEADING)
        if heading is not None:
            found.append({'title': text(heading), 'href': a['href'], 'text': text(a)})
    return found


def menu_of(page):
    """☰ 단추가 가리키는 메뉴의 글자 · 링크 · 깊이(하위 메뉴는 1)."""
    button = page.find('button', attrs={'data-target': True})
    nav = page.find(id=button['data-target'].lstrip('#')) if button else None
    items = []
    if nav is not None:
        for a in nav.find_all('a', href=True):
            depth = 0
            for parent in a.parents:
                if parent is nav:
                    break
                if parent.name == 'ul':
                    depth += 1
            items.append([text(a), a['href'], depth - 1])
    return {
        'toggle': {'label': button.get('aria-label') if button else None, 'opens_menu': nav is not None},
        'items': items,
    }


def load_expected(name):
    path = EXPECTED_DIR / (name + '.json')
    with open(path, encoding='utf-8') as handle:
        return json.load(handle)


def as_json(value):
    return json.loads(json.dumps(value, ensure_ascii=False))


class ExampleSiteTestCase(TestCase):
    """원본 서버와 같은 예제 데이터(load_initial_data)를 테스트 DB에 넣는다. 이미지는 임시 폴더에 둔다."""

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.mkdtemp(prefix='bakery-media-')
        cls._override = override_settings(MEDIA_ROOT=cls._media)
        cls._override.enable()
        try:
            super().setUpClass()
        except BaseException:
            cls._override.disable()
            shutil.rmtree(cls._media, ignore_errors=True)
            raise

    @classmethod
    def tearDownClass(cls):
        try:
            super().tearDownClass()
        finally:
            cls._override.disable()
            shutil.rmtree(cls._media, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            call_command('load_initial_data')

    def setUp(self):
        self.client = Client(HTTP_HOST=HOST, raise_request_exception=False)
        patcher = clock(DEFAULT_NOW)
        patcher.start()
        self.addCleanup(patcher.stop)

    def get(self, url, data=None, **extra):
        return self.client.get(url, data, **extra)


class Collector:
    """화면에서 유저가 보는 것을 뽑는다. 테스트는 이 값을 기대값과 견주고, 기대값은 원본에 같은 함수를 돌려 만들었다."""

    def collect_k1_menu(self):
        home_page = soup(self.get('/'))
        home_menu = menu_of(home_page)
        logo = [[text(a), a['href']] for a in home_page.find_all('a', href=True) if text(a) == 'The Wagtail Bakery']
        visits = []
        for label, href, depth in home_menu['items']:
            response = self.get(href)
            page = soup(response)
            heading = page.find('h1')
            visits.append({
                'link': [label, href, depth],
                'status': response.status_code,
                'heading': text(heading),
                'menu_same_as_home': menu_of(page)['items'] == home_menu['items'],
            })
        return {'logo': logo, 'home_menu': home_menu, 'visits': visits}

    def collect_k2_blog_order(self):
        page = soup(self.get('/blog/'))
        main = main_of(page)
        return {'heading': text(main.find('h1')), 'posts': cards(main)}

    def collect_k3_blog_tag(self):
        index = soup(self.get('/blog/'))
        main = main_of(index)
        tag_links = [[text(a), a['href']] for a in main.find_all('a', href=True) if '/tags/' in a['href']]
        tags = []
        for label, href in tag_links:
            response = self.get(href, follow=True)
            page = soup(response)
            body = main_of(page)
            viewing = page.find(string=re.compile('Viewing all blog posts by'))
            tags.append({
                'link': [label, href],
                'redirects': [[url, status] for url, status in response.redirect_chain],
                'status': response.status_code,
                'heading': text(body.find('h1')),
                'viewing': norm(viewing.parent.get_text(' ')) if viewing else None,
                'tag_links_on_page': [text(a) for a in body.find_all('a', href=True) if '/tags/' in a['href']],
                'posts': [[c['title'], c['href']] for c in cards(body)],
            })
        return {'tag_links': tag_links, 'tags': tags}

    def collect_k4_breads(self):
        page = soup(self.get('/breads/'))
        main = main_of(page)
        listing = cards(main)
        pager = page.find('nav', attrs={'aria-label': 'Pagination'})
        details = {}
        for card in listing:
            if card['title'] in ('Anadama', 'Anpan'):
                detail = soup(self.get(card['href']))
                details[card['title']] = text(main_of(detail))
        return {
            'heading': text(main.find('h1')),
            'breads': listing,
            'pagination': {
                'text': text(pager),
                'links': [[text(a), a['href']] for a in pager.find_all('a', href=True)] if pager else [],
            },
            'details': details,
        }

    def collect_k5_locations(self):
        page = soup(self.get('/locations/'))
        main = main_of(page)
        listing = cards(main)
        out = {
            'addresses': [text(a) for a in main.find_all('address')],
            'maps': [[text(a), a['href']] for a in main.find_all('a', href=True) if text(a) == 'Map'],
            'locations': [],
        }
        status_line = re.compile(r'(This location is currently open|Sorry, this location is currently closed)')
        for card in listing:
            detail = soup(self.get(card['href']))
            entry = {
                'title': card['title'],
                'href': card['href'],
                'address': text(detail.find('address')),
                'hours': [text(t) for t in detail.find_all('time')],
                'status': {},
            }
            for label, moment in INSTANTS:
                with clock(moment):
                    found = status_line.search(text(soup(self.get(card['href']))))
                entry['status'][label] = found.group(1) if found else None
            out['locations'].append(entry)
        return out

    def collect_k6_search(self):
        result = {}
        for query in ['circus', 'circuses', 'Anadama', 'Reykjavik', 'bread', 'zzzzqq', '']:
            response = self.get('/search/', {'q': query})
            page = soup(response)
            main = main_of(page)
            items = [
                {'text': text(li), 'links': [a['href'] for a in li.find_all('a', href=True)]}
                for li in main.find_all('li') if li.find('h4') is not None
            ]
            result[query or '(빈 검색어)'] = {'status': response.status_code, 'results': items, 'page_text': text(main)}
        second = self.get('/search/', {'q': 'bread', 'page': 2})
        result['bread (2쪽)'] = {
            'status': second.status_code,
            'results': [text(li) for li in main_of(soup(second)).find_all('li') if li.find('h4') is not None],
        }
        return result

    def collect_k7_contact(self):
        mail.outbox.clear()
        FormPage = apps.get_model('base', 'FormPage')
        FormSubmission = apps.get_model('wagtailforms', 'FormSubmission')
        form_page = FormPage.objects.get(slug='contact-us')
        names = [field.clean_name for field in form_page.form_fields.all()]

        page = soup(self.get('/contact-us/'))
        form = page.find('form', attrs={'method': re.compile('post', re.I)})
        shown = {
            'heading': text(main_of(page).find('h1')),
            'labels': [text(label) for label in form.find_all('label')],
            'choices': [[text(o) for o in select.find_all('option')] for select in form.find_all('select')],
            'help': [text(p) for p in form.find_all('p')],
            'form_text': text(form),
        }

        data = {
            'subject': 'Cake order',
            'your_name': 'Mina Park',
            'your_email': 'mina@example.com',
            'purpose': 'Question',
            'body': 'Do you bake gluten-free bread?',
        }
        assert sorted(data) == sorted(names), (sorted(data), sorted(names))

        before = FormSubmission.objects.count()
        sent = self.client.post('/contact-us/', data)
        thanks = soup(sent)
        saved = FormSubmission.objects.order_by('-id').first()
        form_data = saved.form_data
        if isinstance(form_data, str):
            form_data = json.loads(form_data)
        valid = {
            'status': sent.status_code,
            'page_text': text(main_of(thanks)),
            'saved_count_change': FormSubmission.objects.count() - before,
            'saved_form_data': form_data,
            'mails': [
                {'subject': m.subject, 'to': list(m.to), 'from': m.from_email, 'body': m.body}
                for m in mail.outbox
            ],
        }

        def without(field):
            mail.outbox.clear()
            before = FormSubmission.objects.count()
            broken = dict(data)
            del broken[field]
            again = self.client.post('/contact-us/', broken)
            return {
                'status': again.status_code,
                'required_messages': [norm(t) for t in soup(again).find_all(string=re.compile('required', re.I))],
                'saved_count_change': FormSubmission.objects.count() - before,
                'mails': len(mail.outbox),
            }

        return {
            'form': shown,
            'valid_send': valid,
            'missing_name': without('your_name'),
            'missing_subject': without('subject'),
        }

    def collect_k8_api_pages(self):
        out = {}
        for name, url in [
            ('default', '/api/v2/pages/'),
            ('offset_20', '/api/v2/pages/?offset=20'),
            ('limit_100', '/api/v2/pages/?limit=100'),
        ]:
            response = self.get(url)
            out[name] = {
                'status': response.status_code,
                'content_type': response['Content-Type'],
                'json': json.loads(response.content),
            }
        return out

    def collect_k9_data(self):
        Page = apps.get_model('wagtailcore', 'Page')
        Image = apps.get_model('wagtailimages', 'Image')
        pages = list(
            Page.objects.order_by('path').values_list(
                'id', 'title', 'slug', 'url_path', 'live', 'show_in_menus',
                'content_type__app_label', 'content_type__model',
            )
        )
        images = list(Image.objects.order_by('id').values_list('id', 'title', 'file'))
        opened = []
        for page in Page.objects.filter(depth__gt=1).order_by('path'):
            response = self.get(page.url)
            opened.append([page.url_path, page.url, response.status_code])
        return {
            'page_count': len(pages),
            'image_count': len(images),
            'pages': pages,
            'images': images,
            'opened': opened,
        }
