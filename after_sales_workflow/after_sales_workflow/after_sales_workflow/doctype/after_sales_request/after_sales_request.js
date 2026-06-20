frappe.ui.form.on("After Sales Request", {
	refresh(frm) {
		if (frm.is_new()) {
			return;
		}

		frm.add_custom_button(__("Identify"), () => {
			frm.call("identify").then(() => frm.reload_doc());
		}, __("Workflow"));

		if (frm.doc.status === "Suspended") {
			frm.add_custom_button(__("Resume"), () => {
				frm.call("resume").then(() => frm.reload_doc());
			}, __("Workflow"));
		}
	},
});
