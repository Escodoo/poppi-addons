# Plano de Backport v14 - Reforma Tributária (Baseado em OCA v16/v18)

## Princípio: **Só no nosso módulo** (sem tocar base OCA via git-aggregator)

---

## ✅ FÁCIL - Só Dados/Campos no Nosso Módulo

| Item | Onde | Esforço | Como |
|------|------|---------|------|
| **cClassTrib Oficial IT 2025.002 v1.71** | `data/cclasstrib_oficial.csv` | 🟢 Baixo | Importar CSV oficial (173 códigos) via `noupdate=1` |
| **simples_ibs_cbs_regime** | `models/res_company.py` + view | 🟢 Baixo | Adicionar campo `Selection(das, regular)` no nosso módulo |
| **Campo cAtivSN na Operation Line** | `models/fiscal_operation_line.py` | 🟢 Baixo | Adicionar `cativ_sn_id` (Many2one) |

---

## 🟡 MÉDIO - Override Pontual via Nosso Módulo

### 1. tpRegimeIBSCBS na NF-e (PR #5962)
**Onde:** `l10n_br_nfe` (base) → **Override no nosso módulo**

**Arquivos a criar no nosso módulo:**
```
models/
  res_company.py          # Campo nfe40_tpRegimeIBSCBS (compute)
views/
  res_company_views.xml   # Adicionar campo na aba NF-e
```

**Lógica (baseada no OCA #5962):**
```python
# Em res_company.py do nosso módulo
nfe40_tpRegimeIBSCBS = fields.Char(
    string="tpRegimeIBSCBS",
    compute="_compute_nfe40_tpRegimeIBSCBS",
    help="Regime IBS/CBS para NF-e (NT 2026.005)",
)

def _compute_nfe40_tpRegimeIBSCBS(self):
    for company in self:
        if company.tax_framework in ('1', '2') and company.simples_ibs_cbs_regime == 'regular':
            company.nfe40_tpRegimeIBSCBS = '1'
        else:
            company.nfe40_tpRegimeIBSCBS = False
```

**No XML da NF-e (nfe.py/document.py):** Adicionar export do campo quando empresa Simples + regime regular.

---

### 2. Split IBS UF/Mun 2027-2028 (PR #5949)
**Onde:** `l10n_br_nfe` export em `document_line.py` → **Override no nosso módulo**

**Arquivo a criar:**
```
models/
  document_line.py        # Override _export_field para nfe40_IBSCBS
```

**Lógica (baseada no OCA #5949):**
```python
# No nosso document_line.py
def _export_field(self, xsd_field, class_obj, member_spec, export_value):
    if xsd_field.name == 'nfe40_IBSCBS':
        # Pegar ano da emissão (mesmo fuso do document_date)
        year = self.document_id.document_date.year if self.document_id.document_date else fields.Date.today().year
        
        if year <= 2026:
            # 2026: 100% UF (art. 343 LC 214/2025)
            p_ibs_uf = self.ibs_percent or 0.0
            v_ibs_uf = self.ibs_value or 0.0
            p_ibs_mun = 0.0
            v_ibs_mun = 0.0
        elif year in (2027, 2028):
            # 2027-2028: 50/50 (art. 344 LC 214/2025)
            total_ibs = self.ibs_value or 0.0
            v_ibs_mun = round(total_ibs / 2, 2)
            v_ibs_uf = total_ibs - v_ibs_mun
            p_ibs_uf = self.ibs_percent / 2 if self.ibs_percent else 0.0
            p_ibs_mun = p_ibs_uf
        else:
            # 2029+: virá do motor fiscal (RTC tables) - por enquanto 50/50
            total_ibs = self.ibs_value or 0.0
            v_ibs_mun = round(total_ibs / 2, 2)
            v_ibs_uf = total_ibs - v_ibs_mun
            p_ibs_uf = self.ibs_percent / 2 if self.ibs_percent else 0.0
            p_ibs_mun = p_ibs_uf
        
        # Build Tcibs com gIBSUF e gIBSMun preenchidos
        ...
```

---

### 3. vNF sem IBS/CBS (PR #5950)
**Onde:** `l10n_br_nfe` → **Override no nosso módulo**

**Arquivo a criar:**
```
models/
  document.py             # Override nfe40_vNF
```

**Lógica (baseada no OCA #5950):**
```python
# Em document.py do nosso módulo
nfe40_vNF = fields.Monetary(
    string="vNF",
    compute="_compute_nfe40_vNF",
    store=True,
)

@api.depends('amount_total', 'line_ids.ibs_value', 'line_ids.cbs_value')
def _compute_nfe40_vNF(self):
    for doc in self:
        # vNF = amount_total - IBS - CBS (quando cobrados por fora)
        ibs_total = sum(doc.line_ids.mapped('ibs_value'))
        cbs_total = sum(doc.line_ids.mapped('cbs_value'))
        is_total = sum(doc.line_ids.mapped('is_value'))
        doc.nfe40_vNF = doc.amount_total - ibs_total - cbs_total - is_total
```

---

### 4. cAtivSN na NF-e (PR #5961)
**Onde:** Operation Line + NF-e export → **Nosso módulo**

**Arquivos:**
```
models/
  fiscal_operation_line.py  # Campo cativ_sn_id
  document_line.py          # Export na NF-e
views/
  fiscal_operation_line_views.xml
```

---

## 🔴 DIFÍCIL - Precisa Fork Base OCA (Não recomendado pro v14)

| Item | Por que |
|------|---------|
| RTC Tables Engine (2029+) | Requer novo módulo `l10n_br_fiscal_rtc` + engine complexa |
| Split UF/Mun dinâmico 2029+ | Requer motor fiscal novo + tabelas RTC |
| Keep IBS/CBS on NF-e import | Requer mudança no `l10n_br_account_nfe` import wizard |

---

## 📋 Plano de Execução (Ordem Recomendada)

### Sprint 1 - Dados + Campos Básicos (1 dia)
```bash
# 1. Baixar cClassTrib oficial IT 2025.002 v1.71
# 2. Criar data/cclasstrib_oficial.csv (noupdate=1)
# 3. Adicionar simples_ibs_cbs_regime em res_company.py
# 4. Adicionar cativ_sn_id em fiscal_operation_line.py
# 5. Atualizar views
# 6. Testar instalação
```

### Sprint 2 - NF-e Overrides (2-3 dias)
```bash
# 1. Criar models/res_company.py com nfe40_tpRegimeIBSCBS
# 2. Criar models/document_line.py com split IBS UF/Mun
# 3. Criar models/document.py com nfe40_vNF sem IBS/CBS
# 4. Adicionar exports no nfe.py/document.py
# 5. Testar em homologação SEFAZ
```

### Sprint 3 - Testes + Homologação (1-2 dias)
```bash
# 1. Testes automatizados (expandir test_transition.py)
# 2. Emitir NF-e 2026, 2027, 2028 em homologação
# 3. Validar XML no validador SEFAZ
# 4. Verificar vNF, gIBSUF, gIBSMun, tpRegimeIBSCBS
```

---

## 📁 Estrutura de Arquivos no Nosso Módulo

```
l10n_br_fiscal_reforma_2027/
├── data/
│   ├── cclasstrib_oficial.csv          # NOVO: 173 códigos oficiais
│   ├── tax_group_reforma.xml
│   ├── tax_reforma.xml
│   ├── tax_definition_reforma_2026.xml
│   ├── tax_definition_reforma_2027.xml
│   └── tax_definition_pis_cofins_end.xml
├── models/
│   ├── __init__.py
│   ├── res_company.py                  # NOVO: simples_ibs_cbs_regime + nfe40_tpRegimeIBSCBS
│   ├── fiscal_operation_line.py        # ATUALIZADO: cativ_sn_id
│   ├── fiscal_document_line.py         # ATUALIZADO: sem ibscbs_cclasstrib_id
│   ├── document_line.py                # NOVO: Override _export_field (IBS split)
│   ├── document.py                     # NOVO: Override nfe40_vNF
│   └── res_company_nfe.py              # NOVO: Campos NF-e específicos
├── views/
│   ├── res_company_views.xml           # ATUALIZADO: aba Reforma + aba NF-e
│   ├── fiscal_operation_line_views.xml
│   ├── fiscal_document_line_views.xml
│   └── res_company_nfe_views.xml       # NOVO: Campos NF-e
├── tests/
│   ├── test_transition.py              # EXPANDIR: NF-e 2026/2027/2028
│   └── test_nfe_export.py              # NOVO: Testes XML gIBSUF/gIBSMun
├── migrations/
│   └── 14.0.2.0.0_migrate_cclasstrib_to_tax_classification.py
├── README.rst
├── MIGRATION.md
├── TEST_PLAN.md
├── OCAS_GAPS.md
├── BACKPORT_PLAN.md
└── __manifest__.py
```

---

## ⚠️ Pontos de Atenção

1. **Dependência nfelib**: v14 usa nfelib 2.x, OCA v16+ usa 3.x. Verificar se `Tcibs.GIbsuf`/`GIbsmun` existem no binding v14.

2. **Campo `simples_ibs_cbs_regime`**: Deve ser adicionado no `res_company` do **nosso módulo**, não no base. O base v14 não tem.

3. **Compatibilidade v14/v16**: O override usa `_inherit` então funciona em ambas versões.

4. **Teste em homologação**: Antes de produção, emitir NF-e 2026, 2027, 2028 em homologação e validar no validador SEFAZ.

---

## ✅ Checklist de Backport

- [ ] cClassTrib oficial importado
- [ ] simples_ibs_cbs_regime (das/regular) na empresa
- [ ] tpRegimeIBSCBS = 1 para Simples regime regular
- [ ] Split IBS UF/Mun 2026=100%UF, 2027-28=50/50
- [ ] vNF sem IBS/CBS/IS
- [ ] cAtivSN na operação fiscal
- [ ] Testes NF-e 2026/2027/2028 passando
- [ ] Homologação SEFAZ OK

---

**Próximo passo:** Começar Sprint 1 (dados + campos básicos). Quer que eu implemente?