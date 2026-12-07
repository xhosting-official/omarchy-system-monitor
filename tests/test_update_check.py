import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock,patch

SPEC=importlib.util.spec_from_file_location('updates',Path(__file__).parents[1]/'plugin/update_check.py')
m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)


class ReleaseCheckTests(unittest.TestCase):
    def test_request_has_fixed_https_source_and_no_credentials(self):
        response=Mock(status=200);response.read.return_value=b'{"tag_name":"v1.2.0"}'
        response.__enter__=Mock(return_value=response);response.__exit__=Mock(return_value=False)
        with patch.object(m.urllib.request,'build_opener') as opener:
            opener.return_value.open.return_value=response
            self.assertEqual(m.fetch_latest('1.1.1'),'1.2.0')
            request=opener.return_value.open.call_args.args[0]
            self.assertEqual(request.full_url,m.API)
            self.assertIsNone(request.get_header('Authorization'))
            self.assertIsNone(request.get_header('Cookie'))
            self.assertEqual(request.get_header('User-agent'),'Omarchy-System-Monitor/1.1.1')
            response.read.assert_called_once_with(m.MAX_BYTES+1)

    def test_numeric_version_order_and_no_downgrades(self):
        self.assertGreater(m.version('v1.10.0'),m.version('1.9.9'))
        with tempfile.TemporaryDirectory() as temporary:
            state=m.check('1.2.0',Path(temporary)/'cache',now=100000,fetch=lambda _: '1.1.1')
        self.assertEqual(state['status'],'current')

    def test_available_then_current_after_local_upgrade_uses_same_cache(self):
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/'cache';fetch=Mock(return_value='1.2.0')
            self.assertTrue(m.check('1.1.1',path,now=100000,fetch=fetch)['available'])
            self.assertEqual(m.check('1.2.0',path,now=100010,fetch=fetch)['status'],'current')
            fetch.assert_called_once()

    def test_daily_checks_and_manual_rate_limit(self):
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/'cache';fetch=Mock(return_value='1.2.0')
            for when,force in [(100000,False),(100010,True),(100061,True),(100070,False)]:
                m.check('1.2.0',path,force=force,now=when,fetch=fetch)
            self.assertEqual(fetch.call_count,2)
            m.check('1.2.0',path,now=200000,fetch=fetch)
            self.assertEqual(fetch.call_count,3)

    def test_failure_is_not_reported_as_up_to_date_and_is_cached(self):
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/'cache';fetch=Mock(side_effect=OSError('offline'))
            self.assertEqual(m.check('1.2.0',path,now=100000,fetch=fetch)['status'],'error')
            self.assertEqual(m.check('1.2.0',path,now=100001,fetch=fetch)['status'],'error')
            fetch.assert_called_once()

    def test_known_update_survives_an_offline_check(self):
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/'cache'
            m.check('1.1.0',path,now=100000,fetch=lambda _: '1.2.0')
            state=m.check('1.1.0',path,now=200000,fetch=Mock(side_effect=OSError()))
            self.assertTrue(state['available']);self.assertTrue(state['failed'])

    def test_corrupt_and_future_dated_caches_are_recovered(self):
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/'cache'
            for value in ('not JSON',json.dumps({'attempted_at':999999,'latest':'1.1.1'})):
                path.write_text(value);fetch=Mock(return_value='1.2.0')
                m.check('1.2.0',path,now=100000,fetch=fetch)
                fetch.assert_called_once()

    def test_remote_version_is_strict_and_bounded(self):
        for value in ['<img src=x>','1.2.0-rc1','01.2.0','1234567.0.0','1.2.0;true']:
            with self.assertRaises(ValueError):m.version(value)

    def test_untrusted_redirect_is_rejected(self):
        with self.assertRaises(ValueError):
            m.SameHostRedirect().redirect_request(None,None,302,'',{},'http://example.invalid/')

    def test_response_size_and_prerelease_are_rejected(self):
        for raw in [b'x'*(m.MAX_BYTES+1),json.dumps({'tag_name':'v1.2.0','prerelease':True}).encode()]:
            response=Mock(status=200);response.read.return_value=raw
            response.__enter__=Mock(return_value=response);response.__exit__=Mock(return_value=False)
            with patch.object(m.urllib.request,'build_opener') as opener:
                opener.return_value.open.return_value=response
                with self.assertRaises(ValueError):m.fetch_latest('1.1.1')
