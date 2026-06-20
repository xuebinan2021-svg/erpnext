from frappe.model.document import Document
from frappe.utils import now_datetime


class WorkflowTask(Document):
	def validate(self):
		if self.status == "Completed" and not self.completed_on:
			self.completed_on = now_datetime()
		elif self.status != "Completed":
			self.completed_on = None
