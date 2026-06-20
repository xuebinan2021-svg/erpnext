frappe.listview_settings["After Sales Request"] = {
	add_fields: ["status", "priority", "customer", "request_owner", "received_on"],
	hide_name_column: true,
	get_indicator(doc) {
		const colors = {
			New: "blue",
			Identified: "orange",
			Closed: "green",
			Cancelled: "red",
			Suspended: "grey",
		};
		return [__(doc.status), colors[doc.status] || "yellow", `status,=,${doc.status}`];
	},
	onload(listview) {
		listview.page.add_field({
			fieldtype: "Select",
			fieldname: "after_sales_status",
			label: __("Workflow Status"),
			options: "\nNew\nIdentified\nQuotation Pending\nQuotation Approval Pending\nQuoted\nCustomer Confirmed\nTo Procure / To Stock\nArrived\nTo Deliver\nDelivered\nInvoiced\nPaid\nClosed\nCancelled\nIncomplete\nQuotation Rejected\nProcurement Delayed\nArrival Delayed\nDelivery Delayed\nOutstanding Balance\nSuspended",
			change() {
				const status = listview.page.fields_dict.after_sales_status.get_value();
				if (status) {
					listview.filter_area.add(["After Sales Request", "status", "=", status]);
				}
			},
		});
	},
};
