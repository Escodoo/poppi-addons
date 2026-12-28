from odoo import models


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    def _prepare_invoice_line(self, **optional_values):
        values = super()._prepare_invoice_line(**optional_values)
        if self._is_taxed_before_ibscbs():
            values.update(self._prepare_reform_taxes(self.tax_id))
        return values
