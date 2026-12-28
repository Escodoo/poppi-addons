from odoo import fields
from odoo.tests.common import TransactionCase


class TestMarchStart(TransactionCase):
    def test_march_first_start(self):
        """Testa vigência começando em 01/03/2027 (adiamento)"""
        company = self.env.company
        original = company.ibscbs_start_date
        company.ibscbs_start_date = fields.Date.to_date("2027-03-01")

        try:
            tc = self.env["l10n_br_fiscal.tax.classification"].search(
                [("tax_ibs_id", "!=", False)], limit=1
            )
            op = self.env["l10n_br_fiscal.operation.line"].search(
                [("tax_classification_id", "=", tc.id)], limit=1
            )
            product = self.env["product.product"].search([], limit=1)
            partner = company.partner_id
            doc_type = self.env["l10n_br_fiscal.document.type"].search(
                [("type", "=", "icms"), ("electronic", "=", True)], limit=1
            )
            doc_serie = self.env["l10n_br_fiscal.document.serie"].search(
                [
                    ("company_id", "=", company.id),
                    ("document_type_id", "=", doc_type.id),
                ],
                limit=1,
            )
            fiscal_op = self.env["l10n_br_fiscal.operation"].search([], limit=1)

            # Feb 15 2027 - before March 1
            doc = self.env["l10n_br_fiscal.document"].create(
                {
                    "company_id": self.env.company.id,
                    "partner_id": partner.id,
                    "document_type_id": doc_type.id,
                    "document_serie_id": doc_serie.id,
                    "document_date": "2027-02-15",
                    "fiscal_operation_id": fiscal_op.id,
                }
            )
            line = self.env["l10n_br_fiscal.document.line"].create(
                {
                    "product_id": product.id,
                    "quantity": 1,
                    "price_unit": 100.0,
                    "fiscal_operation_line_id": op.id,
                    "fiscal_operation_id": fiscal_op.id,
                    "cfop_id": op.cfop_internal_id.id,
                    "document_id": doc.id,
                }
            )
            line._compute_amounts()
            self.assertFalse(line.ibscbs_active)

            # Mar 15 2027 - after March 1
            doc2 = self.env["l10n_br_fiscal.document"].create(
                {
                    "company_id": self.env.company.id,
                    "partner_id": partner.id,
                    "document_type_id": doc_type.id,
                    "document_serie_id": doc_serie.id,
                    "document_date": "2027-03-15",
                    "fiscal_operation_id": fiscal_op.id,
                }
            )
            line2 = self.env["l10n_br_fiscal.document.line"].create(
                {
                    "product_id": product.id,
                    "quantity": 1,
                    "price_unit": 100.0,
                    "fiscal_operation_line_id": op.id,
                    "fiscal_operation_id": fiscal_op.id,
                    "cfop_id": op.cfop_internal_id.id,
                    "document_id": doc2.id,
                }
            )
            line2._compute_amounts()
            self.assertTrue(line2.ibscbs_active)
        finally:
            company.ibscbs_start_date = original
