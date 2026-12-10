"""keep.md의 기능 한 줄이 테스트 하나다. 지키는 것은 「옳은 동작」이 아니라 「지금 동작」이다.

기대값(tests/expected/)은 원본(태그 legacy-start + .venv)이 실제로 낸 출력이다. 이 파일들은 고치지 않는다.
원본의 버그로 보이는 동작도 그대로 지킨다. 기대값 파일의 `bugs`와 아래 「원본 버그」 주석에 표시한다.
"""
from .support import Collector, ExampleSiteTestCase, as_json, load_expected


class KeepFeatureTests(Collector, ExampleSiteTestCase):

    def check(self, name, actual):
        expected = load_expected(name)
        self.assertEqual(as_json(actual), expected['value'], '「%s」이(가) 원본의 출력과 다르다' % name)

    # 메뉴
    def test_k1_menu(self):
        self.check('k1_menu', self.collect_k1_menu())

    # 블로그 순서
    def test_k2_blog_order(self):
        self.check('k2_blog_order', self.collect_k2_blog_order())

    # 블로그 태그
    def test_k3_blog_tag(self):
        self.check('k3_blog_tag', self.collect_k3_blog_tag())

    # 빵
    def test_k4_breads(self):
        self.check('k4_breads', self.collect_k4_breads())

    # 매장
    def test_k5_locations(self):
        self.check('k5_locations', self.collect_k5_locations())

    # 검색
    def test_k6_search(self):
        self.check('k6_search', self.collect_k6_search())

    # 문의
    def test_k7_contact(self):
        self.check('k7_contact', self.collect_k7_contact())

    # 외부 API
    def test_k8_api_pages(self):
        self.check('k8_api_pages', self.collect_k8_api_pages())

    # 데이터
    def test_k9_data(self):
        self.check('k9_data', self.collect_k9_data())
