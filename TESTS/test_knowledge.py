import unittest
from KNOWLEDGE.knowledge_manager import KnowledgeManager
class KnowledgeTests(unittest.TestCase):
 def test_index_and_retrieve(self):
  k=KnowledgeManager(); k.add_text("ESP32 is a microcontroller board","notes.txt"); self.assertTrue(k.query("ESP32"))
 def test_empty_document_rejected(self):
  with self.assertRaises(ValueError): KnowledgeManager().add_text("   ")
