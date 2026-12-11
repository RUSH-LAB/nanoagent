"""49 offline standard-library cache safety tests; no model or plugin fixtures.

The five additional real-plugin verifier integration checks belong to the external
experiment bundle and are not claimed by this self-contained suite.
"""
from __future__ import annotations

import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from step1_history import FORMAT, HistoryIdentity, InvalidCachedOutput, VerifiedHistory

PASS = {"valid": True, "score": 1}
FAIL = {"valid": False, "score": 0}


def lookup(cache, identity, output=None):
    return cache.lookup(identity, validate_input=lambda: PASS,
                        verify_output=lambda candidate: PASS if candidate == output else FAIL)


def entry(cache, identity):
    return cache.directory / f"{identity.key}.json"


class HistoryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="verified-history-test-")
        self.addCleanup(temporary.cleanup)
        self.tmp_path = Path(temporary.name)
        self.identity = HistoryIdentity(
            "pc-claim-allocation", "allocate-claims", {"cents": 1}, "a" * 64,
            "example/model-version", {"temperature": 0, "max_tokens": 4096}, "test-harness-v1",
        )

    def test_audited_task_allowlist_01(self):
        identity = self.identity
        plugin = 'pc-coverage-timeline'
        task = 'resolve-coverage'
        self.assertTrue(replace(identity, plugin_id=plugin, task_id=task).document()['task_id'] == task)

    def test_audited_task_allowlist_02(self):
        identity = self.identity
        plugin = 'pc-claim-allocation'
        task = 'allocate-claims'
        self.assertTrue(replace(identity, plugin_id=plugin, task_id=task).document()['task_id'] == task)

    def test_audited_task_allowlist_03(self):
        identity = self.identity
        plugin = 'pc-payment-ledger'
        task = 'reconcile-ledger'
        self.assertTrue(replace(identity, plugin_id=plugin, task_id=task).document()['task_id'] == task)

    def test_audited_task_allowlist_04(self):
        identity = self.identity
        plugin = 'pc-evidence-audit'
        task = 'audit-evidence'
        self.assertTrue(replace(identity, plugin_id=plugin, task_id=task).document()['task_id'] == task)

    def test_audited_task_allowlist_05(self):
        identity = self.identity
        plugin = 'pc-recheck-planner'
        task = 'plan-rechecks'
        self.assertTrue(replace(identity, plugin_id=plugin, task_id=task).document()['task_id'] == task)

    def test_invalid_identity_rejected_01(self):
        identity = self.identity
        changes = {'plugin_id': 'unknown'}
        with self.assertRaises(ValueError):
            replace(identity, **changes)

    def test_invalid_identity_rejected_02(self):
        identity = self.identity
        changes = {'task_id': 'allocate-claims-local'}
        with self.assertRaises(ValueError):
            replace(identity, **changes)

    def test_invalid_identity_rejected_03(self):
        identity = self.identity
        changes = {'task_id': 'resolve-coverage'}
        with self.assertRaises(ValueError):
            replace(identity, **changes)

    def test_invalid_identity_rejected_04(self):
        identity = self.identity
        changes = {'source_digest': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'}
        with self.assertRaises(ValueError):
            replace(identity, **changes)

    def test_invalid_identity_rejected_05(self):
        identity = self.identity
        changes = {'source_digest': 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'}
        with self.assertRaises(ValueError):
            replace(identity, **changes)

    def test_invalid_identity_rejected_06(self):
        identity = self.identity
        changes = {'model': ' '}
        with self.assertRaises(ValueError):
            replace(identity, **changes)

    def test_invalid_identity_rejected_07(self):
        identity = self.identity
        changes = {'harness_version': ''}
        with self.assertRaises(ValueError):
            replace(identity, **changes)

    def test_non_json_values_rejected_01(self):
        identity = self.identity
        value = float('nan')
        with self.assertRaises((TypeError, ValueError)):
            replace(identity, arguments={'bad': value})

    def test_non_json_values_rejected_02(self):
        identity = self.identity
        value = float('inf')
        with self.assertRaises((TypeError, ValueError)):
            replace(identity, arguments={'bad': value})

    def test_non_json_values_rejected_03(self):
        identity = self.identity
        value = {1: 'value'}
        with self.assertRaises((TypeError, ValueError)):
            replace(identity, arguments={'bad': value})

    def test_non_json_values_rejected_04(self):
        identity = self.identity
        value = (1, 2)
        with self.assertRaises((TypeError, ValueError)):
            replace(identity, arguments={'bad': value})

    def test_non_json_values_rejected_05(self):
        identity = self.identity
        value = b'bytes'
        with self.assertRaises((TypeError, ValueError)):
            replace(identity, arguments={'bad': value})

    def test_canonicalization_preserves_types_order_and_unicode(self):
        identity = self.identity
        a = replace(identity, arguments={'a': 1, 'b': True, 'list': [1, 2], 'text': 'é'})
        b = replace(identity, arguments={'text': 'é', 'list': [1, 2], 'b': True, 'a': 1})
        self.assertTrue(a.key == b.key)
        for changes in ({'a': True}, {'a': 1.0}, {'list': [2, 1]}, {'text': 'é'}):
            self.assertTrue(replace(a, arguments={**a.arguments, **changes}).key != a.key)

    def test_identity_is_an_immutable_snapshot(self):
        identity = self.identity
        before = identity.key
        identity.arguments['cents'] = 2
        identity.settings['temperature'] = 1
        self.assertTrue(identity.key == before)
        self.assertTrue(identity.document()['arguments']['cents'] == 1)
        self.assertTrue(identity.document()['settings']['temperature'] == 0)

    def test_disabled_mode_does_not_read_or_write_cache(self):
        identity = self.identity
        tmp_path = self.tmp_path
        cache = VerifiedHistory(tmp_path / 'disabled')
        calls = []
        result = cache.lookup(identity, validate_input=lambda: calls.append('input') or PASS, verify_output=lambda value: self.fail('must not inspect cache'))
        self.assertTrue(not result.hit and result.reason == 'disabled')
        self.assertTrue(calls == ['input'])
        self.assertTrue(not cache.store(identity, {'value': 1}, PASS).stored)
        self.assertTrue(not cache.directory.exists())

    def test_invalid_input_rejected_before_any_lookup_01(self):
        identity = self.identity
        tmp_path = self.tmp_path
        enabled = False
        cache = VerifiedHistory(tmp_path / 'cache', enabled=enabled)
        with self.assertRaisesRegex(ValueError, 'input failed'):
            cache.lookup(identity, validate_input=lambda: FAIL, verify_output=lambda value: PASS)
        self.assertTrue(not cache.directory.exists())

    def test_invalid_input_rejected_before_any_lookup_02(self):
        identity = self.identity
        tmp_path = self.tmp_path
        enabled = True
        cache = VerifiedHistory(tmp_path / 'cache', enabled=enabled)
        with self.assertRaisesRegex(ValueError, 'input failed'):
            cache.lookup(identity, validate_input=lambda: FAIL, verify_output=lambda value: PASS)
        self.assertTrue(not cache.directory.exists())

    def test_failed_or_partial_result_is_never_stored_01(self):
        identity = self.identity
        tmp_path = self.tmp_path
        verdict = {'valid': False, 'score': 0}
        cache = VerifiedHistory(tmp_path / 'cache', enabled=True)
        self.assertTrue(cache.store(identity, {'value': 1}, verdict).reason == 'verifier_rejected')
        self.assertTrue(not cache.directory.exists())

    def test_failed_or_partial_result_is_never_stored_02(self):
        identity = self.identity
        tmp_path = self.tmp_path
        verdict = {'valid': 1, 'score': 1}
        cache = VerifiedHistory(tmp_path / 'cache', enabled=True)
        self.assertTrue(cache.store(identity, {'value': 1}, verdict).reason == 'verifier_rejected')
        self.assertTrue(not cache.directory.exists())

    def test_failed_or_partial_result_is_never_stored_03(self):
        identity = self.identity
        tmp_path = self.tmp_path
        verdict = {'valid': True, 'score': True}
        cache = VerifiedHistory(tmp_path / 'cache', enabled=True)
        self.assertTrue(cache.store(identity, {'value': 1}, verdict).reason == 'verifier_rejected')
        self.assertTrue(not cache.directory.exists())

    def test_failed_or_partial_result_is_never_stored_04(self):
        identity = self.identity
        tmp_path = self.tmp_path
        verdict = {'valid': True, 'score': 0.5}
        cache = VerifiedHistory(tmp_path / 'cache', enabled=True)
        self.assertTrue(cache.store(identity, {'value': 1}, verdict).reason == 'verifier_rejected')
        self.assertTrue(not cache.directory.exists())

    def test_failed_or_partial_result_is_never_stored_05(self):
        identity = self.identity
        tmp_path = self.tmp_path
        verdict = {'valid': True}
        cache = VerifiedHistory(tmp_path / 'cache', enabled=True)
        self.assertTrue(cache.store(identity, {'value': 1}, verdict).reason == 'verifier_rejected')
        self.assertTrue(not cache.directory.exists())

    def test_failed_or_partial_result_is_never_stored_06(self):
        identity = self.identity
        tmp_path = self.tmp_path
        verdict = None
        cache = VerifiedHistory(tmp_path / 'cache', enabled=True)
        self.assertTrue(cache.store(identity, {'value': 1}, verdict).reason == 'verifier_rejected')
        self.assertTrue(not cache.directory.exists())

    def test_hit_uses_fresh_verifier_and_never_stored_verdict(self):
        identity = self.identity
        tmp_path = self.tmp_path
        cache = VerifiedHistory(tmp_path, enabled=True)
        output = {'value': 2}
        self.assertTrue(lookup(cache, identity).reason == 'absent')
        self.assertTrue(cache.store(identity, output, PASS).stored)
        self.assertTrue(set(json.loads(entry(cache, identity).read_text())) == {'identity', 'output'})
        calls = []
        result = cache.lookup(identity, validate_input=lambda: PASS, verify_output=lambda got: calls.append(got) or PASS)
        self.assertTrue(result.hit and result.reason == 'verified_hit')
        self.assertTrue(calls == [output])
        self.assertTrue(result.verdict is PASS)
        self.assertTrue(result.lookup_s >= result.verifier_s >= 0)

    def test_changed_input_source_model_settings_or_task_misses_01(self):
        identity = self.identity
        tmp_path = self.tmp_path
        changes = {'arguments': {'cents': 2}}
        cache = VerifiedHistory(tmp_path, enabled=True)
        cache.store(identity, {'value': 1}, PASS)
        self.assertTrue(lookup(cache, replace(identity, **changes), {'value': 1}).reason == 'absent')

    def test_changed_input_source_model_settings_or_task_misses_02(self):
        identity = self.identity
        tmp_path = self.tmp_path
        changes = {'source_digest': 'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb'}
        cache = VerifiedHistory(tmp_path, enabled=True)
        cache.store(identity, {'value': 1}, PASS)
        self.assertTrue(lookup(cache, replace(identity, **changes), {'value': 1}).reason == 'absent')

    def test_changed_input_source_model_settings_or_task_misses_03(self):
        identity = self.identity
        tmp_path = self.tmp_path
        changes = {'model': 'other/model-version'}
        cache = VerifiedHistory(tmp_path, enabled=True)
        cache.store(identity, {'value': 1}, PASS)
        self.assertTrue(lookup(cache, replace(identity, **changes), {'value': 1}).reason == 'absent')

    def test_changed_input_source_model_settings_or_task_misses_04(self):
        identity = self.identity
        tmp_path = self.tmp_path
        changes = {'settings': {'temperature': 1}}
        cache = VerifiedHistory(tmp_path, enabled=True)
        cache.store(identity, {'value': 1}, PASS)
        self.assertTrue(lookup(cache, replace(identity, **changes), {'value': 1}).reason == 'absent')

    def test_changed_input_source_model_settings_or_task_misses_05(self):
        identity = self.identity
        tmp_path = self.tmp_path
        changes = {'harness_version': 'test-harness-v2'}
        cache = VerifiedHistory(tmp_path, enabled=True)
        cache.store(identity, {'value': 1}, PASS)
        self.assertTrue(lookup(cache, replace(identity, **changes), {'value': 1}).reason == 'absent')

    def test_changed_input_source_model_settings_or_task_misses_06(self):
        identity = self.identity
        tmp_path = self.tmp_path
        changes = {'plugin_id': 'pc-payment-ledger', 'task_id': 'reconcile-ledger'}
        cache = VerifiedHistory(tmp_path, enabled=True)
        cache.store(identity, {'value': 1}, PASS)
        self.assertTrue(lookup(cache, replace(identity, **changes), {'value': 1}).reason == 'absent')

    def test_copied_entry_under_wrong_hash_is_rejected(self):
        identity = self.identity
        tmp_path = self.tmp_path
        cache = VerifiedHistory(tmp_path, enabled=True)
        cache.store(identity, {'value': 1}, PASS)
        other = replace(identity, arguments={'cents': 99})
        entry(cache, other).write_bytes(entry(cache, identity).read_bytes())
        self.assertTrue(lookup(cache, other, {'value': 1}).reason == 'identity_mismatch')

    def test_semantic_corruption_is_rejected_then_valid_replacement_hits(self):
        identity = self.identity
        tmp_path = self.tmp_path
        cache = VerifiedHistory(tmp_path, enabled=True)
        cache.store(identity, {'value': 1}, PASS)
        document = json.loads(entry(cache, identity).read_text())
        document['output']['value'] = 999
        entry(cache, identity).write_text(json.dumps(document))
        self.assertTrue(lookup(cache, identity, {'value': 1}).reason == 'verifier_rejected')
        cache.store(identity, {'value': 1}, PASS)
        self.assertTrue(lookup(cache, identity, {'value': 1}).hit)

    def test_malformed_entries_are_rejected_01(self):
        identity = self.identity
        tmp_path = self.tmp_path
        raw = '{'
        cache = VerifiedHistory(tmp_path, enabled=True)
        lookup(cache, identity)
        entry(cache, identity).write_bytes(raw.encode('utf-8', errors='surrogatepass'))
        self.assertTrue(lookup(cache, identity).reason == 'corrupt_entry')

    def test_malformed_entries_are_rejected_02(self):
        identity = self.identity
        tmp_path = self.tmp_path
        raw = '{"a":1,"a":2}'
        cache = VerifiedHistory(tmp_path, enabled=True)
        lookup(cache, identity)
        entry(cache, identity).write_bytes(raw.encode('utf-8', errors='surrogatepass'))
        self.assertTrue(lookup(cache, identity).reason == 'corrupt_entry')

    def test_malformed_entries_are_rejected_03(self):
        identity = self.identity
        tmp_path = self.tmp_path
        raw = '{"value":NaN}'
        cache = VerifiedHistory(tmp_path, enabled=True)
        lookup(cache, identity)
        entry(cache, identity).write_bytes(raw.encode('utf-8', errors='surrogatepass'))
        self.assertTrue(lookup(cache, identity).reason == 'corrupt_entry')

    def test_malformed_entries_are_rejected_04(self):
        identity = self.identity
        tmp_path = self.tmp_path
        raw = '\ud800'
        cache = VerifiedHistory(tmp_path, enabled=True)
        lookup(cache, identity)
        entry(cache, identity).write_bytes(raw.encode('utf-8', errors='surrogatepass'))
        self.assertTrue(lookup(cache, identity).reason == 'corrupt_entry')

    def test_stored_verdict_cannot_override_output_check(self):
        identity = self.identity
        tmp_path = self.tmp_path
        cache = VerifiedHistory(tmp_path, enabled=True)
        cache.store(identity, {'value': 1}, PASS)
        document = json.loads(entry(cache, identity).read_text())
        document['verdict'] = PASS
        entry(cache, identity).write_text(json.dumps(document))
        self.assertTrue(lookup(cache, identity, {'value': 1}).reason == 'invalid_entry')

    def test_output_contract_exception_is_observable_miss(self):
        identity = self.identity
        tmp_path = self.tmp_path
        cache = VerifiedHistory(tmp_path, enabled=True)
        cache.store(identity, {'wrong_field': 1}, PASS)

        def verifier(_):
            raise InvalidCachedOutput('missing typed field')
        result = cache.lookup(identity, validate_input=lambda: PASS, verify_output=verifier)
        self.assertTrue(not result.hit and result.reason == 'invalid_output')

    def test_unexpected_verifier_failure_is_not_disguised_as_success(self):
        identity = self.identity
        tmp_path = self.tmp_path
        cache = VerifiedHistory(tmp_path, enabled=True)
        cache.store(identity, {'value': 1}, PASS)

        def verifier(_):
            raise RuntimeError('verifier infrastructure failed')
        with self.assertRaisesRegex(RuntimeError, 'infrastructure'):
            cache.lookup(identity, validate_input=lambda: PASS, verify_output=verifier)

    def test_size_bound_and_non_object_output(self):
        identity = self.identity
        tmp_path = self.tmp_path
        cache = VerifiedHistory(tmp_path, enabled=True, max_entry_bytes=10)
        self.assertTrue(cache.store(identity, {'value': 1}, PASS).reason == 'oversized_entry')
        self.assertTrue(cache.store(identity, [], PASS).reason == 'invalid_output')
        lookup(cache, identity)
        entry(cache, identity).write_text('x' * 11)
        self.assertTrue(lookup(cache, identity).reason == 'oversized_entry')

    def test_capacity_is_bounded_without_deleting_unrelated_files(self):
        identity = self.identity
        tmp_path = self.tmp_path
        cache = VerifiedHistory(tmp_path, enabled=True, max_entries=2)
        unrelated = tmp_path / 'keep.txt'
        unrelated.write_text('keep')
        identities = [replace(identity, arguments={'cents': n}) for n in range(3)]
        for item in identities:
            cache.store(item, {'value': 1}, PASS)
        self.assertTrue(len(list(tmp_path.glob('*.json'))) == 2)
        self.assertTrue(lookup(cache, identities[0]).reason == 'absent')
        self.assertTrue(lookup(cache, identities[-1], {'value': 1}).hit)
        self.assertTrue(unrelated.read_text() == 'keep')

    def test_concurrent_writes_remain_atomic_and_bounded(self):
        identity = self.identity
        tmp_path = self.tmp_path
        cache = VerifiedHistory(tmp_path, enabled=True, max_entries=8)
        identities = [replace(identity, arguments={'cents': n}) for n in range(24)]
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(lambda item: cache.store(item, {'value': 1}, PASS), identities))
        self.assertTrue(all((result.stored for result in results)))
        files = list(tmp_path.glob('*.json'))
        self.assertTrue(len(files) == 8)
        self.assertTrue(all((json.loads(file.read_text())['identity']['format'] == FORMAT for file in files)))
        self.assertTrue(not list(tmp_path.glob('.pending-*')))

    def test_atomic_write_failure_preserves_previous_result(self):
        identity = self.identity
        tmp_path = self.tmp_path
        cache = VerifiedHistory(tmp_path, enabled=True)
        cache.store(identity, {'value': 1}, PASS)

        def fail_replace(*_):
            raise OSError('simulated disk failure')
        patcher = patch('step1_history.os.replace', fail_replace)
        patcher.start()
        self.addCleanup(patcher.stop)
        with self.assertRaisesRegex(OSError, 'disk failure'):
            cache.store(identity, {'value': 2}, PASS)
        self.assertTrue(lookup(cache, identity, {'value': 1}).hit)
        self.assertTrue(not list(tmp_path.glob('.pending-*')))

    def test_symlinks_are_not_followed(self):
        identity = self.identity
        tmp_path = self.tmp_path
        cache = VerifiedHistory(tmp_path / 'cache', enabled=True)
        lookup(cache, identity)
        target = tmp_path / 'outside.json'
        target.write_text('private unrelated content')
        entry(cache, identity).symlink_to(target)
        self.assertTrue(lookup(cache, identity).reason == 'unsafe_entry')
        link_dir = tmp_path / 'link'
        link_dir.symlink_to(tmp_path / 'cache', target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'symlink'):
            lookup(VerifiedHistory(link_dir, enabled=True), identity)
        self.assertTrue(target.read_text() == 'private unrelated content')


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(HistoryTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)
