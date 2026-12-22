# Copyright 2025 Escodoo
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

"""Migração de ibscbs.cclasstrib para tax_classification.

Este script migra dados do modelo antigo (ibscbs.cclasstrib) para o modelo
base tax_classification, configurando tax_ibs_id e tax_cbs_id apropriados.
"""

from odoo import api, SUPERUSER_ID


def migrate(cr, version):
    """Migra cclasstrib para tax_classification."""
    env = api.Environment(cr, SUPERUSER_ID, {})

    # Buscar modelos
    CClasstrib = env["l10n_br_fiscal.ibscbs.cclasstrib"]
    TaxClassification = env["l10n_br_fiscal.tax.classification"]
    OperationLine = env["l10n_br_fiscal.operation.line"]
    DocumentLine = env["l10n_br_fiscal.document.line"]

    # 1. Para cada cclasstrib, criar/atualizar tax_classification
    cclastribs = CClasstrib.search([])
    cr.execute("SELECT COUNT(*) FROM l10n_br_fiscal_ibscbs_cclasstrib")
    count = cr.fetchone()[0]
    print(f"Encontrados {count} registros cclasstrib para migrar")

    for ccl in cclastribs:
        # Buscar tax_classification existente pelo código
        tax_class = TaxClassification.search([("code", "=", ccl.code)], limit=1)

        if not tax_class:
            # Criar nova tax_classification
            tax_class = TaxClassification.create({
                "code": ccl.code,
                "name": ccl.name,
                "description": ccl.name,
                "regular_taxation": True,
                "rate_type": "2",  # percent
            })
            print(f"Criada tax_classification {tax_class.code} - {tax_class.name}")
        else:
            print(f"Tax classification {tax_class.code} já existe")

        # Configurar tax_ibs_id e tax_cbs_id baseado no CST
        # Usar as taxas base 2026 (tax_ibs_0_1, tax_cbs_0_9)
        # As tax_definitions farão a transição para 2027+
        try:
            tax_ibs_01 = env.ref("l10n_br_fiscal.tax_ibs_0_1", raise_if_not_found=False)
            tax_cbs_09 = env.ref("l10n_br_fiscal.tax_cbs_0_9", raise_if_not_found=False)

            if tax_ibs_01 and tax_cbs_09:
                tax_class.write({
                    "tax_ibs_id": tax_ibs_01.id,
                    "tax_cbs_id": tax_cbs_09.id,
                })
                print(f"  -> tax_ibs_id={tax_ibs_01.name}, tax_cbs_id={tax_cbs_09.name}")
        except Exception as e:
            print(f"  -> Erro ao configurar taxes: {e}")

    # 2. Migrar operation lines
    op_lines = OperationLine.search([("ibscbs_cclasstrib_id", "!=", False)])
    cr.execute("SELECT COUNT(*) FROM l10n_br_fiscal_operation_line WHERE ibscbs_cclasstrib_id IS NOT NULL")
    count = cr.fetchone()[0]
    print(f"\nMigrando {count} operation lines...")

    for op_line in op_lines:
        ccl = op_line.ibscbs_cclasstrib_id
        tax_class = TaxClassification.search([("code", "=", ccl.code)], limit=1)
        if tax_class:
            op_line.write({"tax_classification_id": tax_class.id})
            print(f"  Operation line {op_line.id}: tax_classification_id = {tax_class.code}")

    # 3. Migrar document lines
    doc_lines = DocumentLine.search([("ibscbs_cclasstrib_id", "!=", False)])
    cr.execute("SELECT COUNT(*) FROM l10n_br_fiscal_document_line WHERE ibscbs_cclasstrib_id IS NOT NULL")
    count = cr.fetchone()[0]
    print(f"\nMigrando {count} document lines...")

    for doc_line in doc_lines:
        ccl = doc_line.ibscbs_cclasstrib_id
        tax_class = TaxClassification.search([("code", "=", ccl.code)], limit=1)
        if tax_class:
            doc_line.write({"tax_classification_id": tax_class.id})
            print(f"  Document line {doc_line.id}: tax_classification_id = {tax_class.code}")

    print("\nMigração concluída!")
    print("Nota: Os modelos ibscbs.cst e ibscbs.cclasstrib foram removidos.")
    print("Execute a desinstalação do módulo antigo se ainda estiver instalado.")