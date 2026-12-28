from datetime import datetime, time, timedelta

import pytz

from odoo import fields, models

# Definições de imposto do módulo que começam na data de início do IBS/CBS.
START_AT_IBSCBS = (
    "tax_def_ibs_uf_2027_geral",
    "tax_def_ibs_mun_2027_geral",
    "tax_def_cbs_2027_geral",
    "tax_def_is_2027_cigarros",
    "tax_def_is_2027_bebidas",
)
# Definições que terminam no dia anterior: fase de teste de 2026 e PIS/COFINS.
END_BEFORE_IBSCBS = (
    "tax_def_ibs_uf_2026_geral",
    "tax_def_ibs_mun_2026_geral",
    "tax_def_cbs_2026_geral",
    "tax_def_is_2026_cigarros",
    "tax_def_pis_out_end_2026",
    "tax_def_pis_in_end_2026",
    "tax_def_cofins_out_end_2026",
    "tax_def_cofins_in_end_2026",
)


class ResCompany(models.Model):
    _inherit = "res.company"

    ibscbs_start_date = fields.Date(
        string="Início de Vigência IBS/CBS",
        default="2027-03-01",
        help=(
            "Dia em que o IBS/CBS entra em vigor e o PIS/COFINS deixa de valer. "
            "Ao alterar, as definições de imposto da reforma são ajustadas."
        ),
    )
    pis_cofins_block = fields.Boolean(
        string="Bloquear PIS/COFINS após o início do IBS/CBS",
        help=(
            "Impede confirmar documento fiscal com valor de PIS ou COFINS a partir "
            "da data de início do IBS/CBS, exceto nas linhas marcadas como fato "
            "gerador anterior."
        ),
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
        help=(
            "Regime IBS/CBS para NF-e (NT 2026.005). "
            "Valor 1 quando Simples no regime regular."
        ),
    )

    def _compute_nfe40_tpRegimeIBSCBS(self):
        for company in self:
            if (
                company.tax_framework in ("1", "2")
                and company.simples_ibs_cbs_regime == "regular"
            ):
                company.nfe40_tpRegimeIBSCBS = "1"
            else:
                company.nfe40_tpRegimeIBSCBS = False

    def write(self, vals):
        res = super().write(vals)
        if vals.get("ibscbs_start_date"):
            self[-1:]._sync_reforma_tax_definitions()
        return res

    def _ibscbs_start_datetime(self):
        """Início do IBS/CBS em UTC: meia-noite da data no fuso da empresa."""
        self.ensure_one()
        if not self.ibscbs_start_date:
            return False
        tz_name = self.partner_id.tz or self.env.user.tz or "America/Sao_Paulo"
        local = pytz.timezone(tz_name).localize(
            datetime.combine(self.ibscbs_start_date, time.min)
        )
        return local.astimezone(pytz.utc).replace(tzinfo=None)

    def _sync_reforma_tax_definitions(self):
        """Ajusta a vigência das definições da reforma à data de início."""
        # shortcut: as definições do módulo são globais; com várias empresas vale
        # a última data gravada. Separar por empresa quando forem ativadas nelas.
        start = self._ibscbs_start_datetime()
        if not start:
            return
        definition = self.env["l10n_br_fiscal.tax.definition"].sudo()
        starting = definition.browse()
        for xmlid in START_AT_IBSCBS:
            starting |= self.env.ref(f"l10n_br_fiscal_reforma_2027.{xmlid}")
        starting.write({"date_start": start})
        ending = definition.browse()
        for xmlid in END_BEFORE_IBSCBS:
            ending |= self.env.ref(f"l10n_br_fiscal_reforma_2027.{xmlid}")
        ending.write({"date_end": start - timedelta(seconds=1)})
