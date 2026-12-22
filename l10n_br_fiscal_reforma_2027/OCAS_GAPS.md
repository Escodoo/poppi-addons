# Gaps Identificados vs OCA (PRs Merged)

Baseado na análise dos PRs do OCA/l10n-brazil (série 16.0/18.0) relacionados à Reforma Tributária (IBS/CBS), estes são os gaps que nosso módulo v14.0.2.0.0 precisa cobrir:

---

## 1. ✅ JÁ IMPLEMENTADO (Nosso módulo)

| Item | Status | Detalhes |
|------|--------|----------|
| Tax Groups IBS/CBS/IS | ✅ | `tax_group_reforma.xml` - 3 grupos criados |
| Taxes 2027+ (placeholders) | ✅ | `tax_reforma.xml` - IBS UF, IBS Mun, CBS, IS |
| Tax Definitions 2026 (teste) | ✅ | `tax_definition_reforma_2026.xml` - 4 defs |
| Tax Definitions 2027+ (cheio) | ✅ | `tax_definition_reforma_2027.xml` - 5 defs |
| PIS/COFINS fim 2026 | ✅ | `tax_definition_pis_cofins_end.xml` - 4 defs |
| Campos empresa (ibscbs_start_date, pis_cofins_end_date) | ✅ | `res_company.py` |
| Campos operation line (ibscbs_date_start/end) | ✅ | `fiscal_operation_line.py` |
| Campos document line (ibscbs_force_disable, ibscbs_active) | ✅ | `fiscal_document_line.py` |
| Views usando campos base (tax_classification_id, ibs_*, cbs_*) | ✅ | Views atualizadas |
| Migração v1→v2 | ✅ | Script + docs |
| Testes automatizados (8 passing) | ✅ | `test_transition.py` |

---

## 2. ❌ FALTANDO - Crítico (OCA já tem merged)

### 2.1 Tabela cClassTrib Oficial (PR #5942 - Merged 18.0)
**OCA tem:** Tabela oficial IT 2025.002 v1.71 (173 códigos) com:
- Nomes/descrições corretos (incl. "amostras grátis" em 410003, 410026)
- Tipo de alíquota: "Sem alíquota" (400001, 830001), "Uniforme setorial" (620001-620006)
- Data de início: dIniVig (2026-01-01) da tabela oficial
- 200021 (BP-e TM) e 200050 (BP-e TA) ligados ao modelo 63

**Nosso gap:** Usamos códigos placeholder (000001, 200001, 400001, 410001). **Precisamos importar a tabela oficial.**

### 2.2 Regime IBS/CBS Simples Nacional (PR #5927 - Merged 16.0)
**OCA tem:** Campo `simples_ibs_cbs_regime` em `res.company`:
- `simples_ibs_cbs_regime` = Selection: `das` (padrão) | `regular`
- Usado para `tpRegimeIBSCBS` na NF-e (NT 2026.005)
- Valor 1 = Simples no regime regular

**Nosso gap:** Não temos o campo na empresa.

### 2.3 Split IBS UF/Municipal na NF-e (PR #5949 - Draft 16.0)
**OCA tem:** Split na exportação NF-e baseado no ano de emissão:
- 2026: 100% IBS estadual (0.1%)
- 2027-2028: 50% UF (0.05%) + 50% Mun (0.05%)
- 2029+: Vem do motor fiscal (cada UF/mun fixa sua alíquota)
- Feito no `l10n_br_nfe` na exportação XML (gIBSUF/gIBSMun)

**Nosso gap:** Nosso `l10n_br_nfe` (v14) exporta tudo como IBS estadual.

### 2.4 tpRegimeIBSCBS na NF-e Simples (PR #5962 - Merged 16.0)
**OCA tem:** Tag `tpRegimeIBSCBS` = 1 quando:
- Empresa Simples (CRT 1 ou 2) + `simples_ibs_cbs_regime = regular`
- Tag opcional (0-1), valor 1 = regime regular

**Nosso gap:** Não exportamos `tpRegimeIBSCBS` no `l10n_br_nfe` v14.

### 2.5 vNF sem IBS/CBS fora do preço (PR #5950 - Merged 16.0)
**OCA tem:** vNF não inclui IBS/CBS quando cobrados por fora do preço (NT 2026.005)

---

## 3. ⚠️ FALTANDO - Importante (OCA 18.0/19.0)

### 3.1 cAtivSN do Simples pela Operação Fiscal (PR #5961 - Merged 16.0)
- Campo `cAtivSN` na NF-e vindo da operação fiscal

### 3.2 Indicador CFOP para contribuinte só IBS/CBS (PR #5944 - 18.0)
- Indicador CFOP para empresas que só têm IBS/CBS

### 3.3 RTC Tables Engine (PR #5707 - 18.0)
- Motor de tabelas para alíquotas UF/Mun a partir de 2029
- Substitui split fixo 50/50

### 3.3 Keep IBS/CBS on NF-e Import (PR #6022/6023 - Merged 18.0/19.0)
- Manter IBS/CBS ao importar NF-e

---

## 4. 📋 Plano de Ação Priorizado

### P0 - Crítico (Antes de produção)
| # | Item | Esforço | Onde |
|---|------|---------|------|
| 1 | Importar tabela cClassTrib oficial IT 2025.002 v1.71 | Médio | `data/cclasstrib_oficial.xml` |
| 2 | Adicionar `simples_ibs_cbs_regime` em `res.company` | Baixo | `models/res_company.py` + view |
| 3 | Exportar `tpRegimeIBSCBS` no `l10n_br_nfe` | Médio | `l10n_br_nfe` (v14) |
| 4 | Split IBS UF/Mun na NF-e (2027-2028) | Alto | `l10n_br_nfe` (v14) |

### P1 - Importante
| # | Item | Esforço | Onde |
|---|------|---------|------|
| 5 | `cAtivSN` pela operação fiscal | Baixo | `l10n_br_nfe` + operation line |
| 6 | Keep IBS/CBS on NF-e import | Médio | `l10n_br_account_nfe` |
| 7 | `cAtivSN` pela operação fiscal | Baixo | `l10n_br_nfe` |

### P2 - Futuro (2029+)
| # | Item | Esforço | Onde |
|---|------|---------|------|
| 8 | RTC Tables Engine (alíquotas UF/Mun 2029+) | Alto | Novo módulo `l10n_br_fiscal_rtc` |
| 9 | Split UF/Mun dinâmico (não mais 50/50) | Alto | `l10n_br_fiscal` + `l10n_br_nfe` |

---

## 5. 🔧 Como Obter Dados Oficiais

### cClassTrib IT 2025.002 v1.71
- Fonte: Portal NF-e > Tabelas > Classificação Tributária
- Arquivo: CSV/XLSX com 173 códigos
- Campos: código (6 dígitos), descrição, tipo alíquota, dIniVig, modelo NF-e

### Simples Nacional Regime
- Campo: `simples_ibs_cbs_regime` (Selection: `das`, `regular`)
- Default: `das` (apuração dentro do DAS)
- Usado para: `tpRegimeIBSCBS` = 1 na NF-e

---

## 6. 📝 Próximos Passos Imediatos

```bash
# 1. Baixar tabela cClassTrib oficial
# 2. Criar data/cclasstrib_oficial.csv (ou XML)
# 3. Adicionar campo simples_ibs_cbs_regime em res_company
# 4. Atualizar l10n_br_nfe v14 para:
#    - tpRegimeIBSCBS
#    - Split IBS UF/Mun (2027-2028)
# 5. Testar em homologação SEFAZ
```

---

**Última atualização:** 2026-12-22  
**Base:** OCA/l10n-brazil PRs #5942, #5927, #5949, #5962, #5950, #5961, #5962, #6022, #6023