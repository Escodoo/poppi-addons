# Copyright 2024 - TODAY, Escodoo
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

from odoo import SUPERUSER_ID, api


def post_init_hook(cr, registry):
    """Alinha a vigência das definições da reforma à data de início da empresa."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    env.company._sync_reforma_tax_definitions()
