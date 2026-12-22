# Guia de Migração: v1 (Bridge) → v2 (Integrado)

## Visão Geral

A versão 1 (`l10n_br_fiscal_reforma_2027` v14.0.1.x) criava modelos próprios:
- `l10n_br_fiscal.ibscbs.cst` (CSTs)
- `l10n_br_fiscal.ibscbs.cclasstrib` (Classificação tributária)
- Cálculo manual de IBS/CBS (`base * % / 100`)

A versão 2 (esta, v14.0.2.x) **usa o motor fiscal nativo**:
- Tax Groups, Taxes, CSTs, Tax Classifications, Tax Definitions do `l10n_br_fiscal`
- Cálculo via `_compute_ibs`, `_compute_cbs`, `_compute_is` (remove ICMS/PIS/COFINS da base)

## Passos de Migração

### 1. Backup Obrigatório
```bash
pg_dump -Fc -f backup_antes_migracao.dump seu_banco
```

### 2. Desinstalar Módulo Antigo
No Odoo:
1. Apps → Buscar "Reforma Tributária 2027 (IBS/CBS) - Bridge"
2. Desinstalar

Ou via CLI:
```bash
invoke uninstall -m l10n_br_fiscal_reforma_2027
```

### 3. Atualizar Código
```bash
cd odoo14
git pull origin feat/fiscal-reforma-ibs-cbs-integrado
# ou copiar a pasta l10n_br_fiscal_reforma_2027 atualizada
```

### 4. Instalar Módulo Novo
```bash
invoke install -m l10n_br_fiscal_reforma_2027
```

Isso vai:
- Carregar os novos dados (tax_group, tax, tax_definition)
- Executar o script de migração `14.0.2.0.0_migrate_cclasstrib_to_tax_classification.py`

### 5. Verificar Migração

**Operation Lines:**
```sql
SELECT id, name, tax_classification_id, ibscbs_cclasstrib_id
FROM l10n_br_fiscal_operation_line
WHERE ibscbs_cclasstrib_id IS NOT NULL;
```
Deve retornar 0 linhas (campo antigo removido) e `tax_classification_id` preenchido.

**Document Lines:**
```sql
SELECT id, tax_classification_id, ibscbs_cclasstrib_id
FROM l10n_br_fiscal_document_line
WHERE ibscbs_cclasstrib_id IS NOT NULL;
```
Deve retornar 0 linhas e `tax_classification_id` preenchido.

**Tax Classifications:**
```sql
SELECT code, name, tax_ibs_id, tax_cbs_id
FROM l10n_br_fiscal_tax_classification
WHERE code IN (SELECT code FROM l10n_br_fiscal_ibscbs_cclasstrib);
```
Deve mostrar as classificações migradas com `tax_ibs_id` e `tax_cbs_id` apontando para `tax_ibs_0_1` e `tax_cbs_0_9`.

### 6. Configurar Empresa

Acesse **Configurações > Empresas > [Sua Empresa] > Aba "Reforma Tributária 2027"**:
- `Início de Vigência IBS/CBS`: 2027-01-01 (ou data oficial)
- `Fim de Vigência PIS/COFINS`: 2026-12-31

### 7. Testar Emissão

1. Criar venda com data 2026-06-15 → Deve calcular IBS 0,1% + CBS 0,9% (teste)
2. Criar venda com data 2027-02-01 → Deve calcular IBS 1,2% + CBS 8,8% (cheio, placeholder)
3. Criar devolução 2027 de venda 2026 com `ibscbs_force_disable=True` → Sem IBS/CBS

### 8. Rollback (se necessário)

```bash
# Restaurar backup
pg_restore -d seu_banco backup_antes_migracao.dump

# Reinstalar módulo antigo
invoke install -m l10n_br_fiscal_reforma_2027_backup
```

## Mapeamento de Campos

| Campo Antigo (v1) | Campo Novo (v2) | Observação |
|-------------------|-----------------|------------|
| `ibscbs_cclasstrib_id` (op line) | `tax_classification_id` | Migração automática |
| `ibscbs_cclasstrib_id` (doc line) | `tax_classification_id` | Migração automática |
| `ibscbs_cst_id` | `ibs_cst_id` / `cbs_cst_id` | Via tax_classification |
| `ibs_uf_percent` | `ibs_percent` (tax) | Via tax_definition |
| `ibs_mun_percent` | `ibs_percent` (tax separada) | Tax definition separada |
| `cbs_percent` | `cbs_percent` (tax) | Via tax_definition |
| `ibscbs_base` | `ibs_base` + `cbs_base` | Computado pelo motor |
| `ibs_uf_value` | `ibs_value` (parcial) | Ver notas abaixo |
| `ibs_mun_value` | `ibs_value` (parcial) | Ver notas abaixo |
| `cbs_value` | `cbs_value` | Computado pelo motor |
| `ibscbs_active` | `ibscbs_active` | Mantido (compute simplificado) |
| `ibscbs_force_disable` | `ibscbs_force_disable` | Mantido |
| `ibscbs_date_start/end` | `ibscbs_date_start/end` | Mantido |

## Notas Importantes

### IBS UF + Municipal
Na v1: um campo `ibs_uf_percent` + `ibs_mun_percent`
Na v2: duas tax definitions separadas (uma para UF, uma para Mun) com CSTs diferentes se necessário

### Alíquotas 2027
São **placeholders** (1,2% IBS UF, 1,2% IBS Mun, 8,8% CBS). Atualize nas tax definitions quando a Lei Complementar definir as alíquotas oficiais.

### Crédito IBS/CBS
O motor base `l10n_br_fiscal` **não implementa crédito não-cumulativo para IBS/CBS** (diferente de ICMS). Isso será necessário em versão futura.

### Simples Nacional
Empresas no Simples Nacional têm regras diferentes de transição. Verifique a LC 193/2022 e configure tax definitions específicas se necessário.

## Suporte

Em caso de problemas:
1. Verifique logs do Odoo durante instalação/migração
2. Confira se `l10n_br_fiscal` está na versão compatível
3. Reporte issues no repositório Escodoo