from odoo import _, models
from odoo.exceptions import UserError


class FiscalDocument(models.Model):
    _inherit = "l10n_br_fiscal.document"

    def action_document_confirm(self):
        self._check_pis_cofins_after_ibscbs()
        return super().action_document_confirm()

    def _check_pis_cofins_after_ibscbs(self):
        """Bloqueio opcional do PIS/COFINS após o início do IBS/CBS (OCA #5965)."""
        for doc in self:
            company = doc.company_id
            start = company._ibscbs_start_datetime()
            if not (company.pis_cofins_block and start and doc.document_date):
                continue
            if doc.document_date < start:
                continue
            lines = doc.fiscal_line_ids.filtered(
                lambda line: not line.ibscbs_force_disable
                and (line.pis_value or line.cofins_value)
            )
            if lines:
                raise UserError(
                    _(
                        "O documento %(doc)s tem PIS/COFINS a partir de %(start)s, "
                        "quando já vale o IBS/CBS. Revise as linhas %(lines)s ou "
                        "marque-as como fato gerador anterior."
                    )
                    % {
                        "doc": doc.display_name,
                        "start": company.ibscbs_start_date.strftime("%d/%m/%Y"),
                        "lines": ", ".join(
                            line.name or line.product_id.display_name for line in lines
                        ),
                    }
                )
