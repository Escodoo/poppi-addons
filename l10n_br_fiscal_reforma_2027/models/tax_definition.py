from odoo import fields, models

from odoo.addons.l10n_br_fiscal.constants.fiscal import (
    TAX_DOMAIN_COFINS,
    TAX_DOMAIN_PIS,
)


class TaxDefinition(models.Model):
    _inherit = "l10n_br_fiscal.tax.definition"

    def map_tax_definition(self, company, *args, **kwargs):
        """Respeita date_start/date_end, como a 18.0 faz (OCA #5909 e #5018).

        A data de referência vem do contexto (fiscal_reference_date), posto pela
        linha do documento; sem ela, vale o momento atual.

        A partir do início do IBS/CBS, descarta o PIS/COFINS de qualquer origem
        (empresa, operação, CFOP ou perfil do parceiro).
        """
        definitions = super().map_tax_definition(company, *args, **kwargs)
        ref = self.env.context.get("fiscal_reference_date") or fields.Datetime.now()
        start = company._ibscbs_start_datetime()
        if start and ref >= start:
            definitions = definitions.filtered(
                lambda d: d.tax_domain not in (TAX_DOMAIN_PIS, TAX_DOMAIN_COFINS)
            )
        return definitions.filtered(
            lambda d: (not d.date_start or d.date_start <= ref)
            and (not d.date_end or d.date_end >= ref)
        )
