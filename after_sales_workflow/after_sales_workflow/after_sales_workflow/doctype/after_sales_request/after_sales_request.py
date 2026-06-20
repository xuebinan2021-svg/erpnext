# Copyright (c) 2026, xuebinan2021-svg and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class AfterSalesRequest(Document):
	"""The initial intake record for a customer after-sales request."""

	def validate(self):
		self.validate_contact_customer_link()

	def after_insert(self):
		self.add_activity("Created", _("After-sales request created."))

	def on_update(self):
		if self.has_value_changed("status"):
			self.add_activity("Status Changed", _("Status changed to {0}.").format(self.status))
		if self.has_value_changed("primary_attachment") and self.primary_attachment:
			self.add_activity("Attachment Added", _("Primary attachment updated."))

	def add_activity(self, action, details):
		frappe.get_doc(
			{
				"doctype": "After Sales Activity",
				"after_sales_request": self.name,
				"action": action,
				"details": details,
				"actor": frappe.session.user,
			}
		).insert(ignore_permissions=True)

	def validate_contact_customer_link(self):
		if not self.contact or not self.customer:
			return

		is_contact_linked = frappe.db.exists(
			"Dynamic Link",
			{
				"parenttype": "Contact",
				"parent": self.contact,
				"link_doctype": "Customer",
				"link_name": self.customer,
			},
		)

		if not is_contact_linked:
			frappe.throw(
				_("Contact {0} is not linked to Customer {1}.").format(self.contact, self.customer)
			)

	@frappe.whitelist()
	def identify(self):
		self.check_permission("write")
		if self.status not in {"New", "Incomplete"}:
			frappe.throw(_("Only new or incomplete requests can be identified."))

		self.status = "Identified"
		self.save()

	@frappe.whitelist()
	def resume(self):
		self.check_permission("write")
		if self.status != "Suspended":
			frappe.throw(_("Only suspended requests can be resumed."))

		self.status = self.status_before_suspend or "Identified"
		self.status_before_suspend = None
		self.save()
