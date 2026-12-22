===========================================
Reforma Tributária 2027 (IBS/CBS/IS) - Integrado
===========================================

.. image:: https://img.shields.io/badge/license-AGPL--3-blue.svg
   :target: https://www.gnu.org/licenses/agpl-3.0.html
   :alt: License: AGPL-3

.. image:: https://img.shields.io/badge/Odoo-14.0-purple.svg
   :target: https://www.odoo.com
   :alt: Odoo 14.0

.. image:: https://github.com/Escodoo/poppi-addons/actions/workflows/test.yml/badge.svg?branch=14.0
   :target: https://github.com/Escodoo/poppi-addons/actions/workflows/test.yml?query=branch%3A14.0
   :alt: Build Status

Este módulo implementa a **Reforma Tributária Brasileira (IBS, CBS, IS)** totalmente integrada ao motor fiscal nativo do ``l10n_br_fiscal``, sem modelos duplicados.

Funcionalidades
===============

* **Motor Fiscal Integrado**: Usa ``tax_domain`` nativo (ibs, cbs, is) do ``l10n_br_fiscal``
* **Transição 2026/2027**: Alíquotas de teste (2026) e cheias (2027+) via Tax Definitions com datas de vigência
* **PIS/COFINS → CBS**: Desativação automática a partir de 2027
* **ICMS → IBS**: Preparado para substituição gradual (2029-2033)
* **Simples Nacional**: Campo ``simples_ibs_cbs_regime`` (DAS/Regime Regular) para ``tpRegimeIBSCBS`` na NF-e
* **Split IBS UF/Mun**: 2026=100% UF, 2027-2028=50/50, 2029+=dinâmico
* **vNF sem IBS/CBS**: Exclusão automática do vNF quando cobrados por fora (NT 2026.005)
* **cClassTrib Oficial**: Tabela IT 2025.002 v1.71 (173 códigos)

Instalação
==========

1. Certifique-se de ter o ``l10n_br_fiscal`` instalado
2. Instale este módulo: ``Reforma Tributária 2027 (IBS/CBS/IS) - Integrado``
3. Configure as datas na empresa (Configurações > Empresas > Aba "Reforma Tributária 2027")

Configuração
============

Empresa
-------

Acesse **Configurações > Empresas > [Sua Empresa] > Aba "Reforma Tributária 2027"**:

* **Início de Vigência IBS/CBS**: Data de ativação (padrão: 2027-01-01)
* **Fim de Vigência PIS/COFINS**: Data de desativação (padrão: 2026-12-31)
* **Regime IBS/CBS Simples**: ``das`` (padrão) ou ``regular``

Operação Fiscal
---------------

Na **Linha de Operação Fiscal** (Fiscal > Operações > Linhas), aba "Reforma Tributária":

* **Início Vigência IBS/CBS (Exceção)**: Restringe data da empresa
* **Fim Vigência IBS/CBS (Exceção)**: Restringe data da empresa

Documento Fiscal
----------------

Na **Linha do Documento Fiscal**, aba "IBS / CBS / IS (Reforma 2027)":

* **IBS/CBS Ativo**: Indica se IBS/CBS/IS está ativo para esta linha
* **Ignorar IBS/CBS (Fato Gerador Anterior)**: Desativa para devoluções de fatos geradores anteriores

Cenários de Teste
=================

1. **2026 - Teste**: Empresa start=2026 → IBS 0,05% + IBS Mun 0,05% + CBS 0,1%
2. **2027 - Cheio**: Empresa start=2027 → IBS 1,2% + IBS Mun 1,2% + CBS 8,8%
3. **2026 Padrão**: Empresa start=2027 → IBS/CBS OFF
3. **Force Disable**: Devolução 2027 de venda 2026 → IBS/CBS OFF
4. **Exceção Op Line**: Restringe vigência por operação específica

Estrutura de Dados
==================

* ``data/cclasstrib_oficial.csv`` - Tabela oficial IT 2025.002 v1.71 (173 códigos)
* ``data/tax_group_reforma.xml`` - 3 Tax Groups (IBS state, CBS federal, IS federal)
* ``data/tax_reforma.xml`` - 4 Taxes 2027+ (IBS UF, IBS Mun, CBS, IS)
* ``data/tax_definition_reforma_2026.xml`` - 4 regras 2026 (teste)
* ``data/tax_definition_reforma_2027.xml`` - 5 regras 2027+ (cheio)
* ``data/tax_definition_pis_cofins_end.xml`` - 4 regras fim PIS/COFINS

NF-e (Backport v14)
-------------------

O módulo inclui overrides para ``l10n_br_nfe`` v14:

* ``tpRegimeIBSCBS`` = 1 para Simples regime regular (NT 2026.005)
* Split IBS UF/Mun: 2026=100% UF, 2027-2028=50/50
* vNF sem IBS/CBS/IS quando cobrados por fora
* cAtivSN pela operação fiscal

Testes
======

.. code-block:: bash

    # Testes automatizados (8 passing)
    invoke test -m l10n_br_fiscal_reforma_2027

Migração v1 → v2
================

Se você usava a v1 (Bridge com modelos próprios ``ibscbs.cst``/``ibscbs.cclasstrib``):

1. Backup do banco
2. Desinstale v1
3. Instale v2 (este módulo)
4. Migração automática via script ``14.0.2.0.0_migrate_cclasstrib_to_tax_classification.py``

Licença
=======

AGPL-3 - Ver `LICENSE <../LICENSE>`_ no repositório principal.

Autores
=======

* Dener William Gimenes <dener@escodoo.com.br>
* Escodoo Team

Links
=====

* Repositório: https://github.com/Escodoo/poppi-addons
* Issues: https://github.com/Escodoo/poppi-addons/issues
* Documentação: https://github.com/Escodoo/poppi-addons/tree/14.0/l10n_br_fiscal_reforma_2027