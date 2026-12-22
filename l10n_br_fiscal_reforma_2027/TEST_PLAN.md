# Roteiro de Testes - Reforma Tributária 2027 (IBS/CBS/IS)

**Módulo:** `l10n_br_fiscal_reforma_2027` v14.0.2.0.0  
**Data:** 2026-12-22  
**Ambiente:** Odoo 14 (odoo14) - Banco `devel`

---

## 1. Preparação do Ambiente

### 1.1 Pré-requisitos
- [ ] Odoo 14 rodando (`docker compose up -d odoo`)
- [ ] Módulo `l10n_br_fiscal` instalado
- [ ] Módulo `l10n_br_fiscal_reforma_2027` instalado
- [ ] Usuário administrador logado

### 1.2 Verificação de Instalação
```bash
# Verificar módulo instalado
docker compose exec -T odoo odoo -d devel --test-enable -i l10n_br_fiscal_reforma_2027 --stop-after-init
```
**Esperado:** 8 testes passando (0 falhas)

---

## 2. Configuração Inicial (Configurações > Empresas)

### 2.1 Acessar Configuração da Empresa
1. Vá em **Configurações > Empresas > [Sua Empresa]**
2. Clique na aba **"Reforma Tributária 2027"**

### 2.2 Verificar Campos Padrão
| Campo | Valor Padrão | Ação |
|-------|--------------|------|
| Início de Vigência IBS/CBS | 2027-01-01 | ✅ Verificar |
| Fim de Vigência PIS/COFINS | 2026-12-31 | ✅ Verificar |

### 2.3 Testar Alteração de Datas
| Cenário | Início IBS/CBS | Fim PIS/COFINS | Resultado Esperado |
|---------|----------------|----------------|-------------------|
| Padrão | 2027-01-01 | 2026-12-31 | ✅ Salva sem erro |
| Antecipado | 2026-01-01 | 2026-12-31 | ✅ Salva sem erro |
| Atrasado | 2027-03-01 | 2026-12-31 | ✅ Salva sem erro |

---

## 3. Cadastros Base (Fiscal > Configuração)

### 3.1 Verificar Tax Groups (Reforma)
**Menu:** Fiscal > Configuração > Grupos de Impostos

| Nome | Domínio | Escopo | Sequência |
|------|---------|--------|-----------|
| IBS (Reforma) | ibs | state | 80 |
| CBS (Reforma) | cbs | federal | 85 |
| IS (Reforma) | is | federal | 90 |

### 3.2 Verificar Taxes 2027+ (Reforma)
**Menu:** Fiscal > Configuração > Impostos (filtrar por "2027+")

| Nome | Grupo | Alíquota | Domínio |
|------|-------|----------|---------|
| IBS UF 2027+ (1,2%) | IBS (Reforma) | 1.2% | ibs |
| IBS Municipal 2027+ (1,2%) | IBS (Reforma) | 1.2% | ibs |
| CBS 2027+ (8,8%) | CBS (Reforma) | 8.8% | cbs |
| IS 2027+ (10%) | IS (Reforma) | 10% | is |

### 3.3 Verificar Tax Definitions 2026 (Teste)
**Menu:** Fiscal > Configuração > Definições de Impostos (filtrar data_inicio = 2026-01-01)

| Nome | Grupo | Imposto | Início | Fim |
|------|-------|---------|--------|-----|
| IBS UF 2026 - Geral | IBS | IBS 0,1% | 2026-01-01 | 2026-12-31 |
| IBS Municipal 2026 - Geral | IBS | IBS 0,1% | 2026-01-01 | 2026-12-31 |
| CBS 2026 - Geral | CBS | CBS 0,9% | 2026-01-01 | 2026-12-31 |
| IS 2026 - Cigarros | IS | IS 2027+ (10%) | 2026-01-01 | 2026-12-31 |

### 3.4 Verificar Tax Definitions 2027+ (Cheio)
**Menu:** Fiscal > Configuração > Definições de Impostos (filtrar data_inicio = 2027-01-01)

| Nome | Grupo | Imposto | Início | Fim |
|------|-------|---------|--------|-----|
| IBS UF 2027+ - Geral | IBS (Reforma) | IBS UF 2027+ (1,2%) | 2027-01-01 | - |
| IBS Municipal 2027+ - Geral | IBS (Reforma) | IBS Mun 2027+ (1,2%) | 2027-01-01 | - |
| CBS 2027+ - Geral | CBS (Reforma) | CBS 2027+ (8,8%) | 2027-01-01 | - |
| IS 2027+ - Cigarros | IS (Reforma) | IS 2027+ (10%) | 2027-01-01 | - |
| IS 2027+ - Bebidas | IS (Reforma) | IS 2027+ (10%) | 2027-01-01 | - |

### 3.5 Verificar Fim PIS/COFINS
**Menu:** Fiscal > Configuração > Definições de Impostos (filtrar data_fim = 2026-12-31)

| Nome | Grupo | Imposto | Início | Fim |
|------|-------|---------|--------|-----|
| PIS Saída - Fim 2026 | PIS | PIS 1,65% | - | 2026-12-31 |
| PIS Entrada - Fim 2026 | PIS | PIS 1,65% | - | 2026-12-31 |
| COFINS Saída - Fim 2026 | COFINS | COFINS 7,6% | - | 2026-12-31 |
| COFINS Entrada - Fim 2026 | COFINS | COFINS 7,6% | - | 2026-12-31 |

---

## 4. Linha de Operação Fiscal (Fiscal > Operações > Linhas)

### 4.1 Verificar Campos de Transição
1. Abra uma **Linha de Operação Fiscal** existente (ex: "Revenda")
2. Vá na aba **"Reforma Tributária (IBS/CBS)"**

| Campo | Tipo | Comportamento |
|-------|------|---------------|
| Início Vigência IBS/CBS (Exceção) | Date | Restringe data da empresa |
| Fim Vigência IBS/CBS (Exceção) | Date | Restringe data da empresa |
| Classificação Tributária | Many2one (readonly) | Vem da operation line |

### 4.2 Testar Exceção de Vigência
| Cenário | Empresa Início | Op Line Início | Data Doc | Resultado |
|---------|----------------|----------------|----------|-----------|
| Sem exceção | 2027-01-01 | - | 2026-06-15 | IBS/CBS = OFF |
| Sem exceção | 2027-01-01 | - | 2027-02-01 | IBS/CBS = ON |
| Com exceção | 2027-01-01 | 2026-07-01 | 2026-06-15 | IBS/CBS = OFF (restringe) |
| Com exceção | 2027-01-01 | 2026-07-01 | 2026-07-15 | IBS/CBS = ON |

---

## 5. Emissão de NF-e (Testes Funcionais)

### 5.1 Preparar Dados de Teste
- [ ] Produto com NCM configurado (ex: 8471.30.12 - Notebooks)
- [ ] Parceiro (cliente) com estado definido (ex: SP)
- [ ] Série de NF-e configurada
- [ ] Operação Fiscal "Revenda" selecionada

### 5.2 Cenário 1: Venda em 2026 (Teste - Alíquotas Reduzidas)
**Configuração:** Empresa com Início IBS/CBS = 2026-01-01

| Item | Valor |
|------|-------|
| Data Emissão | 15/06/2026 |
| Produto | Notebook (NCM 8471.30.12) |
| Quantidade | 1 |
| Valor Unitário | R$ 5.000,00 |
| Operação | Revenda (Saída) |

**Resultado Esperado na Linha da NF-e:**
| Imposto | Base | Alíquota | Valor |
|---------|------|----------|-------|
| IBS UF | ~R$ 5.000 | 0,05% | ~R$ 2,50 |
| IBS Mun | ~R$ 5.000 | 0,05% | ~R$ 2,50 |
| CBS | ~R$ 5.000 | 0,1% | ~R$ 5,00 |
| **Total IBS/CBS** | | | **~R$ 10,00** |
| PIS/COFINS | **DEVE ZERAR** | | R$ 0,00 |
| ICMS | Normal | | Normal |

**Verificar na aba "IBS / CBS / IS (Reforma 2027)":**
- [ ] IBS/CBS Ativo = ✅ True
- [ ] Ignorar IBS/CBS = ❌ False

### 5.3 Cenário 2: Venda em 2027 (Cheio - Alíquotas Normais)
**Configuração:** Empresa com Início IBS/CBS = 2027-01-01 (padrão)

| Item | Valor |
|------|-------|
| Data Emissão | 15/02/2027 |
| Produto | Notebook (NCM 8471.30.12) |
| Quantidade | 1 |
| Valor Unitário | R$ 5.000,00 |
| Operação | Revenda (Saída) |

**Resultado Esperado:**
| Imposto | Base | Alíquota | Valor |
|---------|------|----------|-------|
| IBS UF | ~R$ 5.000 | 1,2% | ~R$ 60,00 |
| IBS Mun | ~R$ 5.000 | 1,2% | ~R$ 60,00 |
| CBS | ~R$ 5.000 | 8,8% | ~R$ 440,00 |
| **Total IBS/CBS** | | | **~R$ 560,00** |
| PIS/COFINS | **DEVE ZERAR** | | R$ 0,00 |
| ICMS | Normal (ainda vigente) | | Normal |

### 5.4 Cenário 3: Venda em 2026 com Empresa Padrão (2027)
**Configuração:** Empresa com Início IBS/CBS = 2027-01-01 (padrão)

| Item | Valor |
|------|-------|
| Data Emissão | 15/06/2026 |

**Resultado Esperado:**
- [ ] IBS/CBS Ativo = ❌ False
- [ ] IBS/CBS Valores = R$ 0,00
- [ ] PIS/COFINS = Normal (calculados)
- [ ] ICMS = Normal

### 5.5 Cenário 4: Devolução em 2027 de Venda 2026 (Force Disable)
**Configuração:** Empresa padrão (2027-01-01)

| Item | Valor |
|------|-------|
| Data Emissão | 15/02/2027 |
| Tipo | Devolução de Venda (CFOP 1.202) |
| Fato Gerador | 15/06/2026 |

**Ação:** Marcar **"Ignorar IBS/CBS (Fato Gerador Anterior)"** = ✅ True

**Resultado Esperado:**
- [ ] IBS/CBS Ativo = ❌ False
- [ ] IBS/CBS Valores = R$ 0,00
- [ ] PIS/COFINS = Calculados (regra antiga)
- [ ] ICMS = Calculado (regra antiga)

### 5.6 Cenário 5: Exceção por Linha de Operação
**Configuração:** Empresa Início = 2026-01-01, Op Line "Revenda" com Início Exceção = 2026-07-01

| Data Doc | Resultado IBS/CBS |
|----------|-------------------|
| 15/06/2026 | OFF (antes da exceção) |
| 15/07/2026 | ON (após exceção) |

---

## 6. Validação XML NF-e (gTrib)

### 6.1 Exportar NF-e e Verificar XML
1. Emita NF-e nos cenários acima
2. Vá em **Fiscal > Documentos > [NF-e] > Ação > Exportar XML**
3. Validar estrutura gTrib:

```xml
<!-- Cenário 2027 (Cheio) -->
<gTrib>
    <trib>IBS</trib>
    <CST>000</CST>
    <cClassTrib>000001</cClassTrib>
    <vBC>5000.00</vBC>
    <pAliq>1.2000</pAliq>
    <vTrib>60.00</vTrib>
</gTrib>
<gTrib>
    <trib>CBS</trib>
    <CST>000</CST>
    <cClassTrib>000001</cClassTrib>
    <vBC>5000.00</vBC>
    <pAliq>8.8000</pAliq>
    <vTrib>440.00</vTrib>
</gTrib>
<gTrib>
    <trib>IS</trib>
    <CST>000</CST>
    <cClassTrib>000001</cClassTrib>
    <vBC>5000.00</vBC>
    <pAliq>10.0000</pAliq>
    <vTrib>500.00</vTrib>
</gTrib>
```

### 6.2 Validar no Validador SEFAZ
- [ ] XML passa validação schema NF-e 4.0
- [ ] gTrib IBS/CBS/IS presentes quando ativo
- [ ] gTrib AUSÊNCIA quando inativo (2026 padrão, force_disable)

---

## 7. SPED Fiscal (EFD) - Validação Opcional

### 7.1 Gerar SPED do Período
1. **Fiscal > Relatórios > SPED Fiscal**
2. Período: 01/2027 a 01/2027
3. Gerar arquivo TXT

### 7.2 Verificar Registros IBS/CBS/IS
| Registro | Descrição | Verificar |
|----------|-----------|-----------|
| Nova estrutura IBS | Base, Alíq UF, Alíq Mun, Valor UF, Valor Mun | Campos preenchidos |
| Nova estrutura CBS | Base, Alíquota, Valor | Campos preenchidos |
| Nova estrutura IS | Base, Alíquota, Valor | Para cigarros/bebidas |

---

## 8. Testes de Regressão (Garantir que Não Quebrou)

### 8.1 ICMS Normal
- [ ] Venda interestadual calcula DIFAL corretamente
- [ ] Venda com ST calcula base/valor corretos
- [ ] FCP calculado normalmente

### 8.2 IPI
- [ ] Produtos industrializados calculam IPI
- [ ] Alíquotas por NCM funcionam

### 8.3 PIS/COFINS (Regime Normal - 2026)
- [ ] Com empresa start=2026, venda 2026 calcula PIS/COFINS
- [ ] Com empresa start=2027, venda 2026 calcula PIS/COFINS

### 8.4 Simples Nacional
- [ ] Empresa SN não calcula IBS/CBS (ou alíquota zero)
- [ ] ICMS SN funciona normalmente

---

## 9. Checklist de Aprovação

| Item | Status | Observação |
|------|--------|------------|
| Módulo instala sem erro | ☐ | |
| 8 testes automatizados passam | ☐ | |
| Tax Groups IBS/CBS/IS criados | ☐ | |
| 4 Taxes 2027+ criadas | ☐ | |
| 4 Tax Defs 2026 criadas | ☐ | |
| 5 Tax Defs 2027+ criadas | ☐ | |
| 4 Tax Defs PIS/COFINS fim | ☐ | |
| Campos empresa funcionam | ☐ | |
| Campos operation line funcionam | ☐ | |
| Campo force_disable funciona | ☐ | |
| Cenário 2026 (teste) OK | ☐ | |
| Cenário 2027 (cheio) OK | ☐ | |
| Cenário 2026 padrão (off) OK | ☐ | |
| Cenário force_disable OK | ☐ | |
| Exceção operation line OK | ☐ | |
| NF-e XML gTrib válido | ☐ | |
| PIS/COFINS zeram em 2027+ | ☐ | |
| ICMS/IPI/PIS/COFINS 2026 OK | ☐ | |
| Regressão Simples Nacional OK | ☐ | |

---

## 10. Rollback (Se Necessário)

```bash
# 1. Backup banco
pg_dump -Fc -f backup_antes_reforma.dump devel

# 2. Desinstalar módulo novo
invoke uninstall -m l10n_br_fiscal_reforma_2027

# 3. Restaurar backup (se migrou v1→v2)
pg_restore -d devel backup_antes_reforma.dump

# 4. Reinstalar módulo antigo (v1 Bridge)
invoke install -m l10n_br_fiscal_reforma_2027_backup
```

---

## 11. Contatos e Suporte

| Função | Responsável |
|--------|-------------|
| Desenvolvimento | Dener William Gimenes (Escodoo) |
| Testes Funcionais | [Seu Nome] |
| Validação Fiscal | [Contador/Especialista] |
| Infraestrutura | [DevOps] |

---

**Versão do Roteiro:** 1.0  
**Data:** 2026-12-22  
**Módulo:** l10n_br_fiscal_reforma_2027 v14.0.2.0.0