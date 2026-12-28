Faz a virada do PIS/COFINS para o IBS/CBS em uma data configurável por empresa,
usando o motor fiscal do ``l10n_br_fiscal``.

* **Vigência por data**: as definições de imposto respeitam a data de início e de
  fim, comparadas com a data do documento.
* **Fim do PIS/COFINS**: a partir da data de início, deixam de ser calculados,
  venham da empresa, da operação, do CFOP ou do perfil do parceiro.
* **NF-e**: sem PIS/COFINS, os grupos ``PIS`` e ``COFINS`` não são gerados no XML.
* **Pedido ou entrega de antes da virada, faturado depois**: ao gerar a fatura,
  PIS, COFINS, CBS e IBS são refeitos com as regras vigentes. Os outros impostos
  ficam como estavam.
* **Fato gerador anterior**: opção na linha do documento fiscal que mantém o
  cálculo de antes da virada.
* **Bloqueio opcional**: impede confirmar documento com valor de PIS/COFINS a
  partir da data de início.
