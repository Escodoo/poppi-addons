# Copyright 2024 - TODAY, Escodoo
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

{
    "name": "Reforma Tributária 2027 (IBS/CBS)",
    "summary": "Virada do PIS/COFINS para IBS/CBS por data configurável",
    "version": "14.0.1.0.0",
    "category": "Localization",
    "license": "AGPL-3",
    "author": "Escodoo, Dener William Gimenes",
    "development_status": "Beta",
    "website": "https://github.com/Escodoo/poppi-addons",
    "depends": [
        "l10n_br_nfe",
        "l10n_br_sale_stock",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/res_company_views.xml",
        "views/fiscal_document_line_views.xml",
        "data/tax_reforma.xml",
        "data/tax_definition_reforma_2026.xml",
        "data/tax_definition_reforma_2027.xml",
        "data/tax_definition_pis_cofins_end.xml",
    ],
    "installable": True,
    "application": False,
    "post_init_hook": "post_init_hook",
}
