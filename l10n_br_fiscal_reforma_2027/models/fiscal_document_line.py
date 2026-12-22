from odoo import api, fields, models


class FiscalDocumentLine(models.Model):
    _inherit = "l10n_br_fiscal.document.line"

    ibscbs_force_disable = fields.Boolean(
        string="Ignorar IBS/CBS (Fato Gerador Anterior)",
        default=False,
        help=(
            "Marque esta opção ao emitir em 2027 uma nota (ex.: devolução ou "
            "complementar) cujo fato gerador ocorreu em 2026."
        ),
    )
    ibscbs_active = fields.Boolean(
        string="IBS/CBS Ativo",
        compute="_compute_ibscbs_active",
        store=True,
    )

    def _get_fiscal_reference_date(self):
        self.ensure_one()
        doc = self.document_id
        ref_date = getattr(doc, "document_date", False) or getattr(
            doc, "date_invoice", False
        )
        if ref_date:
            return fields.Date.to_date(ref_date)
        return fields.Date.context_today(self)

    def _is_ibscbs_active(self):
        self.ensure_one()
        if self.ibscbs_force_disable:
            return False
        ref_date = self._get_fiscal_reference_date()
        company = self.document_id.company_id or self.env.company
        start_date = company.ibscbs_start_date
        if not start_date or ref_date < start_date:
            return False
        op_line = self.fiscal_operation_line_id
        if op_line:
            if op_line.ibscbs_date_start and ref_date < op_line.ibscbs_date_start:
                return False
            if op_line.ibscbs_date_end and ref_date > op_line.ibscbs_date_end:
                return False
        return True

    @api.depends(
        "ibscbs_force_disable",
        "document_id.document_date",
        "document_id.company_id.ibscbs_start_date",
        "fiscal_operation_line_id.ibscbs_date_start",
        "fiscal_operation_line_id.ibscbs_date_end",
    )
    def _compute_ibscbs_active(self):
        for line in self:
            line.ibscbs_active = line._is_ibscbs_active()