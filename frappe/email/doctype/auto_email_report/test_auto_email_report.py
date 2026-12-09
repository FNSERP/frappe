# Copyright (c) 2015, Frappe Technologies and Contributors
# License: MIT. See LICENSE
import json
from unittest.mock import Mock, patch

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_to_date, get_link_to_form, today
from frappe.utils.data import is_html

# test_records = frappe.get_test_records('Auto Email Report')


class TestAutoEmailReport(FrappeTestCase):
	def test_auto_email(self):
		frappe.delete_doc("Auto Email Report", "Permitted Documents For User")

		auto_email_report = get_auto_email_report()

		data = auto_email_report.get_report_content()

		self.assertTrue(is_html(data))
		self.assertTrue(str(get_link_to_form("Module Def", "Core")) in data)

		auto_email_report.format = "CSV"

		data = auto_email_report.get_report_content()
		self.assertTrue('"Language","Core"' in data)

		auto_email_report.format = "XLSX"

		data = auto_email_report.get_report_content()

	def test_dynamic_date_filters(self):
		auto_email_report = get_auto_email_report()

		auto_email_report.dynamic_date_period = "Weekly"
		auto_email_report.from_date_field = "from_date"
		auto_email_report.to_date_field = "to_date"

		auto_email_report.prepare_dynamic_filters()

		self.assertEqual(auto_email_report.filters["from_date"], add_to_date(today(), weeks=-1))
		self.assertEqual(auto_email_report.filters["to_date"], today())

	def test_previous_month_end_sets_base_date_on_send(self):
		auto_email_report = frappe.get_doc(
			{
				"doctype": "Auto Email Report",
				"report": "Employee List for HR",
				"report_type": "Script Report",
				"dynamic_date_period": "Previous Month End",
				"to_date_field": "base_date",
				"filter_meta": json.dumps([{"fieldname": "base_date", "label": "Base Date", "reqd": 1}]),
				"send_if_data": 1,
			}
		)
		auto_email_report.validate_mandatory_fields()

		report = Mock()
		report.get_data.return_value = ([], [])
		with (
			patch("frappe.email.doctype.auto_email_report.auto_email_report.today", return_value="2027-02-01"),
			patch.object(frappe, "get_doc", return_value=report),
		):
			auto_email_report.send()

		self.assertEqual(report.get_data.call_args.kwargs["filters"], {"base_date": "2027-01-31"})


def get_auto_email_report():
	if not frappe.db.exists("Auto Email Report", "Permitted Documents For User"):
		auto_email_report = frappe.get_doc(
			dict(
				doctype="Auto Email Report",
				report="Permitted Documents For User",
				report_type="Script Report",
				user="Administrator",
				enabled=1,
				email_to="test@example.com",
				format="HTML",
				frequency="Daily",
				filters=json.dumps(dict(user="Administrator", doctype="DocType")),
			)
		).insert()
	else:
		auto_email_report = frappe.get_doc("Auto Email Report", "Permitted Documents For User")

	return auto_email_report
