from odoo.exceptions import UserError

from .common import FEBRUARY, MARCH, TestInvoiceCommon


class TestSaleInvoice(TestInvoiceCommon):
    """Pedido feito antes do início do IBS/CBS e faturado depois."""

    def _confirm_order(self, moment):
        with self._at(moment):
            for line in self.order.order_line:
                line._onchange_product_id_fiscal()
                line._onchange_fiscal_operation_id()
                line._onchange_fiscal_operation_line_id()
                line._onchange_fiscal_tax_ids()
            self.order.action_confirm()
        return self.order.order_line

    def _create_invoice(self, moment):
        with self._at(moment):
            return self.order._create_invoices(final=True)

    def test_order_before_invoice_after_start(self):
        order_lines = self._confirm_order(FEBRUARY)
        self.assertTrue(all(line.pis_value > 0 for line in order_lines))
        invoice = self._create_invoice(MARCH)
        cbs_2027 = self.env.ref("l10n_br_fiscal_reforma_2027.tax_cbs_2027")
        ibs_2027 = self.env.ref("l10n_br_fiscal_reforma_2027.tax_ibs_uf_2027")
        self.assertEqual(len(invoice.fiscal_line_ids), len(order_lines))
        for line in invoice.fiscal_line_ids:
            self.assertFalse(line.pis_tax_id | line.cofins_tax_id)
            self.assertFalse(line.pis_cst_id | line.cofins_cst_id)
            self.assertEqual(line.pis_value + line.cofins_value, 0)
            self.assertEqual(line.cbs_tax_id, cbs_2027)
            self.assertEqual(line.ibs_tax_id, ibs_2027)
            self.assertIn(cbs_2027, line.fiscal_tax_ids)
            self.assertFalse(
                line.fiscal_tax_ids.filtered(
                    lambda tax: tax.tax_domain in ("pis", "cofins")
                )
            )
            # Base sem PIS/COFINS: valor do produto menos ICMS.
            self.assertAlmostEqual(line.cbs_base, line.price_gross - line.icms_value)
        for field in ("icms_value", "ipi_value"):
            self.assertAlmostEqual(
                sum(invoice.fiscal_line_ids.mapped(field)),
                sum(order_lines.mapped(field)),
            )
        accounting_taxes = invoice.invoice_line_ids.tax_ids.mapped("tax_group_id.name")
        self.assertFalse({"PIS", "COFINS"} & set(accounting_taxes))

    def test_order_and_invoice_before_start(self):
        order_lines = self._confirm_order(FEBRUARY)
        invoice = self._create_invoice(FEBRUARY)
        for field in ("pis_value", "cofins_value", "cbs_value", "ibs_value"):
            self.assertAlmostEqual(
                sum(invoice.fiscal_line_ids.mapped(field)),
                sum(order_lines.mapped(field)),
            )
        self.assertTrue(all(ln.pis_value > 0 for ln in invoice.fiscal_line_ids))

    def test_draft_invoice_from_before_start_is_blocked(self):
        """Fatura em rascunho de antes do início: o bloqueio opcional a segura."""
        self._confirm_order(FEBRUARY)
        invoice = self._create_invoice(FEBRUARY)
        self.company.pis_cofins_block = True
        invoice.fiscal_document_id.document_date = MARCH
        with self._at(MARCH), self.assertRaises(UserError):
            invoice.action_post()
