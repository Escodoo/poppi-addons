from datetime import timedelta

from odoo import api, fields, models


class FiscalDocumentLine(models.Model):
    _inherit = "l10n_br_fiscal.document.line"

    ibscbs_force_disable = fields.Boolean(
        string="Ignorar IBS/CBS (Fato Gerador Anterior)",
        default=False,
        help=(
            "Marque esta opção ao emitir depois da virada uma nota (ex.: devolução ou "
            "complementar) cujo fato gerador ocorreu antes dela."
        ),
    )
    ibscbs_active = fields.Boolean(
        string="IBS/CBS Ativo",
        compute="_compute_ibscbs_active",
        store=True,
    )

    def _get_tax_reference_date(self):
        """Data em que se buscam as definições de imposto vigentes.

        É a data do documento. Na linha de fato gerador anterior, é o último
        instante antes do início do IBS/CBS, o que mantém o PIS/COFINS.
        """
        self.ensure_one()
        start = self._get_ibscbs_start()
        if self.ibscbs_force_disable and start:
            return start - timedelta(seconds=1)
        return self.document_id.document_date or fields.Datetime.now()

    def _get_ibscbs_start(self):
        company = self.document_id.company_id or self.env.company
        return company._ibscbs_start_datetime()

    def _is_ibscbs_active(self):
        self.ensure_one()
        start = self._get_ibscbs_start()
        return bool(start) and self._get_tax_reference_date() >= start

    @api.depends(
        "ibscbs_force_disable",
        "document_id.document_date",
        "document_id.company_id.ibscbs_start_date",
    )
    def _compute_ibscbs_active(self):
        for line in self:
            line.ibscbs_active = line._is_ibscbs_active()

    @api.onchange("fiscal_operation_line_id")
    def _onchange_fiscal_operation_line_id(self):
        line = self.with_context(fiscal_reference_date=self._get_tax_reference_date())
        return super(FiscalDocumentLine, line)._onchange_fiscal_operation_line_id()

    def _export_fields_nfe_40_imposto(self, xsd_fields, class_obj, export_dict):
        """Sem PIS/COFINS, o grupo sairia sem CST, o que o schema da NF-e rejeita."""
        res = super()._export_fields_nfe_40_imposto(xsd_fields, class_obj, export_dict)
        if self.ibscbs_active:
            if not self.pis_cst_id:
                xsd_fields.remove("nfe40_PIS")
            if not self.cofins_cst_id:
                xsd_fields.remove("nfe40_COFINS")
        return res
