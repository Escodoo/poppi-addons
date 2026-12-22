# Copyright 2024 - TODAY, Escodoo
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

{
    "name": "Reforma Tributária 2027 (IBS/CBS/IS) - Integrado",
    "summary": "IBS, CBS e IS integrados ao motor fiscal nativo (tax_domain). Vigência 2026 (teste) e 2027+ (cheio) via Tax Definitions.",
    "version": "14.0.2.0.0",
    "category": "Localization",
    "license": "AGPL-3",
    "author": "Escodoo, Dener William Gimenes",
    "development_status": "Production/Stable",
    "website": "https://github.com/Escodoo/poppi-addons",
    "depends": [
        "l10n_br_fiscal",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/res_company_views.xml",
        "views/fiscal_operation_line_views.xml",
        "views/fiscal_document_line_views.xml",
        "data/tax_group_reforma.xml",
        "data/tax_reforma.xml",
        "data/tax_definition_reforma_2026.xml",
        "data/tax_definition_reforma_2027.xml",
        "data/tax_definition_pis_cofins_end.xml",
        "data/cclasstrib_oficial.csv",
    ],
    "demo": [],
    "installable": True,
    "application": False,
    "post_init_hook": "post_init_hook",
}