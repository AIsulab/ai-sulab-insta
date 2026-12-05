import json
import multiprocessing
import tempfile
import unittest
from pathlib import Path
from sulab.foundation import WorkRegistry, inspect_content, inventory


def contender(db, owner, start, results):
    registry = WorkRegistry(db)
    start.wait()
    try:
        registry.claim('task', owner, 'dev/test', ['code'], now=100)
        results.put('claimed')
    except ValueError:
        results.put('busy')
    finally:
        registry.close()


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'work.db'
        self.registry = WorkRegistry(self.path)

    def tearDown(self):
        self.registry.close()
        self.temp.cleanup()

    def test_conflict_rolls_back_entire_claim(self):
        self.registry.claim('one', 'codex', 'dev/one', ['z'], now=100)
        with self.assertRaises(ValueError):
            self.registry.claim('two', 'claude', 'dev/two', ['a', 'z'], now=101)
        self.assertEqual([r['resource'] for r in self.registry.list(now=101)], ['z'])
        self.assertEqual(self.registry.db.execute('SELECT COUNT(*) FROM events').fetchone()[0], 1)

    def test_owner_can_renew_but_other_branch_cannot(self):
        self.registry.claim('one', 'codex', 'dev/one', ['code'], ttl=5, now=100)
        self.registry.claim('one', 'codex', 'dev/one', ['code'], ttl=10, now=101)
        with self.assertRaises(ValueError):
            self.registry.claim('one', 'codex', 'dev/two', ['code'], now=102)
        self.assertEqual(self.registry.list(now=106)[0]['expires'], 111)

    def test_expiry_reclaim_and_release_ownership(self):
        self.registry.claim('one', 'codex', 'dev/one', ['code'], ttl=5, now=100)
        self.assertFalse(self.registry.list(now=105)[0]['active'])
        self.registry.claim('two', 'claude', 'dev/two', ['code'], now=105)
        self.assertEqual(self.registry.release('one', 'codex', 'dev/one'), 0)
        self.assertEqual(self.registry.release('two', 'claude', 'dev/two'), 1)
        self.assertEqual(self.registry.list(), [])

    def test_production_branch_and_invalid_ttl_rejected(self):
        for branch, ttl in [('main', 5), ('master', 5), ('dev/test', 0), ('dev/test', 86401)]:
            with self.assertRaises(ValueError):
                self.registry.claim('one', 'codex', branch, ['code'], ttl=ttl)

    def test_concurrent_processes_have_one_winner(self):
        ctx = multiprocessing.get_context('spawn')
        start, results = ctx.Event(), ctx.Queue()
        processes = [ctx.Process(target=contender, args=(self.path, owner, start, results))
                     for owner in ('codex', 'claude')]
        try:
            for process in processes:
                process.start()
            start.set()
            answers = [results.get(timeout=15) for _ in processes]
            for process in processes:
                process.join(15)
                self.assertEqual(process.exitcode, 0)
            self.assertEqual(sorted(answers), ['busy', 'claimed'])
        finally:
            for process in processes:
                if process.is_alive():
                    process.terminate()
                    process.join()
            results.close()


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name) / 'sample'
        self.folder.mkdir()
        self.content = dict(id='sample', category='AI NEWS', source='unverified claim',
                            caption_ko='caption', slides=[dict(type='cover', title='cover'),
                            dict(type='body', title='body', body='text', num=1, visual='chat'),
                            dict(type='cta', title='cta', body='share')])

    def tearDown(self):
        self.temp.cleanup()

    def inspect(self):
        (self.folder / 'content.json').write_text(json.dumps(self.content))
        return inspect_content(self.folder)

    def test_legacy_content_never_implies_approval(self):
        (self.folder / 'published.json').write_text(json.dumps({'instagram': '', 'youtube': 'https://youtube.com/shorts/example'}))
        result = self.inspect()
        self.assertEqual(result['errors'], [])
        self.assertFalse(result['publish_allowed'])
        self.assertFalse(result['source_verified'])
        self.assertEqual(result['publication_records']['instagram']['status'], 'unknown')
        self.assertEqual(result['publication_records']['youtube']['status'], 'recorded_unverified')

    def test_recorded_assets_and_path_traversal(self):
        self.content.update(theme='recorded', slides=[{'type': 'video', 'file': '../secret.mp4'}])
        self.assertIn('slide 1: asset escapes content folder', self.inspect()['errors'])
        self.content['slides'][0]['file'] = '01.mp4'
        self.assertIn('slide 1: recorded asset missing', self.inspect()['errors'])
        (self.folder / '01.mp4').touch()
        self.assertEqual(self.inspect()['errors'], [])

    def test_symlink_asset_escape(self):
        outside = Path(self.temp.name) / 'private.mp4'
        outside.touch()
        (self.folder / 'clip.mp4').symlink_to(outside)
        self.content.update(theme='recorded', slides=[{'type': 'video', 'file': 'clip.mp4'}])
        self.assertIn('slide 1: asset escapes content folder', self.inspect()['errors'])

    def test_malformed_shapes_and_caption_limit(self):
        self.content.update(slides=[None], source='')
        (self.folder / 'caption.txt').write_text('x' * 2201)
        result = self.inspect()
        self.assertIn('source must be a nonempty string', result['errors'])
        self.assertIn('slide 1: must be an object', result['errors'])
        self.assertIn('caption exceeds Instagram 2200 characters', result['errors'])

    def test_invalid_visual_shape_is_reported(self):
        self.content['slides'][1]['visual'] = []
        self.assertIn('slide 2: unsupported visual', self.inspect()['errors'])

    def test_invalid_json_and_nonobject(self):
        path = self.folder / 'content.json'
        for text in ('{', '[]'):
            path.write_text(text)
            self.assertTrue(inspect_content(self.folder)['errors'])

    def test_repository_content_compatibility(self):
        result = inventory(Path(__file__).resolve().parents[1])
        self.assertGreaterEqual(len(result['contents']), 4)
        self.assertEqual(result['error_count'], 0)
        self.assertTrue(all(v == 'not_verified' for v in result['channels'].values()))

    def test_recorded_build_fails_before_overwriting_caption(self):
        import build
        self.content['theme'] = 'recorded'
        self.inspect()
        caption = self.folder / 'caption.txt'
        caption.write_text('preserve this')
        with self.assertRaisesRegex(ValueError, 'tools/rec/'):
            build.main(self.folder)
        self.assertEqual(caption.read_text(), 'preserve this')


if __name__ == '__main__':
    unittest.main()
