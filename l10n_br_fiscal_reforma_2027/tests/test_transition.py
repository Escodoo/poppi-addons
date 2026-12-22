from odoo.tests.common import TransactionCase
from odoo import fields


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
        self.partner = self.company.partner_id

        # Get a tax classification with IBS/CBS
        self.tc = self.env['l10n_br_fiscal.tax.classification'].search([('tax_ibs_id', '!=', False)], limit=1)
        
        # Create operation line with tax_classification_id
        self.fiscal_op = self.env['l10n_br_fiscal.operation'].search([], limit=1)
        self.op = self.env['l10n_br_fiscal.operation.line'].create({
            'name': 'Test Operation Line Reforma',
            'fiscal_operation_id': self.fiscal_op.id,
            'tax_classification_id': self.tc.id,
            'document_type_id': self.env['l10n_br_fiscal.document.type'].search([
                ('type', '=', 'icms'),
                ('electronic', '=', True)
            ], limit=1).id,
        })
        
        # Get or create product with NCM
        self.product = self.env['product.product'].search([('ncm_id', '!=', False)], limit=1)
        if not self.product:
            ncm = self.env['l10n_br_fiscal.ncm'].search([], limit=1)
            self.product = self.env['product.product'].create({
                'name': 'Test Product Reforma',
                'ncm_id': ncm.id if ncm else False,
            })
        
        # Create a fiscal document (invoice) for testing
        self.document_model = self.env['l10n_br_fiscal.document']
        self.document_type = self.env['l10n_br_fiscal.document.type'].search([
            ('type', '=', 'icms'),
            ('electronic', '=', True)
        ], limit=1)

    def _create_test_line(self, doc_date, force_disable=False):
        """Create a document and line for testing"""
        doc = self.document_model.create({
            'company_id': self.company.id,
            'partner_id': self.partner.id,
            'document_type_id': self.document_type.id,
            'document_serie_id': self.env['l10n_br_fiscal.document.serie'].search([
                ('company_id', '=', self.company.id),
                ('document_type_id', '=', self.document_type.id)
            ], limit=1).id,
            'document_date': doc_date,
            'fiscal_operation_id': self.fiscal_op.id,
        })

        line = self.env['l10n_br_fiscal.document.line'].create({
            'product_id': self.product.id,
            'quantity': 10,
            'price_unit': 100.0,
            'fiscal_operation_line_id': self.op.id,
            'fiscal_operation_id': self.fiscal_op.id,
            'cfop_id': self.op.cfop_internal_id.id,
            'document_id': doc.id,
            'ibscbs_force_disable': force_disable,
        })
        return line

    def test_2026_active_when_company_start_is_2026(self):
        """Test ibscbs_active = True in 2026 when company start_date is 2026"""
        original_start = self.company.ibscbs_start_date
        self.company.ibscbs_start_date = fields.Date.to_date('2026-01-01')
        
        try:
            line = self._create_test_line('2026-06-15')
            line._compute_amounts()
            
            print(f"2026 Test - ibscbs_active: {line.ibscbs_active} (expected: True)")
            
            # Should be active in 2026 when company start_date is 2026
            self.assertTrue(line.ibscbs_active)
        finally:
            self.company.ibscbs_start_date = original_start

    def test_2026_inactive_when_company_start_is_2027(self):
        """Test ibscbs_active = False in 2026 when company start_date is 2027 (default)"""
        line = self._create_test_line('2026-06-15')
        line._compute_amounts()
        
        print(f"2026 Default - ibscbs_active: {line.ibscbs_active} (expected: False)")
        
        # Should be inactive in 2026 with default company start_date (2027-01-01)
        self.assertFalse(line.ibscbs_active)

    def test_2027_active_with_default_company_start(self):
        """Test ibscbs_active = True in 2027 with default company start_date"""
        line = self._create_test_line('2027-02-01')
        line._compute_amounts()
        
        print(f"2027 Default - ibscbs_active: {line.ibscbs_active} (expected: True)")
        
        # Should be active in 2027 with default company start_date (2027-01-01)
        self.assertTrue(line.ibscbs_active)

    def test_operation_line_restricts_company_start(self):
        """Test operation line can RESTRICT company start date (not extend)
        
        Company allows 2026, but operation line restricts to 2026-07-01.
        Document in June 2026 should be inactive due to operation restriction.
        """
        # Company allows 2026
        original_start = self.company.ibscbs_start_date
        self.company.ibscbs_start_date = fields.Date.to_date('2026-01-01')
        
        # Operation line restricts to July 2026
        self.op.ibscbs_date_start = fields.Date.to_date('2026-07-01')
        
        try:
            # June 2026 - before operation line restriction
            line = self._create_test_line('2026-06-15')
            line._compute_amounts()
            
            print(f"Op Restrict June - ibscbs_active: {line.ibscbs_active} (expected: False)")
            
            # Should be inactive due to operation line restriction (before July)
            self.assertFalse(line.ibscbs_active)
            
            # July 2026 - after operation line restriction
            line2 = self._create_test_line('2026-07-15')
            line2._compute_amounts()
            
            print(f"Op Restrict July - ibscbs_active: {line2.ibscbs_active} (expected: True)")
            
            # Should be active (after operation line start)
            self.assertTrue(line2.ibscbs_active)
        finally:
            self.company.ibscbs_start_date = original_start
            self.op.ibscbs_date_start = False

    def test_force_disable_in_2027(self):
        """Test force_disable in 2027 disables IBS/CBS"""
        line = self._create_test_line('2027-02-01', force_disable=True)
        line._compute_amounts()
        
        print(f"Force Disable - ibscbs_active: {line.ibscbs_active} (expected: False)")
        
        self.assertFalse(line.ibscbs_active)

    def test_2026_active_when_company_start_is_2026(self):
        """Test ibscbs_active = True in 2026 when company start_date is 2026"""
        original_start = self.company.ibscbs_start_date
        self.company.ibscbs_start_date = fields.Date.to_date('2026-01-01')
        
        try:
            line = self._create_test_line('2026-06-15')
            line._compute_amounts()
            
            print(f"2026 Test - ibscbs_active: {line.ibscbs_active} (expected: True)")
            
            # Should be active in 2026 when company start_date is 2026
            self.assertTrue(line.ibscbs_active)
        finally:
            self.company.ibscbs_start_date = original_start

    def test_2026_inactive_when_company_start_is_2027(self):
        """Test ibscbs_active = False in 2026 when company start_date is 2027 (default)"""
        line = self._create_test_line('2026-06-15')
        line._compute_amounts()
        
        print(f"2026 Default - ibscbs_active: {line.ibscbs_active} (expected: False)")
        
        # Should be inactive in 2026 with default company start_date (2027-01-01)
        self.assertFalse(line.ibscbs_active)

    def test_2027_active_with_default_company_start(self):
        """Test ibscbs_active = True in 2027 with default company start_date"""
        line = self._create_test_line('2027-02-01')
        line._compute_amounts()
        
        print(f"2027 Default - ibscbs_active: {line.ibscbs_active} (expected: True)")
        
        # Should be active in 2027 with default company start_date (2027-01-01)
        self.assertTrue(line.ibscbs_active)

    def test_force_disable_in_2027(self):
        """Test force_disable in 2027 disables IBS/CBS"""
        line = self._create_test_line('2027-02-01', force_disable=True)
        line._compute_amounts()
        
        print(f"Force Disable - ibscbs_active: {line.ibscbs_active} (expected: False)")
        
        self.assertFalse(line.ibscbs_active)

    def test_tax_definitions_exist(self):
        """Verify tax definitions for 2026 and 2027+ exist"""
        # 2026 test definitions
        td_2026 = self.env['l10n_br_fiscal.tax.definition'].search([
            ('date_start', '=', fields.Date.to_date('2026-01-01')),
            ('date_end', '=', fields.Date.to_date('2026-12-31')),
        ])
        print(f"Tax definitions 2026: {len(td_2026)} (expected: 4)")
        self.assertEqual(len(td_2026), 4)
        
        # 2027+ full definitions
        td_2027 = self.env['l10n_br_fiscal.tax.definition'].search([
            ('date_start', '=', fields.Date.to_date('2027-01-01')),
        ])
        print(f"Tax definitions 2027+: {len(td_2027)} (expected: 5)")
        self.assertEqual(len(td_2027), 5)
        
        # PIS/COFINS end 2026 - only our module's 4 (base has more)
        td_pis_cofins_end = self.env['l10n_br_fiscal.tax.definition'].search([
            ('date_end', '=', fields.Date.to_date('2026-12-31')),
            ('tax_group_id.tax_domain', 'in', ['pis', 'cofins']),
        ])
        # Filter to only our module's definitions (tax_group from our module)
        our_pis_cofins = td_pis_cofins_end.filtered(
            lambda td: td.tax_group_id.name in ('PIS', 'COFINS') and td.create_uid == self.env.user
        )
        print(f"PIS/COFINS end 2026 (our module): {len(our_pis_cofins)} (expected: 4)")
        self.assertEqual(len(our_pis_cofins), 4)

    def test_reform_tax_groups_exist(self):
        """Verify reform tax groups exist"""
        ibs_reforma = self.env['l10n_br_fiscal.tax.group'].search([('name', '=', 'IBS (Reforma)')])
        cbs_reforma = self.env['l10n_br_fiscal.tax.group'].search([('name', '=', 'CBS (Reforma)')])
        is_reforma = self.env['l10n_br_fiscal.tax.group'].search([('name', '=', 'IS (Reforma)')])
        
        self.assertTrue(ibs_reforma, "IBS (Reforma) tax group should exist")
        self.assertEqual(ibs_reforma.tax_scope, 'state', "IBS scope should be 'state'")
        
        self.assertTrue(cbs_reforma, "CBS (Reforma) tax group should exist")
        self.assertEqual(cbs_reforma.tax_scope, 'federal', "CBS scope should be 'federal'")
        
        self.assertTrue(is_reforma, "IS (Reforma) tax group should exist")
        self.assertEqual(is_reforma.tax_scope, 'federal', "IS scope should be 'federal'")

    def test_reform_taxes_exist(self):
        """Verify 2027+ taxes exist"""
        taxes = self.env['l10n_br_fiscal.tax'].search([
            ('name', 'in', [
                'IBS UF 2027+ (1,2%)',
                'IBS Municipal 2027+ (1,2%)',
                'CBS 2027+ (8,8%)',
                'IS 2027+ (10%)',
            ])
        ])
        print(f"2027+ Taxes: {len(taxes)} (expected: 4)")
        self.assertEqual(len(taxes), 4)

    def _create_test_line(self, doc_date, force_disable=False):
        """Create a document and line for testing"""
        doc = self.document_model.create({
            'company_id': self.company.id,
            'partner_id': self.partner.id,
            'document_type_id': self.document_type.id,
            'document_serie_id': self.env['l10n_br_fiscal.document.serie'].search([
                ('company_id', '=', self.company.id),
                ('document_type_id', '=', self.document_type.id)
            ], limit=1).id,
            'document_date': doc_date,
            'fiscal_operation_id': self.fiscal_op.id,
        })

        line = self.env['l10n_br_fiscal.document.line'].create({
            'product_id': self.product.id,
            'quantity': 10,
            'price_unit': 100.0,
            'fiscal_operation_line_id': self.op.id,
            'fiscal_operation_id': self.fiscal_op.id,
            'cfop_id': self.op.cfop_internal_id.id,
            'document_id': doc.id,
            'ibscbs_force_disable': force_disable,
        })
        return line