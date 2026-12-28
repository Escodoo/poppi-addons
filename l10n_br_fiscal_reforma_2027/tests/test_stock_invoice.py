from odoo.tests.common import Form

from .common import FEBRUARY, MARCH, TestInvoiceCommon


class TestStockInvoice(TestInvoiceCommon):
    """Entrega sem pedido de venda, feita antes do início do IBS/CBS."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.order.partner_id
        cls.product = cls.order.order_line[0].product_id
        cls.product.tracking = "none"
        cls.cbs_2027 = cls.env.ref("l10n_br_fiscal_reforma_2027.tax_cbs_2027")

    def _deliver(self, moment):
        warehouse = self.env["stock.warehouse"].search(
            [("company_id", "=", self.company.id)], limit=1
        )
        operation = self.env.ref("l10n_br_fiscal.fo_venda")
        common = {
            "location_id": warehouse.lot_stock_id.id,
            "location_dest_id": self.partner.property_stock_customer.id,
            "company_id": self.company.id,
            "fiscal_operation_id": operation.id,
            "invoice_state": "2binvoiced",
        }
        move_vals = dict(
            common,
            name=self.product.name,
            product_id=self.product.id,
            product_uom=self.product.uom_id.id,
            product_uom_qty=2,
            price_unit=100,
        )
        with self._at(moment):
            picking = self.env["stock.picking"].create(
                dict(
                    common,
                    partner_id=self.partner.id,
                    picking_type_id=warehouse.out_type_id.id,
                    move_lines=[(0, 0, move_vals)],
                )
            )
            move = picking.move_lines
            move._onchange_product_id_fiscal()
            move._onchange_fiscal_operation_id()
            move._onchange_fiscal_operation_line_id()
            move._onchange_commercial_quantity()
            move._onchange_fiscal_taxes()
            picking.action_confirm()
            move.quantity_done = 2
            picking._action_done()
        return picking

    def _invoice(self, picking, moment):
        with self._at(moment):
            wizard = self.env["stock.invoice.onshipping"].with_context(
                active_ids=picking.ids, active_model="stock.picking"
            )
            wizard = wizard.create(wizard.default_get(list(wizard._fields)))
            wizard.action_generate()
        return picking.invoice_ids

    def test_delivery_before_invoice_after_start(self):
        picking = self._deliver(FEBRUARY)
        move = picking.move_lines
        self.assertGreater(move.pis_value, 0)
        invoice = self._invoice(picking, MARCH)
        line = invoice.fiscal_line_ids
        self.assertFalse(line.pis_tax_id | line.cofins_tax_id)
        self.assertEqual(line.pis_value + line.cofins_value, 0)
        self.assertEqual(line.cbs_tax_id, self.cbs_2027)
        self.assertAlmostEqual(line.icms_value, move.icms_value)
        self.assertAlmostEqual(line.cbs_base, line.price_gross - line.icms_value)
        groups = set(invoice.invoice_line_ids.tax_ids.mapped("tax_group_id.name"))
        self.assertFalse({"PIS", "COFINS"} & groups)

    def test_delivery_and_invoice_before_start(self):
        picking = self._deliver(FEBRUARY)
        line = self._invoice(picking, FEBRUARY).fiscal_line_ids
        self.assertAlmostEqual(line.pis_value, picking.move_lines.pis_value)
        self.assertAlmostEqual(line.cbs_value, picking.move_lines.cbs_value)

    def test_return_keeps_taxes_of_original_delivery(self):
        """A devolução já lançada não é refeita ao ser faturada depois da virada."""
        picking = self._deliver(FEBRUARY)
        self._invoice(picking, FEBRUARY)
        with self._at(FEBRUARY):
            wizard = Form(
                self.env["stock.return.picking"].with_context(
                    active_id=picking.id, active_model="stock.picking"
                )
            )
            wizard.invoice_state = "2binvoiced"
            result = wizard.save().create_returns()
            returned = self.env["stock.picking"].browse(result["res_id"])
            returned.move_lines.quantity_done = 2
            returned._action_done()
        move = returned.move_lines
        self.assertTrue(move.pis_tax_id)
        line = self._invoice(returned, MARCH).fiscal_line_ids
        self.assertEqual(line.pis_tax_id, move.pis_tax_id)
        self.assertEqual(line.cbs_tax_id, move.cbs_tax_id)
