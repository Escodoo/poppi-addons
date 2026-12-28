from odoo import fields, models


class StockInvoiceOnshipping(models.TransientModel):
    _inherit = "stock.invoice.onshipping"

    def _get_invoice_line_values(self, moves, invoice_values, invoice):
        """Entrega sem pedido: os impostos vêm da própria entrega.

        Com pedido, já chegam refeitos pela linha do pedido.
        """
        values = super()._get_invoice_line_values(moves, invoice_values, invoice)
        move = fields.first(moves)
        if (
            self._get_invoice_type() == "out_invoice"
            and not move.sale_line_id
            and move._is_taxed_before_ibscbs()
        ):
            values.update(move._prepare_reform_taxes(move.tax_ids))
        return values
