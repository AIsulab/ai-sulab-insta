"""게시물 전용 회귀 검사. 표준 라이브러리 unittest + 기존 Playwright 사용."""
import unittest

from playwright.sync_api import sync_playwright

import make_post as M


class PostRenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def test_editorial_text_cannot_insert_markup(self):
        page = self.browser.new_page()
        self.addCleanup(page.close)
        text = '</div><script>window.injected=1</script>"&'
        page.set_content(M.typed(text))
        self.assertEqual(page.locator('script').count(), 0)
        self.assertEqual(page.locator('.type').get_attribute('data-text'), text)

    def test_time_seek_is_repeatable_and_hook_exists_at_zero(self):
        page = self.browser.new_page(viewport={'width':1080,'height':1350})
        self.addCleanup(page.close)
        page.set_content(M.document(1))
        page.evaluate('document.fonts.ready')
        page.evaluate('window.seek(0)')
        self.assertTrue(page.locator('h1').is_visible())
        self.assertIn('질문 3개', page.locator('h1').inner_text())
        zero = page.screenshot()
        page.evaluate('window.seek(5.9)')
        end = page.screenshot()
        self.assertNotEqual(zero, end)
        page.evaluate('window.seek(0)')
        self.assertEqual(zero, page.screenshot())
        page.evaluate('window.seek(5.9)')
        self.assertEqual(end, page.screenshot())

    def test_reel_title_and_subtitle_stay_in_safe_area(self):
        page = self.browser.new_page(viewport={'width':1080,'height':1920})
        self.addCleanup(page.close)
        for number in range(1,9):
            with self.subTest(slide=number):
                page.set_content(M.document(number,reel=True))
                page.evaluate('document.fonts.ready')
                for time in (0,1.25,2.5,3.75,4.99):
                    page.evaluate('(t)=>window.seek(t)',time)
                    for selector in ('h1','.subtitle'):
                        box=page.locator(selector).bounding_box()
                        self.assertGreaterEqual(box['y'],230)
                        self.assertLessEqual(box['y']+box['height'],1540)
                    self.assertTrue(page.locator('.subtitle').inner_text())
                page.evaluate('window.seek(5.98,4.98)')
                for node in page.locator('.type').all():
                    self.assertEqual(node.inner_text(),node.get_attribute('data-text'))


if __name__=='__main__':
    unittest.main(verbosity=2)
