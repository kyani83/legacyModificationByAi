import json
import os
import tempfile

from django.conf import settings
from django.core.files.storage import default_storage, FileSystemStorage
from django.core.management.base import BaseCommand
from django.core.management import call_command

from wagtail.models import Locale, Site, Page

# 검색 기록 모델은 wagtail.search에서 wagtail.contrib.search_promotions 앱으로 옮겨졌다.
RENAMED_MODELS = {
    'wagtailsearch.query': 'wagtailsearchpromotions.query',
    'wagtailsearch.querydailyhits': 'wagtailsearchpromotions.querydailyhits',
}

# 옛 permission_type 값 → 지금 판의 페이지 권한 이름
PAGE_PERMISSIONS = {
    'add': 'add_page',
    'edit': 'change_page',
    'publish': 'publish_page',
    'lock': 'lock_page',
}


class Command(BaseCommand):
    def _copy_files(self, local_storage, path):
        """
        Recursively copy files from local_storage to default_storage. Used
        to automatically bootstrap the media directory (both locally and on
        cloud providers) with the images linked from the initial data (and
        included in MEDIA_ROOT).
        """
        directories, file_names = local_storage.listdir(path)
        for directory in directories:
            self._copy_files(local_storage, path + directory + '/')
        for file_name in file_names:
            with local_storage.open(path + file_name) as file_:
                default_storage.save(path + file_name, file_)

    def handle(self, **options):
        fixtures_dir = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures')
        fixture_file = os.path.join(fixtures_dir, 'bakerydemo.json')

        print("Copying media files to configured storage...")
        local_storage = FileSystemStorage(os.path.join(fixtures_dir, 'media'))
        self._copy_files(local_storage, '')  # file storage paths are relative

        # Wagtail creates default Site and Page instances during install, but we already have
        # them in the data load. Remove the auto-generated ones.
        if Site.objects.filter(hostname='localhost').exists():
            Site.objects.get(hostname='localhost').delete()
        if Page.objects.filter(title='Welcome to your new Wagtail site!').exists():
            Page.objects.get(title='Welcome to your new Wagtail site!').delete()

        # fixture는 옛 판의 앱 이름(wagtailsearch.query)으로 적혀 있다. fixture 파일은 그대로 두고,
        # 지금 판의 모델 이름으로 바꾼 임시 복사본을 읽는다.
        with open(fixture_file, encoding='utf-8') as handle:
            records = json.load(handle)
        default_locale_id = Locale.get_default().pk
        for record in records:
            record['model'] = RENAMED_MODELS.get(record['model'], record['model'])
            if record['model'] == 'wagtailcore.page':
                # 옛 fixture에는 페이지의 언어(locale)가 없다. 지금 판은 필수이므로 기본 언어를 넣는다.
                record['fields'].setdefault('locale', default_locale_id)
            if record['model'] == 'wagtailcore.grouppagepermission' and 'permission_type' in record['fields']:
                # 옛 판은 permission_type 글자, 지금 판은 권한(Permission) 자체를 가리킨다.
                codename = PAGE_PERMISSIONS[record['fields'].pop('permission_type')]
                record['fields']['permission'] = [codename, 'wagtailcore', 'page']
        fd, current_fixture = tempfile.mkstemp(suffix='.json')
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as handle:
                json.dump(records, handle)
            call_command('loaddata', current_fixture, verbosity=0)
        finally:
            os.remove(current_fixture)
        call_command('update_index', verbosity=0)

        print("Awesome. Your data is loaded! The bakery's doors are almost ready to open...")
