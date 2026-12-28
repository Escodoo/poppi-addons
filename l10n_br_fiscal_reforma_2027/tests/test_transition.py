import logging
from datetime import date, datetime

from odoo import fields
from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase

_logger = logging.getLogger(__name__)


class TestReformaTransition(TransactionCase):
    """Tests for Reforma Tributária transition rules (2026/2027 dates, force_disable).

    Note: Full tax computation (IBS/CBS values) requires complete fiscal document
    processing with all parameters (NCM, CFOP, city_taxation_code, etc.) which is
    tested in l10n_br_fiscal base tests. These tests focus on the transition
    logic fields added by this module.
    """

    def setUp(self):
        super().setUp()
        self.company = self.env.company
        self.company.partner_id.tz = "America/Sao_Paulo"  # UTC-3
        self.company.ibscbs_start_date = date(2027, 3, 1)
        self.partner = self.company.partner_id

        # Get a tax classification with IBS/CBS
        self.tc = self.env["l10n_br_fiscal.tax.classification"].search(
            [("tax_ibs_id", "!=", False)], limit=1
        )

        # Create operation line with tax_classification_id
        self.fiscal_op = self.env["l10n_br_fiscal.operation"].search([], limit=1)
        self.op = self.env["l10n_br_fiscal.operation.line"].create(
            {
                "name": "Test Operation Line Reforma",
                "fiscal_operation_id": self.fiscal_op.id,
                "tax_classification_id": self.tc.id,
                "document_type_id": self.env["l10n_br_fiscal.document.type"]
                .search(
                    [
                        ("type", "=", "icms"),
                        ("electronic", "=", True),
                    ],
                    limit=1,
                )
                .id,
            }
        )

        # Get or create product with NCM
        self.product = self.env["product.product"].search(
            [("ncm_id", "!=", False)], limit=1
        )
        if not self.product:
            ncm = self.env["l10n_br_fiscal.ncm"].search([], limit=1)
            self.product = self.env["product.product"].create(
                {
                    "name": "Test Product Reforma",
                    "ncm_id": ncm.id if ncm else False,
                }
            )

        # Create a fiscal document (invoice) for testing
        self.document_model = self.env["l10n_br_fiscal.document"]
        self.document_type = self.env["l10n_br_fiscal.document.type"].search(
            [
                ("type", "=", "icms"),
                ("electronic", "=", True),
            ],
            limit=1,
        )

    def _ref(self, xmlid):
        return self.env.ref(f"l10n_br_fiscal_reforma_2027.{xmlid}")

    def _create_test_line(self, doc_date, force_disable=False):
        """Create a document and line for testing"""
        doc = self.document_model.create(
            {
                "company_id": self.company.id,
                "partner_id": self.partner.id,
                "document_type_id": self.document_type.id,
                "document_serie_id": self.env["l10n_br_fiscal.document.serie"]
                .search(
                    [
                        ("company_id", "=", self.company.id),
                        ("document_type_id", "=", self.document_type.id),
                    ],
                    limit=1,
                )
                .id,
                "document_date": doc_date,
                "fiscal_operation_id": self.fiscal_op.id,
            }
        )

        line = self.env["l10n_br_fiscal.document.line"].create(
            {
                "product_id": self.product.id,
                "quantity": 10,
                "price_unit": 100.0,
                "fiscal_operation_line_id": self.op.id,
                "fiscal_operation_id": self.fiscal_op.id,
                "cfop_id": self.op.cfop_internal_id.id,
                "document_id": doc.id,
                "ibscbs_force_disable": force_disable,
            }
        )
        return line

    def test_2026_active_when_company_start_is_2026(self):
        """Test ibscbs_active = True in 2026 when company start_date is 2026"""
        original_start = self.company.ibscbs_start_date
        self.company.ibscbs_start_date = fields.Date.to_date("2026-01-01")

        try:
            line = self._create_test_line("2026-06-15")
            line._compute_amounts()

            _logger.info(
                "2026 Test - ibscbs_active: %s (expected: True)", line.ibscbs_active
            )

            # Should be active in 2026 when company start_date is 2026
            self.assertTrue(line.ibscbs_active)
        finally:
            self.company.ibscbs_start_date = original_start

    def test_2026_inactive_when_company_start_is_2027(self):
        """Test ibscbs_active = False in 2026 when company start_date is 2027 (default)"""
        line = self._create_test_line("2026-06-15")
        line._compute_amounts()

        _logger.info(
            "2026 Default - ibscbs_active: %s (expected: False)", line.ibscbs_active
        )

        # Inactive in 2026: company start_date is 2027-03-01 (setUp)
        self.assertFalse(line.ibscbs_active)

    def test_active_from_default_start_date(self):
        """O IBS/CBS vale a partir da data padrão (01/03/2027), não antes."""
        default = self.env["res.company"].default_get(["ibscbs_start_date"])
        self.assertEqual(default["ibscbs_start_date"], date(2027, 3, 1))
        self.assertFalse(self._create_test_line("2027-02-28 12:00:00").ibscbs_active)
        self.assertTrue(self._create_test_line("2027-03-15").ibscbs_active)

    def test_start_is_midnight_in_company_timezone(self):
        """A virada é à meia-noite de Brasília (03:00 UTC), não à de UTC."""
        # 01/03 02:00 UTC = 28/02 23:00 em Brasília: ainda antes do início.
        self.assertFalse(self._create_test_line("2027-03-01 02:00:00").ibscbs_active)
        self.assertTrue(self._create_test_line("2027-03-01 03:00:00").ibscbs_active)

    def test_force_disable_uses_day_before_start(self):
        """Fato gerador anterior: a linha é calculada como antes do início."""
        line = self._create_test_line("2027-04-01", force_disable=True)
        self.assertFalse(line.ibscbs_active)
        last_instant = datetime(2027, 3, 1, 2, 59, 59)  # 28/02 23:59:59 em Brasília
        self.assertEqual(line._get_tax_reference_date(), last_instant)

    def test_change_start_date_moves_definitions(self):
        """Ao mudar a data de início, as definições da reforma acompanham."""
        self.company.ibscbs_start_date = date(2027, 6, 1)
        last_day = datetime(2027, 6, 1, 2, 59, 59)  # 31/05 23:59:59 em Brasília
        cbs_2027 = self._ref("tax_def_cbs_2027_geral")
        self.assertEqual(cbs_2027.date_start, datetime(2027, 6, 1, 3, 0))
        self.assertEqual(self._ref("tax_def_cbs_2026_geral").date_end, last_day)
        self.assertEqual(self._ref("tax_def_pis_out_end_2026").date_end, last_day)

    def test_map_tax_definition_respects_dates(self):
        """O mapeamento só devolve definições vigentes na data de referência."""
        cbs_2026 = self._ref("tax_def_cbs_2026_geral")
        cbs_2027 = self._ref("tax_def_cbs_2027_geral")
        kwargs = {
            "company": self.company,
            "partner": self.partner,
            "product": self.product,
            "city_taxation_code": self.env["l10n_br_fiscal.city.taxation.code"],
            "national_taxation_code": self.env["l10n_br_fiscal.national.taxation.code"],
            "service_type": self.env["l10n_br_fiscal.service.type"],
        }
        defs = cbs_2026 | cbs_2027
        for ref_date, expected in (
            (datetime(2027, 2, 15), cbs_2026),
            (datetime(2027, 3, 15), cbs_2027),
        ):
            mapped = defs.with_context(
                fiscal_reference_date=ref_date
            ).map_tax_definition(**kwargs)
            self.assertEqual(mapped, expected)

    def test_pis_cofins_block(self):
        """Com o bloqueio ligado, PIS/COFINS após o início impede a confirmação."""
        line = self._create_test_line("2027-04-01")
        line.pis_value = 10.0
        doc = line.document_id
        doc._check_pis_cofins_after_ibscbs()  # bloqueio desligado: passa
        self.company.pis_cofins_block = True
        with self.assertRaises(UserError):
            doc._check_pis_cofins_after_ibscbs()
        line.ibscbs_force_disable = True
        doc._check_pis_cofins_after_ibscbs()  # fato gerador anterior: passa

    def test_reform_taxes_use_base_groups(self):
        """Os impostos de 2027 usam os grupos do l10n_br_fiscal, sem paralelos."""
        for tax, group in (
            ("tax_ibs_uf_2027", "tax_group_ibs"),
            ("tax_ibs_mun_2027", "tax_group_ibs"),
            ("tax_cbs_2027", "tax_group_cbs"),
            ("tax_is_2027", "tax_group_is"),
        ):
            self.assertEqual(
                self._ref(tax).tax_group_id, self.env.ref(f"l10n_br_fiscal.{group}")
            )

    def test_reform_taxes_exist(self):
        """Verify 2027+ taxes exist"""
        taxes = self.env["l10n_br_fiscal.tax"].search(
            [
                (
                    "name",
                    "in",
                    [
                        "IBS UF 2027+ (1,2%)",
                        "IBS Municipal 2027+ (1,2%)",
                        "CBS 2027+ (8,8%)",
                        "IS 2027+ (10%)",
                    ],
                )
            ]
        )
        _logger.info("2027+ Taxes: %s (expected: 4)", len(taxes))
        self.assertEqual(len(taxes), 4)
