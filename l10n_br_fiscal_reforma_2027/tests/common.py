from datetime import datetime
from unittest.mock import patch

from odoo import fields
from odoo.tests.common import SavepointCase

FEBRUARY = datetime(2027, 2, 15, 15)
MARCH = datetime(2027, 3, 15, 15)


class TestInvoiceCommon(SavepointCase):
    """Empresa com IBS/CBS a partir de 01/03/2027, para faturar antes e depois."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.order = cls.env.ref("l10n_br_sale.lc_so_only_products")
        cls.company = cls.order.company_id
        cls.env = cls.env(
            context=dict(cls.env.context, allowed_company_ids=cls.company.ids)
        )
        cls.order = cls.order.with_env(cls.env)
        cls.company.partner_id.tz = "America/Sao_Paulo"
        cls.company.ibscbs_start_date = "2027-03-01"
        cls.company.tax_classification_id = False
        definitions = cls.env["l10n_br_fiscal.tax.definition"]
        # CBS/IBS cadastrados no CFOP prevaleceriam sobre os da empresa.
        definitions.search(
            [("cfop_id", "!=", False), ("tax_domain", "in", ("cbs", "ibs"))]
        ).unlink()
        for name in ("cbs_2026", "ibs_uf_2026", "cbs_2027", "ibs_uf_2027"):
            definitions |= cls.env.ref(
                f"l10n_br_fiscal_reforma_2027.tax_def_{name}_geral"
            )
        definitions.write({"company_id": cls.company.id})
        cls._setup_accounting()

    @classmethod
    def _setup_accounting(cls):
        """Diário e contas próprios: a empresa pode não ter plano de contas."""

        def account(code, name, user_type, **vals):
            return cls.env["account.account"].create(
                dict(
                    vals,
                    code=code,
                    name=name,
                    user_type_id=cls.env.ref(
                        f"account.data_account_type_{user_type}"
                    ).id,
                    company_id=cls.company.id,
                )
            )

        income = account("REF.1", "Receita", "revenue")
        receivable = account("REF.2", "Clientes", "receivable", reconcile=True)
        cls.journal = cls.env["account.journal"].create(
            {
                "name": "Vendas - Reforma",
                "code": "REF",
                "type": "sale",
                "company_id": cls.company.id,
                "default_account_id": income.id,
            }
        )
        # Usado pela valorização do estoque.
        cls.env["account.journal"].create(
            {
                "name": "Diversos - Reforma",
                "code": "REFG",
                "type": "general",
                "company_id": cls.company.id,
            }
        )
        partners = cls.order.partner_id | cls.order.partner_invoice_id
        for partner in partners | partners.commercial_partner_id:
            partner.with_company(
                cls.company
            ).property_account_receivable_id = receivable
        products = cls.order.order_line.product_id.with_company(cls.company)
        products.write({"property_account_income_id": income.id})
        operations = cls.order.fiscal_operation_id
        operations |= operations.return_fiscal_operation_id
        operations |= cls.order.order_line.fiscal_operation_id
        operations |= cls.env.ref("l10n_br_fiscal.fo_venda")
        for operation in operations | operations.return_fiscal_operation_id:
            operation.with_company(cls.company).journal_id = cls.journal

    def _at(self, moment):
        return patch.object(fields.Datetime, "now", staticmethod(lambda *a: moment))
