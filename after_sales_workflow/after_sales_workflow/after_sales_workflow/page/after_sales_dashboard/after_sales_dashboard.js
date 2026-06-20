frappe.pages["after-sales-dashboard"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("After Sales Dashboard"), single_column: true });
	frappe.call("after_sales_workflow.api.get_workflow_dashboard").then((r) => {
		const cards = (r.message.statuses || [])
			.map((row) => `<div class="col-sm-3 mb-3"><div class="frappe-card p-3"><div class="text-muted">${frappe.utils.escape_html(row.status)}</div><h2>${row.count}</h2></div></div>`)
			.join("");
		page.body.html(`<div class="row">${cards}</div><h4 class="mt-4">${__("Overdue Workflow Tasks")}: ${r.message.overdue_tasks}</h4>`);
	});
};
