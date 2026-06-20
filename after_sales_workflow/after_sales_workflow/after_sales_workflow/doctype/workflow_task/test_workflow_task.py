import frappe
from frappe.tests.utils import FrappeTestCase


class TestWorkflowTask(FrappeTestCase):
	def test_completed_task_sets_completion_time(self):
		task = frappe.get_doc({"doctype": "Workflow Task", "status": "Completed"})
		task.run_method("validate")

		self.assertIsNotNone(task.completed_on)
