import secrets
import tempfile
import unittest
from unittest.mock import patch

from MEMORY.long_term_memory import LongTermMemory
from MEMORY.memory_archive import MemoryArchive
from MEMORY.memory_deletion import MemoryDeletion
from MEMORY.memory_editor import MemoryEditor
from MEMORY.memory_manager import MemoryManager
from MEMORY.memory_retrieval import MemoryRetrieval
from MEMORY.memory_search import MemorySearch
from SECURITY.pin_manager import PINManager
from SECURITY.security_manager import SecurityManager
from SECURITY.security_settings import SecuritySettings


def _test_pin():
    return str(secrets.randbelow(90_000_000) + 10_000_000)


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        owner_pin, secret_pin = _test_pin(), _test_pin()
        while secret_pin == owner_pin:
            secret_pin = _test_pin()
        owner_verifier, secret_verifier = PINManager(), PINManager()
        owner_verifier.set_pin(owner_pin)
        secret_verifier.set_pin(secret_pin)
        self.owner_pin = owner_pin
        self.secret_pin = secret_pin
        self.security = SecurityManager(
            settings=SecuritySettings({"secret_mode_enabled": True}),
            pin_manager=owner_verifier,
            secret_pin_manager=secret_verifier,
        )
        store = LongTermMemory(self._directory.name)
        self.memory = MemoryManager(long_term=store, security=self.security)
        self.search = MemorySearch(store)
        self.retrieval = MemoryRetrieval(store)
        self.editor = MemoryEditor(store)
        self.archive = MemoryArchive(store)
        self.deletion = MemoryDeletion(store)

    def tearDown(self):
        self._directory.cleanup()

    def _create_owner_record(self):
        self.security.enter_owner(True, self.owner_pin)
        return self.memory.remember("owner classified project note")

    def _create_secret_record(self):
        with patch(
            "SECURITY.security_manager.getpass.getpass",
            return_value=self.secret_pin,
        ):
            self.security.enter_secret(secret_wake_phrase_detected=True)
        return self.memory.remember("restricted private project note")

    def test_guest_cannot_save_permanent_memory(self):
        with self.assertRaises(PermissionError):
            self.memory.remember("guest note")

    def test_guest_memory_is_temporary_and_session_scoped(self):
        entry = self.memory.remember_temporarily(
            "temporary guest context", session_id="guest-session"
        )
        self.assertEqual(entry["metadata"]["access_mode"], "guest")
        self.assertEqual(
            len(self.memory.get_session_memory("guest-session")), 1
        )
        self.security.enter_owner(True, self.owner_pin)
        self.assertEqual(self.memory.get_session_memory("guest-session"), [])

    def test_guest_cannot_read_owner_memory_through_direct_apis(self):
        record = self._create_owner_record()
        self.security.enter_normal()
        self.assertIsNone(self.memory.recall(record["id"]))
        self.assertIsNone(self.memory.long_term.get(record["id"]))
        self.assertEqual(self.memory.long_term.list_all(), [])
        self.assertEqual(self.search.search("owner classified"), [])
        self.assertEqual(self.retrieval.retrieve("owner classified"), [])

    def test_guest_cannot_edit_archive_or_delete_owner_memory(self):
        record = self._create_owner_record()
        self.security.enter_normal()
        self.assertIsNone(
            self.editor.update(record["id"], {"content": "changed"})
        )
        self.assertFalse(self.archive.archive(record["id"]))
        self.assertFalse(self.deletion.soft_delete(record["id"]))
        self.assertFalse(self.deletion.permanently_delete(record["id"]))

    def test_owner_cannot_read_secret_only_memory(self):
        record = self._create_secret_record()
        self.security.enter_owner(True, self.owner_pin)
        self.assertIsNone(self.memory.recall(record["id"]))
        self.assertEqual(self.search.search("restricted private"), [])
        self.assertEqual(self.retrieval.retrieve("restricted private"), [])
        with patch(
            "SECURITY.security_manager.getpass.getpass",
            return_value=self.secret_pin,
        ):
            self.security.enter_secret(secret_wake_phrase_detected=True)
        self.assertTrue(self.archive.archive(record["id"]))
        self.security.enter_owner(True, self.owner_pin)
        self.assertEqual(self.archive.list_archived(), [])
        self.assertFalse(self.archive.archive(record["id"]))
        self.assertFalse(self.archive.restore(record["id"]))
        self.assertFalse(self.deletion.soft_delete(record["id"]))
        self.assertFalse(self.deletion.permanently_delete(record["id"]))

    def test_owner_cannot_create_secret_only_memory(self):
        self.security.enter_owner(True, self.owner_pin)
        with self.assertRaises(PermissionError):
            self.memory.remember(
                "owner cannot classify as secret",
                {"sensitivity": "secret"},
            )

    def test_secret_mode_reads_authorized_owner_and_secret_memory(self):
        owner_record = self._create_owner_record()
        self.security.enter_normal()
        secret_record = self._create_secret_record()
        self.assertEqual(secret_record["access_mode"], "secret")
        self.security.enter_owner(True, self.owner_pin)
        self.assertIsNone(self.memory.recall(secret_record["id"]))
        with patch(
            "SECURITY.security_manager.getpass.getpass",
            return_value=self.secret_pin,
        ):
            self.security.enter_secret(secret_wake_phrase_detected=True)
        self.assertIsNotNone(self.memory.recall(owner_record["id"]))
        self.assertIsNotNone(self.memory.recall(secret_record["id"]))

    def test_secret_data_mutations_are_secret_mode_only(self):
        record = self._create_secret_record()
        self.security.enter_normal()
        self.assertIsNone(
            self.editor.update(record["id"], {"content": "changed"})
        )
        self.assertFalse(self.archive.archive(record["id"]))
        self.assertFalse(self.deletion.soft_delete(record["id"]))
        self.assertFalse(self.deletion.permanently_delete(record["id"]))

    def test_owner_can_manage_owner_memory(self):
        record = self._create_owner_record()
        self.assertIsNotNone(
            self.editor.update(record["id"], {"content": "owner updated note"})
        )
        self.assertTrue(self.archive.archive(record["id"]))
        self.assertEqual(len(self.archive.list_archived()), 1)
        self.assertTrue(self.archive.restore(record["id"]))
        self.assertTrue(self.deletion.soft_delete(record["id"]))
        self.assertTrue(self.deletion.restore(record["id"]))
        self.assertTrue(self.deletion.permanently_delete(record["id"]))

    def test_guest_cannot_replace_store_with_secret_data(self):
        record = self._create_owner_record()
        self.security.enter_normal()
        with self.assertRaises(PermissionError):
            self.memory.long_term.replace_all([record])

    def test_short_term_memory_and_session_isolation(self):
        from AI.context_manager import ContextManager
        ctx = ContextManager()
        ctx.add_message("s1", "user", "My favorite fruit is mango.")
        ctx.add_message("s2", "user", "My favorite fruit is apple.")
        s1_msgs = [m.content for m in ctx.get_messages("s1")]
        s2_msgs = [m.content for m in ctx.get_messages("s2")]
        self.assertIn("My favorite fruit is mango.", s1_msgs)
        self.assertNotIn("My favorite fruit is apple.", s1_msgs)
        self.assertIn("My favorite fruit is apple.", s2_msgs)

        # Guest temporary memory is cleared on end_session and never becomes permanent
        self.security.enter_normal()
        self.memory.remember_temporarily("guest temp note", session_id="guest-s1")
        self.memory.end_session("guest-s1")
        self.security.enter_owner(True, self.owner_pin)
        self.assertEqual(self.memory.long_term.list_all(), [])

    def test_owner_long_term_memory_persists_across_restart(self):
        record = self._create_owner_record()
        # Simulate restart with a new LongTermMemory and MemoryManager on the same directory
        restarted_store = LongTermMemory(self._directory.name)
        restarted_memory = MemoryManager(long_term=restarted_store, security=self.security)
        recalled = restarted_memory.recall(record["id"])
        self.assertIsNotNone(recalled)
        self.assertEqual(recalled["content"], "owner classified project note")

    def test_secret_memory_is_isolated_from_normal_and_owner_modes(self):
        record = self._create_secret_record()
        self.security.enter_normal()
        self.assertIsNone(self.memory.recall(record["id"]))
        self.security.enter_owner(True, self.owner_pin)
        self.assertIsNone(self.memory.recall(record["id"]))

    def test_corrupted_memory_file_is_handled_safely(self):
        from pathlib import Path
        corrupt_dir = tempfile.TemporaryDirectory()
        try:
            (Path(corrupt_dir.name) / "memories.json").write_text("{bad json", encoding="utf-8")
            store = LongTermMemory(corrupt_dir.name)
            mgr = MemoryManager(long_term=store, security=self.security)
            self.security.enter_owner(True, self.owner_pin)
            with self.assertRaises(RuntimeError):
                mgr.recall("anything")
        finally:
            corrupt_dir.cleanup()

    def test_missing_and_empty_memories_file_behavior(self):
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            store = LongTermMemory(tmp)
            mgr = MemoryManager(long_term=store, security=self.security)
            self.security.enter_owner(True, self.owner_pin)
            # Missing memories.json -> returns None / empty list safely
            self.assertIsNone(mgr.recall("missing-id"))
            # Empty memories.json (0 bytes) -> invalid JSON raises RuntimeError
            (Path(tmp) / "memories.json").write_text("", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                mgr.recall("missing-id")

    def test_storage_read_and_write_failure_handling(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = LongTermMemory(tmp)
            mgr = MemoryManager(long_term=store, security=self.security)
            self.security.enter_owner(True, self.owner_pin)
            with patch("pathlib.Path.open", side_effect=OSError("disk error")):
                with self.assertRaises((OSError, RuntimeError)):
                    mgr.remember("should fail on write")

    def test_duplicate_memory_entries_are_stored_with_distinct_ids(self):
        self.security.enter_owner(True, self.owner_pin)
        r1 = self.memory.remember("duplicate sample note")
        r2 = self.memory.remember("duplicate sample note")
        self.assertNotEqual(r1["id"], r2["id"])
        self.assertIsNotNone(self.memory.recall(r1["id"]))
        self.assertIsNotNone(self.memory.recall(r2["id"]))

    def test_secret_memory_access_ends_on_termination_and_expiry(self):
        record = self._create_secret_record()
        sid = self.security.sessions.create(mode="secret")
        self.assertIsNotNone(self.security.sessions.get(sid))
        # Session termination -> drop to normal -> secret memory inaccessible
        self.security.sessions.close(sid)
        self.security.enter_normal()
        self.assertIsNone(self.memory.recall(record["id"]))
        # Session expiry -> expired session returns None
        sid2 = self.security.sessions.create(mode="secret")
        with patch("SECURITY.session_manager.time.time", return_value=9999999999.0):
            self.assertIsNone(self.security.sessions.get(sid2))
