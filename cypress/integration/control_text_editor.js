context("Control Text Editor table rows", () => {
	const table = [
		"<table>",
		'<tr><td data-row="1"><b>A</b></td><td data-row="insert-column-right">B</td><td data-row="1"></td></tr>',
		'<tr><td data-row="row-import-1">C</td><td data-row="row-import-1">D</td><td data-row="row-import-1">E</td></tr>',
		"</table>",
	].join("");

	function check_table(field) {
		const rows = Array.from(field.quill.root.querySelector("table").rows);
		expect(rows.map((row) => Array.from(row.cells, (cell) => cell.textContent))).to.deep.equal(
			[
				["A", "B", ""],
				["C", "D", "E"],
			]
		);
		expect(rows[0].cells[0].querySelector("strong")).to.exist;
		expect(rows[1].cells[0].dataset.row).to.equal("row-import-1");
	}

	beforeEach(() => {
		cy.visit("/login");
		cy.request("/assets/assets.json").then(({ body }) => {
			cy.window().then((win) => win.frappe.require(body["controls.bundle.js"]));
		});
	});

	it("preserves physical rows when pasting legacy table cells", () => {
		cy.window().then((win) => {
			const field = win.frappe.ui.form.make_control({
				parent: win.document.body,
				df: { fieldtype: "Text Editor", fieldname: "contents" },
				render_input: true,
			});
			field.quill.setSelection(0);
			const clipboard = new win.DataTransfer();
			clipboard.setData("text/html", table);
			field.quill.root.dispatchEvent(
				new win.ClipboardEvent("paste", { clipboardData: clipboard, cancelable: true })
			);
			check_table(field);

			const pasted = field.get_input_value();
			const pasted_table = field.quill.root.querySelector("table").outerHTML;
			field.set_formatted_input("");
			field.set_formatted_input(table);
			check_table(field);
			expect(field.quill.root.querySelector("table").outerHTML).to.equal(pasted_table);
			const loaded = field.get_input_value();

			field.set_formatted_input("");
			field.set_formatted_input(pasted);
			check_table(field);
			expect(field.get_input_value()).to.equal(loaded);
		});
	});
});
