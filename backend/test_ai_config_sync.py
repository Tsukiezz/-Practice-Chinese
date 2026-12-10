"""Admin settings reach every Gemini feature and invalidate derived caches."""
import hashlib
import json
import os
import sqlite3
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

import httpx
from fastapi import HTTPException
from fastapi.testclient import TestClient

import database as storage
import services
from ai_errors import AIProviderError
from ai_provider import gemini_grade
from ai_exam import generate_questions_with_gemini
from ai_reading import evaluate_pronunciation_with_gemini
from main import app
from support_chat import generate_reply, init_chat
from translation_service import translate_with_ai
from test_translation import VALID_OUTPUT
from test_exam_writing import ESSAY_OUTPUT


def response(value, reason='STOP'):
    return httpx.Response(200, request=httpx.Request('POST', 'https://example.test'), json={
        'candidates': [{'finishReason': reason, 'content': {'parts': [
            {'text': json.dumps(value)}]}}]})


class AIConfigSyncTest(unittest.TestCase):
    def test_legacy_cloud_config_migration_preserves_values_and_is_repeatable(self):
        with sqlite3.connect(':memory:') as conn:
            conn.row_factory = sqlite3.Row
            conn.execute('CREATE TABLE ai_config(id INTEGER PRIMARY KEY, temperature REAL, max_tokens INTEGER)')
            conn.execute('INSERT INTO ai_config VALUES(1,0.7,8192)')
            storage.init_ai_config_columns(conn)
            storage.init_ai_config_columns(conn)
            row = dict(conn.execute('SELECT * FROM ai_config').fetchone())
            self.assertEqual((row['temperature'], row['max_tokens']), (0.7, 8192))
            self.assertEqual(row['chat_strict_mode'], 1)
            self.assertIn('chat_prompt', row)
            self.assertIn('chat_decline_message', row)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old_db = storage.DB_PATH
        storage.DB_PATH = Path(self.temp.name) / 'config.db'
        storage.init_db()
        init_chat()
        self.env = patch.dict(os.environ, {
            'GEMINI_API_KEY': 'sync-test-key', 'GEMINI_FALLBACK_MODEL': '',
            'GEMINI_FALLBACK_API_KEYS': '',
        })
        self.env.start()
        self.client = TestClient(app)
        self.client.__enter__()
        now = int(time.time())
        with storage.database() as conn:
            for uid, role in [(1, 'admin'), (2, 'student')]:
                conn.execute('INSERT INTO users(id,name,email,password_hash,salt,role,created_at) VALUES(?,?,?,?,?,?,?)',
                    (uid, role, role+'@sync.test', 'unused', 'unused', role, now))
                conn.execute('INSERT INTO sessions VALUES(?,?,?)',
                    (hashlib.sha256(role.encode()).hexdigest(), uid, now+3600))
            conn.execute("INSERT INTO results(user_id,kind,content,score,original_score,graded_by,created_at) VALUES(2,'writing','我学习中文。',60,60,'ai',?)", (now,))
        self.headers = {'Authorization': 'Bearer admin'}
        self.student = {'Authorization': 'Bearer student'}

    def tearDown(self):
        self.client.__exit__(None, None, None)
        self.env.stop()
        storage.DB_PATH = self.old_db
        self.temp.cleanup()

    def save(self, temperature=0.8, tokens=733, enabled=True):
        config = self.client.get('/api/admin/ai-config', headers=self.headers).json()
        result = self.client.put('/api/admin/ai-config', headers=self.headers, json={
            'model': 'test-model', 'system_prompt': 'Nhận xét bằng tiếng Việt.',
            'temperature': temperature, 'max_tokens': tokens, 'enabled': enabled,
            'version': config['version'], 'chat_prompt': 'Hỗ trợ học tiếng Trung ngắn gọn.',
            'chat_decline_message': 'Chỉ hỗ trợ tiếng Trung.', 'chat_strict_mode': True,
        })
        self.assertEqual(result.status_code, 200, result.text)
        self.assertNotIn('sync-test-key', result.text)
        return services.ai_settings() if enabled else result.json()

    def assert_controls(self, post, temperature=0.8, tokens=733):
        self.assertTrue(post.called)
        self.assertIn('/models/test-model:generateContent', post.call_args.args[0])
        config = post.call_args.kwargs['json']['generationConfig']
        self.assertEqual(config['temperature'], temperature)
        self.assertEqual(config['maxOutputTokens'], tokens)

    def test_saved_controls_reach_all_providers_and_next_chat_turn(self):
        settings = self.save()
        calls = [
            ('connection', lambda: gemini_grade(settings, '你好'), {'score': 80, 'feedback': 'Tốt'}),
            ('grading', lambda: services.gemini_provider(settings, '{}'), {'score': 80}),
            ('grammar', lambda: services.gemini_grammar_provider(settings, '你好', ''), {'score': 80}),
            ('essay', lambda: services.gemini_essay_provider(settings, 'Gia đình', '', '我爱我家。'), {'score': 80}),
            ('exam', lambda: services.gemini_exam_provider(settings, '{}'), {'score': 80}),
            ('capability', lambda: services.gemini_capability_provider(settings, '{}'), {'feedback': 'Tốt'}),
            ('handwriting', lambda: services.gemini_handwriting_recognition_provider(settings,
                [[{'x': 10, 'y': 10}, {'x': 30, 'y': 60}]]), {'hanzi': '你'}),
            ('chat', lambda: generate_reply([{'role': 'user', 'content': 'Giải thích chữ 你'}]),
                {'answer': '你 nghĩa là bạn.', 'chinese_topic': True, 'needs_admin': False}),
            ('translation', lambda: translate_with_ai('你好', 'zh', 'vi', None, 'sync-test'),
                {'translation': 'Xin chào'}),
            ('questions', lambda: generate_questions_with_gemini(2, 1, 'vocabulary', 1, None),
                {'questions': [{'prompt': '你 nghĩa là gì?', 'pinyin': 'nǐ',
                    'options': ['A. Bạn', 'B. Tôi', 'C. Anh ấy', 'D. Cô ấy'],
                    'answer': 'A. Bạn', 'explanation': '你 là bạn.', 'correction': 'Nhớ nghĩa 你.'}]}),
            ('audio', lambda: evaluate_pronunciation_with_gemini(2, '你', 'nǐ', 'bạn',
                audio_base64='YXVkaW8='), {'assessment_status': 'assessed', 'accuracy_percent': 80}),
            ('personalized', lambda: self.client.post('/api/me/personalized-practice', headers=self.student),
                {'tasks': [{'prompt': 'Viết câu với 你', 'hint': '你 là bạn.'}]}),
        ]
        for name, invoke, output in calls:
            with self.subTest(feature=name), patch('services.gemini_http_post', return_value=response(output)) as post:
                value = invoke()
                self.assert_controls(post)
                self.assertIsNotNone(value)
                if isinstance(value, httpx.Response):
                    self.assertEqual(value.status_code, 200, value.text)

        self.save(temperature=0, tokens=417)
        with patch('services.gemini_http_post', return_value=response({
                'answer': '你好 là xin chào.', 'chinese_topic': True, 'needs_admin': False})) as post:
            generate_reply([{'role': 'user', 'content': '你好 nghĩa là gì?'}])
            self.assert_controls(post, 0, 417)

    def test_caches_refresh_when_admin_changes_controls_and_obey_disabled_ai(self):
        self.save()
        grammar = Mock(return_value=VALID_OUTPUT)
        essay = Mock(return_value=ESSAY_OUTPUT)

        def cached_calls():
            services.analyze_grammar_with_ai(2, '我学习每天中文。', '', grammar)
            services.grade_essay_with_ai(2, 'Gia đình', '', '我爱我家。', essay)

        cached_calls()
        cached_calls()
        self.assertEqual((grammar.call_count, essay.call_count), (1, 1))
        self.save(temperature=0.3, tokens=1500)
        cached_calls()
        self.assertEqual((grammar.call_count, essay.call_count), (2, 2))
        self.save(enabled=False)
        for invoke in [
            lambda: services.analyze_grammar_with_ai(2, '我学习每天中文。', '', grammar),
            lambda: services.grade_essay_with_ai(2, 'Gia đình', '', '我爱我家。', essay),
            lambda: generate_reply([{'role': 'user', 'content': 'Giải thích chữ 你'}]),
        ]:
            with self.assertRaises(HTTPException) as error:
                invoke()
            self.assertEqual(error.exception.status_code, 503)

    def test_capability_cache_refreshes_after_config_change(self):
        self.save()
        output = {'feedback': 'Cần luyện thêm', 'strengths': ['Cố gắng'], 'improvements': ['Ôn tập']}
        with patch('main.gemini_capability_provider', return_value=output) as provider:
            for _ in range(2):
                result = self.client.get('/api/me/capability', headers=self.student)
                self.assertEqual(result.status_code, 200, result.text)
            self.assertEqual(provider.call_count, 1)
            self.save(temperature=0, tokens=1500)
            self.assertEqual(self.client.get('/api/me/capability', headers=self.student).status_code, 200)
            self.assertEqual(provider.call_count, 2)

    def test_truncated_output_reports_limit_without_increasing_budget(self):
        payload = {'generationConfig': {'temperature': 0, 'maxOutputTokens': 417}}
        with patch('services.gemini_http_post', return_value=response({}, 'MAX_TOKENS')) as post:
            with self.assertRaises(AIProviderError) as error:
                services._post_gemini('https://example.test', {}, payload, 10, sleep=lambda _: None)
            self.assertEqual(error.exception.code, 'output_limit')
            self.assertEqual(post.call_count, 1)
            self.assertEqual(post.call_args.kwargs['json'], payload)

    def test_malformed_response_retry_keeps_saved_budget(self):
        invalid = httpx.Response(200, json={'candidates': []})
        payload = {'generationConfig': {'temperature': 0, 'maxOutputTokens': 417}}
        with patch('services.gemini_http_post', side_effect=[invalid, response({'score': 80})]) as post:
            services._post_gemini('https://example.test', {}, payload, 10, sleep=lambda _: None)
            self.assertEqual(post.call_count, 2)
            for call in post.call_args_list:
                self.assertEqual(call.kwargs['json'], payload)


if __name__ == '__main__':
    unittest.main()
