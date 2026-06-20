# Copyright (c) 2026, xuebinan2021-svg and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class AfterSalesRequest(Document):
	"""The initial intake record for a customer after-sales request."""

	def validate(self):
		self.validate_contact_customer_link()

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

		self.status = "Identified"
		self.save()
