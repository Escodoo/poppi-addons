from odoo import fields, models

from odoo.addons.l10n_br_fiscal.constants.fiscal import (
    TAX_DOMAIN_CBS,
    TAX_DOMAIN_COFINS,
    TAX_DOMAIN_IBS,
    TAX_DOMAIN_PIS,
)
from odoo.addons.l10n_br_fiscal.models.tax import TAX_DICT_VALUES

REFORM_DOMAINS = (TAX_DOMAIN_PIS, TAX_DOMAIN_COFINS, TAX_DOMAIN_CBS, TAX_DOMAIN_IBS)


class FiscalDocumentLineMixinMethods(models.AbstractModel):
    _inherit = "l10n_br_fiscal.document.line.mixin.methods"

    def _is_taxed_before_ibscbs(self):
        """O IBS/CBS já vale, mas a linha ainda traz o PIS/COFINS de antes."""
        self.ensure_one()
        if not self.fiscal_operation_line_id:
            return False
        start = self.company_id._ibscbs_start_datetime()
        return bool(
            start
            and fields.Datetime.now() >= start
            and (self.pis_tax_id or self.cofins_tax_id)
        )

    def _prepare_reform_taxes(self, accounting_taxes):
        """Refaz PIS, COFINS, CBS e IBS com as regras vigentes agora.

        Os demais impostos ficam como estão na linha de origem.
        """
        self.ensure_one()
        mapped = self.fiscal_operation_line_id.map_fiscal_taxes(
            company=self.company_id,
            partner=self._get_fiscal_partner(),
            product=self.product_id,
            ncm=self.ncm_id,
            nbm=self.nbm_id,
            nbs=self.nbs_id,
            cest=self.cest_id,
            city_taxation_code=self.city_taxation_code_id,
            national_taxation_code=self.national_taxation_code_id,
            service_type=self.service_type_id,
            ind_final=self.ind_final,
        )["taxes"]
        old_taxes = self.fiscal_tax_ids.filtered(
            lambda tax: tax.tax_domain in REFORM_DOMAINS
        )
        new_taxes = self.env["l10n_br_fiscal.tax"]
        for domain in REFORM_DOMAINS:
            new_taxes |= mapped.get(domain, new_taxes.browse())
        fiscal_taxes = self.fiscal_tax_ids - old_taxes | new_taxes
        result = self._compute_taxes(fiscal_taxes)

        operation = self.fiscal_operation_id
        accounting_taxes = accounting_taxes - old_taxes.account_taxes(
            fiscal_operation=operation
        ) | new_taxes.account_taxes(fiscal_operation=operation)
        values = {
            "fiscal_tax_ids": [(6, 0, fiscal_taxes.ids)],
            "tax_ids": [(6, 0, accounting_taxes.ids)],
            "amount_tax_included": result.get("amount_included", 0.0),
            "amount_tax_not_included": result.get("amount_not_included", 0.0),
            "amount_tax_withholding": result.get("amount_withholding", 0.0),
            "estimate_tax": result.get("estimate_tax", 0.0),
        }
        for domain in REFORM_DOMAINS:
            tax = new_taxes.filtered(lambda t, domain=domain: t.tax_domain == domain)
            values[f"{domain}_tax_id"] = tax.id
            prepare_fields = getattr(self, f"_prepare_fields_{domain}")
            values.update(
                prepare_fields(result["taxes"][domain] if tax else TAX_DICT_VALUES)
            )
        return values
