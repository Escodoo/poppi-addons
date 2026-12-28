import base64

from lxml import etree

from odoo.tests.common import TransactionCase

NS = {"nfe": "http://www.portalfiscal.inf.br/nfe"}


class TestPisCofinsEnd(TransactionCase):
    """O PIS/COFINS deixa de ser calculado e exportado no início do IBS/CBS."""

    def setUp(self):
        super().setUp()
        self.nfe = self.env.ref("l10n_br_nfe.demo_nfe_same_state")
        self.company = self.nfe.company_id
        self.company.partner_id.tz = "America/Sao_Paulo"
        self.company.ibscbs_start_date = "2027-03-01"
        self.company.country_id.name = "Brasil"  # o schema exige o nome em português

    def _compute_taxes(self, document_date, force_disable=False):
        self.nfe.write({"document_key": False, "document_date": document_date})
        for line in self.nfe.fiscal_line_ids:
            line.ibscbs_force_disable = force_disable
            line._onchange_product_id_fiscal()
            line._onchange_fiscal_operation_id()
            line._onchange_fiscal_operation_line_id()
        self.nfe._compute_amount()
        return self.nfe.fiscal_line_ids

    def _export_xml(self):
        payment = {
            "nfe40_indPag": "0",
            "nfe40_tPag": "01",
            "nfe40_vPag": self.nfe.amount_financial_total,
        }
        self.nfe.nfe40_detPag = [(5, 0, 0), (0, 0, payment)]
        self.nfe.action_document_confirm()
        return etree.fromstring(base64.b64decode(self.nfe.send_file_id.datas))

    def test_company_pis_cofins_until_last_day(self):
        # 01/03 02:59:59 UTC = 28/02 23:59:59 em Brasília
        for line in self._compute_taxes("2027-03-01 02:59:59"):
            self.assertGreater(line.pis_value, 0)
            self.assertGreater(line.cofins_value, 0)

    def test_company_pis_cofins_ends_at_start(self):
        for line in self._compute_taxes("2027-03-01 03:00:00"):
            self.assertFalse(line.pis_tax_id)
            self.assertFalse(line.cofins_tax_id)
            self.assertEqual(line.pis_value + line.cofins_value, 0)
            self.assertGreater(line.icms_value, 0)

    def test_previous_taxable_event_keeps_pis_cofins(self):
        for line in self._compute_taxes("2027-03-15 15:00:00", force_disable=True):
            self.assertGreater(line.pis_value, 0)
            self.assertGreater(line.cofins_value, 0)

    def test_xml_without_pis_cofins_groups_after_start(self):
        self._compute_taxes("2027-03-15 15:00:00")
        xml = self._export_xml()
        self.assertFalse(xml.xpath("//nfe:imposto/nfe:PIS", namespaces=NS))
        self.assertFalse(xml.xpath("//nfe:imposto/nfe:COFINS", namespaces=NS))
        self.assertFalse(self.nfe.xml_error_message)

    def test_xml_with_pis_cofins_groups_before_start(self):
        lines = self._compute_taxes("2027-02-15 15:00:00")
        xml = self._export_xml()
        for tag in ("PIS", "COFINS"):
            groups = xml.xpath(f"//nfe:imposto/nfe:{tag}", namespaces=NS)
            self.assertEqual(len(groups), len(lines))
        self.assertFalse(self.nfe.xml_error_message)
