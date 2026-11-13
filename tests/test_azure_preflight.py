import subprocess
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from tools.azure_preflight import failure_message, preflight


class AzurePreflightTests(unittest.TestCase):
    def account(self, state="Enabled"):
        return {"id": "00000000-0000-0000-0000-000000000001", "name": "fixture", "state": state}

    def quotas(self, limit=4, used=0):
        return {"value": [
            {"name": {"value": "regional", "localizedValue": "Localized regional quota"},
             "type": "Microsoft.MachineLearningServices/dedicatedCores/usages", "currentValue": used, "limit": limit},
            {"name": {"value": "Standard DSv2 Family Cluster Dedicated vCPUs", "localizedValue": "Localized family quota"},
             "type": "Microsoft.MachineLearningServices/vmFamily/usages", "currentValue": used, "limit": limit}]}

    def test_unregistered_provider_stops_before_quota_query(self):
        with patch("tools.azure_preflight.azure_json", side_effect=[self.account(), {"registrationState": "NotRegistered"}]) as azure, redirect_stdout(StringIO()):
            with self.assertRaisesRegex(SystemExit, "az provider register"):
                preflight("westeurope")
        self.assertEqual(azure.call_count, 2)
        self.assertFalse(any(call.args[0][0] == "rest" for call in azure.call_args_list))

    def test_four_free_cores_pass_and_identifiers_are_not_printed(self):
        with patch("tools.azure_preflight.azure_json", side_effect=[self.account(), {"registrationState": "Registered"}, self.quotas()]), redirect_stdout(StringIO()) as output:
            preflight("westeurope")
        self.assertNotIn(self.account()["id"], output.getvalue())
        self.assertIn('"available": 4', output.getvalue())

    def test_allocated_cores_reduce_available_quota(self):
        with patch("tools.azure_preflight.azure_json", side_effect=[self.account(), {"registrationState": "Registered"}, self.quotas(limit=4, used=1)]), redirect_stdout(StringIO()):
            with self.assertRaisesRegex(SystemExit, "Insufficient quota"):
                preflight("westeurope")

    def test_nested_quota_service_error_has_targeted_recovery(self):
        error = subprocess.CalledProcessError(1, ["az", "rest"], stderr='ERROR: {"message":"Subscription is not found in Quota service", "innerError":{"code":"SubscriptionNotFoundError"}}')
        message = failure_message(error)
        self.assertIn("Microsoft.MachineLearningServices --wait", message)
        self.assertIn("Microsoft.Quota --wait", message)
        self.assertIn("contact Azure support", message)
        self.assertIn("does not establish", message)

    def test_disabled_subscription_stops_before_provider_query(self):
        with patch("tools.azure_preflight.azure_json", return_value=self.account("Disabled")) as azure, redirect_stdout(StringIO()):
            with self.assertRaisesRegex(SystemExit, "not enabled"):
                preflight("westeurope")
        self.assertEqual(azure.call_count, 1)
