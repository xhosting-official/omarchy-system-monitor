import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location('smart_reader',ROOT/'smart-reader.py')
m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)


class SmartTests(unittest.TestCase):
    def test_health_is_an_explicit_flag_without_drive_identifiers(self):
        with patch.object(m,'query',return_value={'temperature':{'current':35},'smart_status':{'passed':False},'serial_number':'not-published'}):
            self.assertEqual(m.read_metrics('/dev/example'),(35,True))

    def test_standby_and_missing_readings_stay_unknown(self):
        with patch.object(m,'query',return_value={}):
            self.assertEqual(m.read_metrics('/dev/example'),(None,None))

    def test_nvme_critical_warning_and_healthy_status(self):
        with patch.object(m,'query',return_value={'temperature':{'current':40},'smart_status':{'passed':True},'nvme_smart_health_information_log':{'critical_warning':1}}):
            self.assertEqual(m.read_metrics('/dev/example'),(40,True))
        with patch.object(m,'query',return_value={'smart_status':{'passed':True}}):
            self.assertEqual(m.read_metrics('/dev/example'),(None,False))
