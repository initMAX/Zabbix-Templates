"""Exercise the shipped SQL against ABB-shaped SQLite databases; no NAS needed."""
import json
from pathlib import Path
import sqlite3
import unittest


class BackupAgeTest(unittest.TestCase):
    def test_latest_attempt_and_successful_backup_are_independent(self):
        template = Path(__file__).resolve().parents[1] / '7.0/template_synology_abb_7.0.yaml'
        text = template.read_text()
        line = next(line.strip() for line in text.splitlines()
                    if 'params:' in line and 'config_device_id' in line)
        command = line[len("params: '"):-1].replace("''", "'")
        sql = command.split(' AS cfg; ', 1)[1][:-1]
        db = sqlite3.connect(':memory:')
        db.executescript("""
            ATTACH ':memory:' AS cfg;
            CREATE TABLE cfg.backup_task_device(device_id INTEGER);
            CREATE TABLE device_result_table(
                device_result_id INTEGER PRIMARY KEY, config_device_id INTEGER,
                device_name TEXT, status INTEGER, transfered_bytes INTEGER,
                time_start INTEGER, time_end INTEGER);
        """)
        # One fully successful backup per device, followed by each non-success state.
        rows = []
        for device, status in enumerate([1, 3, 4, 5, 8], 1):
            rows.extend([(device * 10, device, f'device-{device}', 2, 100, 90, 100),
                         (device * 10 + 1, device, f'device-{device}', status,
                          0, 200, 0 if status == 1 else 210)])
        rows.extend([(60, 6, 'new-success', 2, 100, 390, 400),
                     (70, 7, 'never-successful', 1, 0, 500, 0),
                     (80, 8, 'removed-device', 2, 100, 590, 600),
                     (90, 9, 'only-partial', 8, 100, 690, 700),
                     (100, 10, 'invalid-success-timestamp', 2, 0, 800, 0)])
        db.executemany('INSERT INTO device_result_table VALUES(?,?,?,?,?,?,?)', rows)
        db.executemany('INSERT INTO cfg.backup_task_device VALUES(?)',
                       [(i,) for i in range(1, 11) if i != 8])
        actual = {row['device_id']: row for row in json.loads(db.execute(sql).fetchone()[0])}
        self.assertNotIn(8, actual)
        for device, status in enumerate([1, 3, 4, 5, 8], 1):
            self.assertEqual(actual[device]['last_success_time_end'], 100)
            self.assertEqual(actual[device]['status'], status)
            self.assertEqual(actual[device]['time_start'], 200)
            self.assertEqual(actual[device]['time_end'], 0 if status == 1 else 210)
        self.assertEqual(actual[6]['last_success_time_end'], 400)
        for device in [7, 9, 10]:
            self.assertEqual(actual[device]['last_success_time_end'], 0)
        # The age consumer must use the successful timestamp, while duration/end
        # consumers continue to describe the latest attempt.
        age = text.split("key: 'abb.device.time.since[", 1)[1].split('              master_item:', 1)[0]
        self.assertIn('].last_success_time_end.first()', age)
        self.assertNotIn('].time_end.first()', age)


if __name__ == '__main__':
    unittest.main()
