import frappe
from frappe.tests.utils import FrappeTestCase


class TestAfterSalesRequest(FrappeTestCase):
	def test_new_request_uses_default_status(self):
		request = frappe.new_doc("After Sales Request")

		self.assertEqual(request.status, "New")
		self.assertEqual(request.priority, "Medium")
