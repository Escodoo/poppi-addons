from odoo import api, fields, models


class FiscalOperationLine(models.Model):
    _inherit = "l10n_br_fiscal.operation.line"

    ibscbs_date_start = fields.Date(
        string="Início Vigência IBS/CBS (Exceção)",
        help="Se preenchido, sobrescreve/restringe a data global da empresa para esta linha.",
    )
    ibscbs_date_end = fields.Date(
        string="Fim Vigência IBS/CBS (Exceção)",
        help="Último dia em que esta regra de IBS/CBS é válida para esta linha.",
    )