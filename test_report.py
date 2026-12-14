import io
import json
import sys
import unittest
from unittest.mock import patch, Mock
from report import report, run


class SearchTest(unittest.TestCase):
    def test_demo(self):
        with patch.object(sys, 'argv', ['report.py']), patch('sys.stdout', new_callable=io.StringIO) as out:
            run()
            rows = json.loads(out.getvalue())['report']
            self.assertEqual([r['replies_per_1000_views'] for r in rows], [15, 4, None])

    def test_missing(self):
        self.assertEqual(len(report([{}, {'id': None}])), 2)
        self.assertEqual(report([]), [])

    def test_duplicate(self):
        self.assertEqual(len(report([{'id': '123'}, {'id': 123}])), 1)

    def test_zero(self):
        rows = report([{'metrics': {'views': v, 'comments': 0}} for v in [0, '200', None]])
        self.assertEqual([r['replies_per_1000_views'] for r in rows], [0, None, None])

    def test_query(self):
        sdk = Mock()
        call = sdk.OneFeedAPI.return_value.call
        call.return_value = {'data': {'items': []}, 'page': {'has_more': True}}
        with patch.dict(sys.modules, onefeedapi=sdk), patch.object(sys, 'argv', [
                'report.py', '--live', 'from:example coffee', '--sort', 'popular',
                '--max-price', '0.04']), patch('sys.stdout', new_callable=io.StringIO):
            run()
        call.assert_called_once()
        self.assertEqual(call.call_args.args, ('x.posts.search', {
            'query': 'from:example coffee', 'sort': 'popular'}))
        self.assertEqual(call.call_args.kwargs['max_price'], '0.04')
