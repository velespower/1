import unittest
import os
import json
import datetime

# Add project root to the Python path to allow importing 'main'
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import handle_message, save_memory_to_db, create_reply_action

class TestHandleMessage(unittest.TestCase):

    def test_standard_message_returns_reply(self):
        """Test that a standard message results in a 'reply' action."""
        message = {"text": "hello world"}
        action = handle_message(message)
        self.assertEqual(action['action'], 'reply')
        self.assertIn("hello world", action['text_long'])

    def test_save_command_returns_db_save(self):
        """Test that a 'запомни' command results in a 'db_save_memory' action."""
        message = {"text": "запомни купить молоко"}
        action = handle_message(message)
        self.assertEqual(action['action'], 'db_save_memory')
        self.assertIn('payload', action)
        self.assertEqual(action['payload']['content'], 'купить молоко')

    def test_empty_save_command_returns_reply(self):
        """Test that an empty 'запомни' command results in a specific 'reply' action."""
        message = {"text": "сохрани"}
        action = handle_message(message)
        self.assertEqual(action['action'], 'reply')
        self.assertEqual(action['text_short'], 'Нечего запоминать.')

class TestSaveMemoryToDb(unittest.TestCase):

    def setUp(self):
        """Set up a temporary test database file."""
        self.test_db_file = "test_memory_db.json"
        # Ensure the file does not exist before a test
        if os.path.exists(self.test_db_file):
            os.remove(self.test_db_file)

    def tearDown(self):
        """Clean up the temporary test database file."""
        if os.path.exists(self.test_db_file):
            os.remove(self.test_db_file)

    def test_save_creates_file_and_saves_data(self):
        """Test that saving creates a new file and writes the first record."""
        self.assertFalse(os.path.exists(self.test_db_file))

        record = {"title": "Test", "content": "Test content"}
        save_memory_to_db(record, db_file=self.test_db_file)

        self.assertTrue(os.path.exists(self.test_db_file))

        with open(self.test_db_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['content'], 'Test content')

    def test_save_appends_to_existing_file(self):
        """Test that saving appends a new record to an existing file."""
        # Pre-populate the file with one record
        initial_record = {"title": "Initial", "content": "Initial content"}
        with open(self.test_db_file, 'w', encoding='utf-8') as f:
            json.dump([initial_record], f)

        # Save a new record
        new_record = {"title": "New", "content": "New content"}
        save_memory_to_db(new_record, db_file=self.test_db_file)

        # Verify the file now contains two records
        with open(self.test_db_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.assertEqual(len(data), 2)
        self.assertEqual(data[1]['content'], 'New content')

if __name__ == '__main__':
    unittest.main()
