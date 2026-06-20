import frappe
from frappe.tests.utils import FrappeTestCase

from after_sales_workflow.workflow import ALLOWED_TRANSITIONS


class TestAfterSalesRequest(FrappeTestCase):
	def test_new_request_uses_default_status(self):
		request = frappe.new_doc("After Sales Request")

		self.assertEqual(request.status, "New")
		self.assertEqual(request.priority, "Medium")

	def test_new_request_transition_options(self):
		self.assertEqual(ALLOWED_TRANSITIONS["New"], {"Identified", "Incomplete", "Cancelled", "Suspended"})
		self.assertIn("Paid", ALLOWED_TRANSITIONS["Outstanding Balance"])
