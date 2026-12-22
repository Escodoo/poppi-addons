from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    ibscbs_start_date = fields.Date(
        string="Início de Vigência IBS/CBS",
        default="2027-01-01",
        help=(
            "Data de corte global para ativar o cálculo e as tags de IBS e CBS. "
            "Se houver adiamento oficial (ex.: 01/03/2027), basta alterar aqui."
        ),
    )
    pis_cofins_end_date = fields.Date(
        string="Fim de Vigência PIS/COFINS",
        default="2026-12-31",
        help="Último dia de vigência padrão para PIS/COFINS antes da transição.",
    )
    simples_ibs_cbs_regime = fields.Selection(
        selection=[
            ("das", "Dentro do DAS"),
            ("regular", "Regime Regular (opção semestral)"),
        ],
        string="Regime IBS/CBS Simples Nacional",
        default="das",
        help=(
            "Como a empresa do Simples apura IBS e CBS: dentro do DAS (padrão) "
            "ou regime regular (opção semestral)."
        ),
    )
    nfe40_tpRegimeIBSCBS = fields.Char(
        string="tpRegimeIBSCBS (NF-e)",
        compute="_compute_nfe40_tpRegimeIBSCBS",
        help="Regime IBS/CBS para NF-e (NT 2026.005). Valor 1 quando Simples no regime regular.",
    )

    def _compute_nfe40_tpRegimeIBSCBS(self):
        for company in self:
            if company.tax_framework in ("1", "2") and company.simples_ibs_cbs_regime == "regular":
                company.nfe40_tpRegimeIBSCBS = "1"
            else:
                company.nfe40_tpRegimeIBSCBS = False