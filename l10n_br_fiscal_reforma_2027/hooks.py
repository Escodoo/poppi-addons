# Copyright 2024 - TODAY, Escodoo
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

from odoo import SUPERUSER_ID, api


def post_init_hook(cr, registry):
    """Post-install hook to ensure tax definitions are properly set up."""
    env = api.Environment(cr, SUPERUSER_ID, {})

    # Ensure companies have default dates for Reforma Tributária
    companies = env['res.company'].search([])
    for company in companies:
        if not company.ibscbs_start_date:
            company.ibscbs_start_date = '2027-01-01'
        if not company.pis_cofins_end_date:
            company.pis_cofins_end_date = '2026-12-31'