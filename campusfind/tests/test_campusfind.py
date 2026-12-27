"""
Comprehensive unittest suite for CampusFind (compatible with pytest too).

Covers all 7 functional modules and edge cases required by the syllabus:
  - F1: SinglyLinkedList CRUD (add, view, edit, delete, empty)
  - F2: Linear Search (duplicates, unsuccessful) & HashTable (ID, normalized name, collisions, missing keys)
  - F3: Bubble Sort & Insertion Sort (by name, by date, identical output, metrics)
  - F4: Category HashTable Matching (strong match reasons, no-match case)
  - F5: Claim Queue FIFO (multiple claims, enqueue/dequeue order, approve/reject, empty queue)
  - F6: Undo Stack LIFO (multiple deletions, restore order, indexes re-synced, empty stack)
  - F7: Benchmark execution on n = 50, 100, 500 records
  - SQLite Persistence + 60 synthetic records seeding
"""

import os
import tempfile
import unittest

from database import Database
from dsa.algorithms import bubble_sort, insertion_sort, linear_search
from dsa.benchmark import run_benchmarks
from dsa.engine import CampusFindEngine
from dsa.hash_table import HashTable
from dsa.linked_list import SinglyLinkedList
from dsa.models import ItemRecord
from dsa.stack_queue import LinkedQueue, LinkedStack
from seed_data import SYNTHETIC_ITEMS, seed_database_if_empty


class TestLinkedListF1(unittest.TestCase):
    def test_empty_list_and_crud(self):
        ll = SinglyLinkedList()
        self.assertTrue(ll.is_empty())
        self.assertIsNone(ll.remove("NON-EXISTENT"))
        self.assertIsNone(ll.find_by_id("NON-EXISTENT"))

        a = ItemRecord("ID-1", "Bottle", "Water Bottle", "Blue", "Library", "2026-12-01", "lost")
        b = ItemRecord("ID-2", "Keys", "Keys", "Silver", "Parking Lot", "2026-12-02", "found")
        ll.append(a)
        ll.append(b)
        self.assertEqual(len(ll), 2)
        self.assertEqual(ll.find_by_id("ID-1").name, "Bottle")

        updated_a = ItemRecord("ID-1", "Blue Bottle", "Water Bottle", "Steel", "Library", "2026-12-01", "lost")
        self.assertTrue(ll.update("ID-1", updated_a))
        self.assertEqual(ll.find_by_id("ID-1").name, "Blue Bottle")

        removed = ll.remove("ID-1")
        self.assertEqual(removed.item_id, "ID-1")
        self.assertEqual(len(ll), 1)
        self.assertEqual(ll.to_list()[0].item_id, "ID-2")


class TestSearchAndHashTableF2(unittest.TestCase):
    def test_hash_table_collisions_and_missing_keys(self):
        # Force small capacity to guarantee collisions across separate chaining
        ht = HashTable(capacity=5)
        for i in range(15):
            ht.insert(f"KEY-{i}", f"VAL-{i}")
        self.assertEqual(len(ht), 15)
        val, cmp_count, _ = ht.get_with_stats("KEY-7")
        self.assertEqual(val, "VAL-7")
        self.assertGreaterEqual(cmp_count, 1)

        missing, miss_cmp, _ = ht.get_with_stats("NO-SUCH-KEY")
        self.assertIsNone(missing)
        self.assertGreaterEqual(miss_cmp, 0)

        self.assertTrue(ht.delete("KEY-7"))
        self.assertIsNone(ht.get("KEY-7"))
        self.assertFalse(ht.delete("KEY-7"))

    def test_linear_search_duplicates_and_miss(self):
        items = [
            ItemRecord("1", "Steel Water Bottle", "Water Bottle", "", "Canteen", "2026-12-01", "lost"),
            ItemRecord("2", "Steel Water Bottle", "Water Bottle", "", "Gym", "2026-12-02", "found"),
            ItemRecord("3", "Laptop Charger", "Electronics", "", "Lab", "2026-12-03", "lost"),
        ]
        found, metrics = linear_search(items, "steel water bottle", field="name")
        self.assertEqual(len(found), 2)
        self.assertEqual(metrics["comparisons"], 3)

        miss, miss_metrics = linear_search(items, "Quantum Jetpack", field="name")
        self.assertEqual(len(miss), 0)
        self.assertEqual(miss_metrics["comparisons"], 3)


class TestSortingF3(unittest.TestCase):
    def test_bubble_and_insertion_match_by_name_and_date(self):
        items = [
            ItemRecord("1", "Umbrella", "Accessories", "", "Bus Bay", "2026-12-10", "lost"),
            ItemRecord("2", "Book", "Book", "", "Library", "2026-12-05", "found"),
            ItemRecord("3", "Calculator", "Electronics", "", "Lab", "2026-12-20", "lost"),
            ItemRecord("4", "Book", "Book", "", "Canteen", "2026-12-01", "found"),
        ]
        b_name, bm = bubble_sort(items, sort_by="name")
        i_name, im = insertion_sort(items, sort_by="name")
        self.assertEqual([r.item_id for r in b_name], [r.item_id for r in i_name])
        self.assertGreater(bm["comparisons"], 0)
        self.assertGreater(im["comparisons"], 0)

        b_date, _ = bubble_sort(items, sort_by="date")
        i_date, _ = insertion_sort(items, sort_by="date")
        self.assertEqual([r.item_id for r in b_date], [r.item_id for r in i_date])
        self.assertEqual(b_date[0].date, "2026-12-01")
        self.assertEqual(b_date[-1].date, "2026-12-20")


class TestQueueStackF5F6(unittest.TestCase):
    def test_queue_fifo_and_empty(self):
        q = LinkedQueue()
        self.assertTrue(q.is_empty())
        self.assertIsNone(q.dequeue())
        q.enqueue("C1")
        q.enqueue("C2")
        q.enqueue("C3")
        self.assertEqual(q.dequeue(), "C1")
        self.assertEqual(q.dequeue(), "C2")
        self.assertEqual(q.peek(), "C3")
        self.assertEqual(q.dequeue(), "C3")
        self.assertIsNone(q.dequeue())

    def test_stack_lifo_and_empty(self):
        s = LinkedStack()
        self.assertTrue(s.is_empty())
        self.assertIsNone(s.pop())
        s.push("D1")
        s.push("D2")
        s.push("D3")
        self.assertEqual(s.pop(), "D3")
        self.assertEqual(s.pop(), "D2")
        self.assertEqual(s.peek(), "D1")
        self.assertEqual(s.pop(), "D1")
        self.assertIsNone(s.pop())


class TestEngineIntegrationAndSQLite(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.tmp.close()
        self.db = Database(self.tmp.name)
        self.engine = CampusFindEngine(db=self.db)
        seed_database_if_empty(self.engine)

    def tearDown(self):
        if os.path.exists(self.tmp.name):
            os.unlink(self.tmp.name)

    def test_seeded_count_and_duplicates(self):
        self.assertGreaterEqual(len(self.engine.get_all_items()), 50)
        self.assertEqual(len(self.engine.get_all_items()), len(SYNTHETIC_ITEMS))
        dups, _ = self.engine.lookup_hash("Steel Water Bottle", mode="name")
        self.assertEqual(len(dups), 4)

    def test_matching_and_no_match_cases_f4(self):
        matches = self.engine.get_matches_for_item("LST-1001")  # Black Hydro Flask
        self.assertTrue(len(matches) >= 1)
        self.assertEqual(matches[0]["found_item"]["item_id"], "FND-1002")
        self.assertGreaterEqual(matches[0]["score"], 75)
        self.assertTrue(len(matches[0]["reasons"]) >= 3)

        # No-match case: Yellow Umbrella (LST-1031) has no similar found umbrella
        no_matches = self.engine.get_matches_for_item("LST-1031")
        self.assertEqual(len(no_matches), 0)

    def test_claims_fifo_approve_and_reject_f5(self):
        pending = self.engine.get_pending_claims()
        self.assertEqual(len(pending), 3)
        first_id = pending[0].claim_id
        second_id = pending[1].claim_id

        processed_1 = self.engine.process_next_claim("approved", "Verified sticker")
        self.assertEqual(processed_1.claim_id, first_id)
        self.assertEqual(self.engine.get_item("FND-1002").status, "returned")

        processed_2 = self.engine.process_next_claim("rejected", "Serial mismatch")
        self.assertEqual(processed_2.claim_id, second_id)
        self.assertEqual(self.engine.get_item("FND-1004").status, "active")

    def test_undo_delete_lifo_reindexes_f6(self):
        self.engine.delete_item("FND-1002")
        self.engine.delete_item("LST-1003")
        self.assertIsNone(self.engine.get_item("LST-1003"))
        self.assertIsNone(self.engine.get_item("FND-1002"))

        restored_1 = self.engine.undo_last_delete()
        self.assertEqual(restored_1.item_id, "LST-1003")
        self.assertIsNotNone(self.engine.get_item("LST-1003"))

        restored_2 = self.engine.undo_last_delete()
        self.assertEqual(restored_2.item_id, "FND-1002")
        self.assertIsNotNone(self.engine.get_item("FND-1002"))
        # Category hash index restored too
        self.assertTrue(len(self.engine.get_matches_for_item("LST-1001")) >= 1)

    def test_persistence_across_restart(self):
        reloaded = CampusFindEngine(db=self.db)
        reloaded.load_from_db()
        self.assertEqual(len(reloaded.get_all_items()), len(SYNTHETIC_ITEMS))
        self.assertEqual(len(reloaded.get_pending_claims()), 3)

    def test_benchmarks_f7(self):
        res = run_benchmarks([50, 100, 500])
        self.assertEqual(len(res["rows"]), 3)
        for row in res["rows"]:
            self.assertTrue(row["sort_outputs_identical"])
            self.assertGreater(row["bubble_name_comparisons"], 0)
            self.assertGreater(row["insertion_name_comparisons"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
