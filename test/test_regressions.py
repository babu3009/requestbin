#!/usr/bin/env python
"""
Regression tests for fixed bugs. Runs on the memory backend by default:

    python test/test_regressions.py

Set STORAGE_BACKEND (memory, redis or postgresql) and the matching connection
variables to run on another one. Use a throwaway database: the tests add data.
"""

import _setup  # noqa: F401
import os
import re
import shlex
import sys
import time
import unittest
import uuid
from io import BytesIO
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set before importing requestbin, so a developer's .env file cannot change them
os.environ.setdefault('STORAGE_BACKEND', 'memory')
os.environ.update({
    'REALM': 'local',
    'MAX_REQUESTS': '5',
    'ADMIN_EMAIL': 'admin@requestbin.local',
    'ADMIN_PASSWORD': 'admin-password',
    'AUTO_APPROVE_DOMAINS': 'approved.example.com',
    'FLASK_SESSION_SECRET_KEY': 'key-from-environment',
    'SMTP_HOST': '',
})

if os.environ['STORAGE_BACKEND'] == 'redis' and os.environ.get('FAKE_REDIS'):
    import fakeredis
    import redis
    redis.StrictRedis = fakeredis.FakeStrictRedis

from requestbin import app, auth_db, config, db, models, util  # noqa: E402
from requestbin.filters import friendly_size  # noqa: E402

PASSWORD = 'a-good-password'


def unique(prefix='bin'):
    return f'{prefix}-{uuid.uuid4().hex[:10]}'


class Case(unittest.TestCase):
    def setUp(self):
        app.config['WTF_CSRF_ENABLED'] = False
        app.config['PROPAGATE_EXCEPTIONS'] = False
        self.client = app.test_client()

    def new_user(self, verified=True):
        email = unique('user') + '@approved.example.com'
        user = auth_db.create_user(email, PASSWORD)
        if verified:
            user.verify_otp(user.otp_code)
            auth_db.update_user(user)
        return email

    def login(self, email, password=PASSWORD):
        client = app.test_client()
        r = client.post('/login', data={'email': email, 'password': password})
        self.assertEqual(r.status_code, 302, 'login failed')
        return client

    def make_bin(self, client=None, **data):
        client = client or self.login(self.new_user())
        r = client.post('/api/v1/bins', data=data)
        self.assertEqual(r.status_code, 200, r.data)
        return r.get_json()['name']

    def captured(self, name, client=None):
        return (client or self.client).get(f'/api/v1/bins/{name}/requests').get_json()


class Configuration(Case):
    def test_session_key_comes_from_documented_variable(self):
        self.assertEqual(app.secret_key, 'key-from-environment')

    def test_default_admin_can_log_in(self):
        self.login(config.ADMIN_EMAIL, config.ADMIN_PASSWORD)

    def test_cookies_are_not_sent_on_cross_site_posts(self):
        self.assertEqual(app.config['SESSION_COOKIE_SAMESITE'], 'Lax')
        self.assertEqual(app.config['REMEMBER_COOKIE_SAMESITE'], 'Lax')


class Capture(Case):
    def test_newest_requests_are_kept_past_the_limit(self):
        name = self.make_bin()
        for i in range(12):
            self.client.post(f'/{name}', data=f'n{i}', content_type='text/plain')
        self.assertEqual([r['raw'] for r in self.captured(name)], ['n11', 'n10', 'n9', 'n8', 'n7'])

    def test_path_below_the_bin_is_captured(self):
        name = self.make_bin()
        self.assertEqual(self.client.post(f'/{name}/orders/1').status_code, 200)
        self.assertEqual(self.captured(name)[0]['path'], f'/{name}/orders/1')

    def test_chunked_body_is_captured(self):
        name = self.make_bin()
        self.client.post(f'/{name}', input_stream=BytesIO(b'{"a":1}'), content_type='application/json',
                         headers={'Transfer-Encoding': 'chunked'})
        self.assertEqual(self.captured(name)[0]['raw'], '{"a":1}')

    def test_form_values_are_not_replaced_by_query_values(self):
        name = self.make_bin()
        self.client.post(f'/{name}?a=query', data={'a': ['one', 'two']})
        self.assertEqual(self.captured(name)[0]['form_data'], [['a', 'one'], ['a', 'two']])

    def test_size_is_in_bytes(self):
        name = self.make_bin()
        self.client.post(f'/{name}', data='é€'.encode(), content_type='text/plain')
        self.assertEqual(self.captured(name)[0]['content_length'], 5)

    def test_curl_command_is_safe_to_paste(self):
        req = models.Request()
        req.method, req.url, req.headers = 'POST', "http://x/b?q='$(id)", {'X-A': "it's"}
        req.raw = "@it's; touch /tmp/x"
        words = shlex.split(req.to_curl.replace(chr(92) + chr(10), ''))  # shlex does not join continued lines
        self.assertEqual(words, ['curl', '-X', 'POST', req.url, '-H', "X-A: it's", '--data-raw', req.raw])


class Bins(Case):
    def test_existing_bin_cannot_be_overwritten(self):
        name = unique()
        self.make_bin(custom_name=name)
        self.client.post(f'/{name}', data='keep')
        r = self.login(self.new_user()).post('/api/v1/bins', data={'custom_name': name})
        self.assertEqual(r.status_code, 409)
        self.assertEqual(len(self.captured(name)), 1)

    def test_names_that_clash_with_pages_are_refused(self):
        client = self.login(self.new_user())
        for name in ('login', 'about', 'api', 'static', 'socket.io', 'admin/x', '/x', 'a b', 'x?y', '<b>'):
            self.assertEqual(client.post('/api/v1/bins', data={'custom_name': name}).status_code, 400, name)

    def test_private_bin_is_private_in_the_api(self):
        owner = self.login(self.new_user())
        name = self.make_bin(owner, private='true')
        self.client.post(f'/{name}', data='secret')
        rid = self.captured(name, owner)[0]['id']
        for path in ('', '/requests', f'/requests/{rid}'):
            self.assertEqual(self.client.get(f'/api/v1/bins/{name}{path}').status_code, 403, path)
        for path in (name + '.x', name + '/x'):
            self.assertIn(self.client.get(f'/{path}?inspect').status_code, (302, 403, 404))
            self.assertIn(self.login(self.new_user()).get(f'/{path}?inspect').status_code, (403, 404))

    def test_jsonp_callback_is_checked(self):
        name = self.make_bin()
        self.assertEqual(self.client.get(f'/api/v1/bins/{name}?jsonp=cb.ok').status_code, 200)
        self.assertEqual(self.client.get(f'/api/v1/bins/{name}?jsonp=alert(1)//').status_code, 400)

    def test_api_reports_missing_login_as_json(self):
        r = self.client.post('/api/v1/bins')
        self.assertEqual((r.status_code, r.is_json), (401, True))

    def test_stats(self):
        name = self.make_bin()
        self.client.post(f'/{name}', data='x')
        r = self.client.get('/api/v1/stats')
        self.assertEqual(r.status_code, 200)
        self.assertGreaterEqual(r.get_json()['bin_count'], 1)

    def test_recent_bins_show_request_counts(self):
        client = self.login(self.new_user())
        name = self.make_bin(client)
        self.client.post(f'/{name}', data='x')
        self.assertIn('<span class="count">1</span>', client.get(f'/{name}?inspect').text)
        self.assertEqual(client.get('/').status_code, 200)

    def test_expired_bins_are_removed(self):
        if not hasattr(db, 'bins'):
            self.skipTest('memory backend only')
        name = self.make_bin()
        db.bins[name].created = time.time() - config.BIN_TTL - 1
        self.assertEqual(self.client.post(f'/{name}').status_code, 404)

    def test_storage_failure_is_not_reported_as_missing_bin(self):
        if not hasattr(db, 'connection_pool'):
            self.skipTest('PostgreSQL only')
        name = self.make_bin()
        with mock.patch.object(db, '_get_connection', side_effect=OSError('down')):
            self.assertEqual(self.client.post(f'/{name}').status_code, 500)

    def test_dropped_database_connections_recover(self):
        if not hasattr(db, 'connection_pool'):
            self.skipTest('PostgreSQL only')
        name, email = self.make_bin(), self.new_user()
        import psycopg2
        admin = psycopg2.connect(host=config.POSTGRES_HOST, port=config.POSTGRES_PORT, dbname=config.POSTGRES_DB,
                                 user=config.POSTGRES_USER, password=config.POSTGRES_PASSWORD)
        admin.autocommit = True
        admin.cursor().execute('SELECT pg_terminate_backend(pid) FROM pg_stat_activity '
                               'WHERE pid <> pg_backend_pid() AND datname = current_database()')
        admin.close()
        self.assertEqual(self.client.post(f'/{name}', data='x').status_code, 200)
        self.login(email)

    def test_docs_path_does_not_crash(self):
        self.assertEqual(self.client.get('/docs/x').status_code, 404)

    def test_ids_do_not_repeat(self):
        self.assertEqual(len({util.tinyid(8) for _ in range(2000)}), 2000)

    def test_bin_icon_is_a_valid_data_uri(self):
        self.assertNotIn("b'", util.solid16x16gif_datauri(10, 20, 30))

    def test_large_sizes_have_a_unit(self):
        self.assertEqual(friendly_size(3 * 1024 * 1024), '3.0 MB')


class Accounts(Case):
    def start_reset(self, email):
        return self.client.post('/auth/forgot-password', data={'email': email})

    def reset(self, email, otp):
        return self.client.post('/auth/reset-password', data={
            'email': email, 'otp': otp, 'new_password': 'another-password', 'new_password2': 'another-password'})

    def test_reset_code_cannot_be_guessed_repeatedly(self):
        email = self.new_user()
        self.start_reset(email)
        code = auth_db.get_user(email).otp_code
        wrong = '000000' if code != '000000' else '111111'
        for _ in range(6):
            self.reset(email, wrong)
        self.reset(email, code)
        self.assertTrue(auth_db.get_user(email).check_password(PASSWORD))

    def test_reset_works_with_the_right_code(self):
        email = self.new_user()
        self.start_reset(email)
        self.reset(email, '000000' if auth_db.get_user(email).otp_code != '000000' else '111111')
        self.reset(email, auth_db.get_user(email).otp_code)
        self.login(email, 'another-password')

    def test_verification_code_cannot_be_guessed_repeatedly(self):
        email = self.new_user(verified=False)
        code = auth_db.get_user(email).otp_code
        with self.client.session_transaction() as s:
            s['pending_email'] = email
        for _ in range(6):
            self.client.post('/verify-email', data={'otp': '000000' if code != '000000' else '111111'})
        self.client.post('/verify-email', data={'otp': code})
        self.assertFalse(auth_db.get_user(email).email_verified)

    def test_reset_does_not_reveal_which_accounts_exist(self):
        def visible(email):
            self.client = app.test_client()
            first = self.start_reset(email)
            page = self.client.get('/auth/reset-password')
            wrong = self.reset(email, 'abcdef')
            again = self.client.get('/auth/resend-reset-otp')
            strip = lambda t: re.sub(r'value="[^"]{40,}"', '', t.replace(email, 'EMAIL'))
            return [first.status_code, first.headers.get('Location'), strip(page.text),
                    wrong.status_code, strip(wrong.text), again.status_code, again.headers.get('Location')]
        self.assertEqual(visible(self.new_user()), visible(unique('nobody') + '@approved.example.com'))

    def test_password_change_keeps_accounts_separate(self):
        email = self.new_user()
        client = self.login(email)
        client.post('/auth/change-password', data={
            'current_password': PASSWORD, 'new_password': 'another-password', 'new_password2': 'another-password'})
        self.login(email, 'another-password')
        self.assertEqual(auth_db.get_user(email).email, email)

    def test_short_password_is_refused_at_registration(self):
        email = unique('short') + '@approved.example.com'
        self.client.post('/register', data={'email': email, 'password': 'abc', 'password2': 'abc'})
        self.assertIsNone(auth_db.get_user(email))

    def test_user_is_told_when_the_code_could_not_be_sent(self):
        email = unique('mail') + '@approved.example.com'
        with mock.patch('requestbin.views.auth.send_otp_email', return_value=False):
            r = self.client.post('/register', data={'email': email, 'password': PASSWORD, 'password2': PASSWORD},
                                 follow_redirects=True)
        self.assertIn('could not be sent', r.text)

    def test_administrators_cannot_be_deleted(self):
        email = unique('admin') + '@approved.example.com'
        auth_db.create_user(email, PASSWORD, is_admin=True)
        self.login(config.ADMIN_EMAIL, config.ADMIN_PASSWORD).post(f'/admin/reject/{email}')
        self.assertIsNotNone(auth_db.get_user(email))

    def test_login_only_redirects_within_the_site(self):
        email = self.new_user()
        for target, expected in (('/x?inspect', '/x?inspect'), ('//evil.example', '/'), ('https://evil.example', '/'),
                                 ('/\\evil.example', '/'), ('/\t/evil.example', '/')):
            r = app.test_client().post('/login', query_string={'next': target}, data={'email': email, 'password': PASSWORD})
            self.assertEqual(r.headers['Location'], expected)


if __name__ == '__main__':
    unittest.main()
