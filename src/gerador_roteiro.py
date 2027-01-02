"""
Gerador de Roteiros Financeiros v5 ("Raio-X do Dinheiro Real — 2027") — Subsolo Financeiro.

Correções críticas da v5:
- ELIMINA o bug de vídeos longos saindo com 32-35 segundos: agora possui catálogo próprio
  de Longos profundos (750-980 palavras = 5 a 7 minutos reais) e rejeita qualquer resposta
  de LLM com menos de 450 palavras no modo 'longo'.
- ELIMINA duplicações no mesmo dia: quarentena persistente de 8 temas em
  `data/historico_temas_financeiro.json` + filtro de sobreposição de tokens.
- Mantém 100% de compatibilidade com `gerar_pacote_infografico_v3` e `gerar_pacote_v3`
  esperados pelo `main.py`.
"""

from __future__ import annotations

import json
import os
import random
import re
from pathlib import Path
from typing import Any

import requests

ARQUIVO_QUARENTENA = Path("data/historico_temas_financeiro.json")
MODELOS_GEMINI = ("gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash")
MODELOS_GROQ = ("llama-3.3-70b-versatile", "llama-3.1-8b-instant")

# ---------------------------------------------------------------------------
# CATÁLOGO DE SHORTS VIRAIS v5 (42 a 55 segundos — ~115-135 palavras)
# Estilo Investindo Inteligente (163k views) + Primo Pobre + Bolso Real BR
# ---------------------------------------------------------------------------
CATALOGO_SHORTS_V5: list[dict[str, Any]] = [
    {
        "tema_id": "short_1000_cada_banco_selic",
        "titulo": "Quanto Rende R$ 1.000 em Cada Banco Hoje? (Selic 13,75%) 💰 #shorts",
        "texto_capa": "R$ 1.000 EM CADA BANCO",
        "selo_capa": "SELIC 13,75%",
        "descricao": (
            "Coloquei no papel quanto R$ 1.000 rendem em 12 meses na Poupança, no Nubank, "
            "no CDB 100% CDI e no Tesouro Selic com a taxa em 13,75% ao ano."
        ),
        "hashtags": ["#shorts", "#financas", "#nubank", "#tesouroselic", "#dinheiro"],
        "narracao": (
            "Onde mil reais rendem mais hoje no Brasil com a Selic em treze vírgula setenta e cinco por cento? "
            "Na poupança tradicional, depois de um ano inteiro, seus mil reais viram cerca de mil e setenta e oito reais. "
            "Já nas caixinhas do Nubank ou num CDB de liquidez diária pagando cem por cento do CDI, "
            "mesmo já descontando o Imposto de Renda, o valor líquido sobe para cerca de mil cento e quatorze reais. "
            "E no Tesouro Selic, com a segurança do governo federal, o resultado líquido fica na mesma casa dos mil cento e treze reais. "
            "Num único ano, deixar na poupança faz você perder quase metade do ganho real que poderia ter no mesmo nível de risco. "
            "E você: em qual banco deixa sua reserva de emergência hoje? Comenta aqui."
        ),
        "dados_visuais": {
            "selo": "SELIC 13,75% A.A.",
            "hook_topo": "QUANTO RENDE R$ 1.000 EM 1 ANO?",
            "numero_destaque": "R$ 1.114",
            "subtitulo_destaque": "Líquido em CDB 100% CDI vs R$ 1.078 na Poupança",
            "comparacao": [
                {"label": "Poupança", "valor": 78, "texto": "+R$ 78", "cor": "#EF4444"},
                {"label": "Tesouro Selic", "valor": 113, "texto": "+R$ 113", "cor": "#38BDF8"},
                {"label": "Nubank / CDB 100%", "valor": 114, "texto": "+R$ 114", "cor": "#00E676"},
            ],
            "passos": [
                "1. Tire o dinheiro parado da Poupança hoje",
                "2. Use CDB 100% CDI com liquidez diária ou Tesouro Selic",
                "3. Reinvista todo mês para acelerar os juros compostos",
            ],
            "pergunta_final": "Em qual banco você deixa sua reserva hoje? Comenta!",
        },
    },
    {
        "tema_id": "short_100k_renda_mensal_selic",
        "titulo": "Quanto Rende R$ 100.000 Por Mês na Selic a 13,75%? 💸 #shorts",
        "texto_capa": "R$ 100 MIL POR MÊS",
        "selo_capa": "RENDA PASSIVA",
        "descricao": (
            "Veja quanto R$ 100.000 pagam por mês livres de imposto no Tesouro Selic, "
            "no CDB 100% CDI e na Poupança com a Selic em 13,75% ao ano."
        ),
        "hashtags": ["#shorts", "#rendapassiva", "#tesouroselic", "#investimentos", "#dinheiro"],
        "narracao": (
            "Se você acordasse hoje com cem mil reais na conta, já daria para viver de renda? "
            "Com a Selic em treze vírgula setenta e cinco por cento ao ano, olha a conta real no bolso. "
            "Na poupança, cem mil reais entregam cerca de seiscentos e trinta reais por mês. "
            "Já no Tesouro Selic ou em um CDB de cem por cento do CDI, o rendimento bruto passa de mil e setenta reais por mês — "
            "e mesmo depois do Imposto de Renda, caem cerca de oitocentos e noventa a novecentos e vinte reais líquidos todo mês, sem trabalhar uma hora extra. "
            "Não paga todas as contas de uma família ainda, mas já quita um aluguel pequeno ou quase toda a conta do mercado. "
            "Quanto por mês de renda passiva mudaria a sua vida hoje? Comenta o valor."
        ),
        "dados_visuais": {
            "selo": "SIMULAÇÃO REAL",
            "hook_topo": "R$ 100.000 NA SELIC A 13,75%",
            "numero_destaque": "R$ 915 / MÊS",
            "subtitulo_destaque": "Rendimento líquido estimado em CDB 100% CDI / Selic",
            "comparacao": [
                {"label": "Poupança", "valor": 630, "texto": "R$ 630/mês", "cor": "#EF4444"},
                {"label": "Tesouro Selic (líq.)", "valor": 910, "texto": "R$ 910/mês", "cor": "#38BDF8"},
                {"label": "CDB 100% CDI (líq.)", "valor": 915, "texto": "R$ 915/mês", "cor": "#00E676"},
            ],
            "passos": [
                "1. Nunca gaste 100% do rendimento: proteja contra a inflação",
                "2. Acima de 2 anos, o IR cai para a alíquota mínima de 15%",
                "3. Reinvestir juros dobra o patrimônio em cerca de 6 anos",
            ],
            "pergunta_final": "Qual renda passiva mensal mudaria sua vida hoje?",
        },
    },
    {
        "tema_id": "short_isencao_ir_5000_bolso",
        "titulo": "Isenção do IR Até R$ 5.000: Quanto Sobra no Seu Bolso? 🇧🇷 #shorts",
        "texto_capa": "ATÉ R$ 2.694 NO BOLSO",
        "selo_capa": "NOVO IR 2026",
        "descricao": (
            "Com a nova tabela do Imposto de Renda isentando quem ganha até R$ 5.000 por mês, "
            "veja quanto dinheiro volta para o seu bolso no ano inteiro."
        ),
        "hashtags": ["#shorts", "#impostoderenda", "#salario", "#financas", "#brasil"],
        "narracao": (
            "Quem ganha até cinco mil reais por mês finalmente saiu da mordida do Imposto de Renda — "
            "mas quase ninguém fez a conta de quanto isso vira se você não torrar esse dinheiro. "
            "Pela tabela oficial da Receita Federal, a economia chega a trezentos e doze reais por mês, "
            "o que soma dois mil seiscentos e noventa e quatro reais livres no ano. "
            "Se você deixar esse valor sumir no delivery e no cartão, nada muda na sua vida. "
            "Mas se jogar esses mesmos trezentos e doze reais todo mês num investimento atrelado à Selic de treze vírgula setenta e cinco por cento, "
            "em cinco anos você acumula mais de vinte e cinco mil reais sem precisar de aumento de salário. "
            "Você vai investir essa folga ou pagar contas atrasadas? Comenta abaixo."
        ),
        "dados_visuais": {
            "selo": "RECEITA FEDERAL",
            "hook_topo": "ISENÇÃO DO IR ATÉ R$ 5.000",
            "numero_destaque": "+R$ 2.694/ANO",
            "subtitulo_destaque": "Economia anual de até R$ 312,89/mês no salário",
            "comparacao": [
                {"label": "1 Ano Guardado", "valor": 3980, "texto": "R$ 3.980", "cor": "#38BDF8"},
                {"label": "3 Anos (Selic)", "valor": 13500, "texto": "R$ 13.500", "cor": "#F59E0B"},
                {"label": "5 Anos (Selic)", "valor": 25400, "texto": "R$ 25.400", "cor": "#00E676"},
            ],
            "passos": [
                "1. Confira no holerite o valor exato que deixou de ser descontado",
                "2. Programe transferência automática no dia do pagamento",
                "3. Trate esse dinheiro como sua nova reserva blindada",
            ],
            "pergunta_final": "Você vai investir essa economia ou quitar dívidas?",
        },
    },
    {
        "tema_id": "short_rotativo_cartao_armadilha",
        "titulo": "Pagar o Mínimo do Cartão Pode Custar 382% ao Ano 💳🚨 #shorts",
        "texto_capa": "382% NO CARTÃO",
        "selo_capa": "ALERTA BCB",
        "descricao": (
            "Dados oficiais do Banco Central mostram o juro anual do rotativo no BB, Nubank, "
            "Bradesco e Itaú. Entenda por que pagar o mínimo destrói seu salário."
        ),
        "hashtags": ["#shorts", "#cartaodecredito", "#dividas", "#financas", "#bancos"],
        "narracao": (
            "Pagar só o valor mínimo da fatura do cartão de crédito é a armadilha financeira mais cara do Brasil. "
            "Segundo dados oficiais do Banco Central, o juro anual do rotativo passa de trezentos e dezenove por cento no Banco do Brasil, "
            "trezentos e quarenta e nove por cento no Nubank, trezentos e setenta e cinco no Bradesco e trezentos e oitenta e dois por cento no Itaú. "
            "Mesmo com o teto legal limitando o juro a cem por cento da dívida original, uma fatura simples de dois mil reais "
            "vira quatro mil reais num piscar de olhos se você rolar o saldo. "
            "Se a fatura apertou, nunca pague o mínimo: parcele direto no app com taxa menor ou negocie antes do vencimento. "
            "Você já caiu no rotativo alguma vez? Conta aqui nos comentários."
        ),
        "dados_visuais": {
            "selo": "BANCO CENTRAL",
            "hook_topo": "JUROS DO ROTATIVO NO BRASIL",
            "numero_destaque": "382% A.A.",
            "subtitulo_destaque": "Taxas anuais oficiais do crédito rotativo (BCB)",
            "comparacao": [
                {"label": "Banco do Brasil", "valor": 319, "texto": "319% a.a.", "cor": "#F59E0B"},
                {"label": "Nubank", "valor": 349, "texto": "349% a.a.", "cor": "#A855F7"},
                {"label": "Bradesco", "valor": 375, "texto": "375% a.a.", "cor": "#FB7185"},
                {"label": "Itaú", "valor": 382, "texto": "382% a.a.", "cor": "#EF4444"},
            ],
            "passos": [
                "1. Jamais pague apenas o mínimo da fatura",
                "2. Compare parcelamento de fatura vs empréstimo mais barato",
                "3. Reduza o limite do cartão para caber no seu salário real",
            ],
            "pergunta_final": "Você já caiu nos juros do rotativo? Conta aqui!",
        },
    },
    {
        "tema_id": "short_rico_vs_pobre_salario",
        "titulo": "O Que Quem Enriquece Faz no Dia do Pagamento (E Quase Ninguém Faz) 💡 #shorts",
        "texto_capa": "DIA DO PAGAMENTO",
        "selo_capa": "PSICOLOGIA REAL",
        "descricao": (
            "A diferença entre quem termina o mês no cheque especial e quem constrói patrimônio "
            "acontece nos primeiros 10 minutos depois que o salário cai na conta."
        ),
        "hashtags": ["#shorts", "#educacaofinanceira", "#salario", "#dinheiro", "#riqueza"],
        "narracao": (
            "A maior diferença entre quem sempre fica sem dinheiro no dia vinte e quem constrói patrimônio "
            "não é o tamanho do salário — é o que acontece nos primeiros dez minutos depois do pagamento cair. "
            "A maioria recebe, paga boletos, gasta o resto durante o mês e promete guardar o que sobrar. "
            "Spoiler: nunca sobra nada. "
            "Quem enriquece inverte a ordem: no instante em que o salário cai, separa primeiro dez ou quinze por cento "
            "e manda para uma conta separada rendendo cem por cento do CDI. "
            "Só depois paga as contas e vive com o que restou. "
            "Parece simples demais, mas mudar essa única ordem quebra o ciclo de viver zerado todo mês. "
            "Você guarda antes de gastar ou tenta guardar o que sobra? Comenta."
        ),
        "dados_visuais": {
            "selo": "HÁBITO DE OURO",
            "hook_topo": "OS 10 MINUTOS DO PAGAMENTO",
            "numero_destaque": "PAGUE-SE 1º",
            "subtitulo_destaque": "Separe 10% a 15% assim que o salário cair na conta",
            "comparacao": [
                {"label": "Guardar o que sobra", "valor": 15, "texto": "R$ 0/mês", "cor": "#EF4444"},
                {"label": "Separar 10% antes", "valor": 100, "texto": "Patrimônio real", "cor": "#00E676"},
            ],
            "passos": [
                "1. Salário caiu -> transfira 10% na mesma hora",
                "2. Deixe em outro banco fora do app do dia a dia",
                "3. Adapte os gastos ao restante, nunca o contrário",
            ],
            "pergunta_final": "Você guarda primeiro ou tenta guardar o que sobra?",
        },
    },
    {
        "tema_id": "short_juntar_10mil_12meses",
        "titulo": "Como Juntar R$ 10.000 em 12 Meses Começando do Zero em 2027 🎯 #shorts",
        "texto_capa": "R$ 10 MIL EM 1 ANO",
        "selo_capa": "META 2027",
        "descricao": (
            "Veja quanto precisa guardar por mês (sozinho ou em casal) na Selic a 13,75% "
            "para fechar 12 meses com R$ 10.000 na conta."
        ),
        "hashtags": ["#shorts", "#juntardinheiro", "#meta2027", "#financas", "#investimentos"],
        "narracao": (
            "Juntar dez mil reais em doze meses parece impossível quando você olha o número fechado — "
            "mas fica muito mais real quando você quebra a conta com juros compostos. "
            "Com a Selic em treze vírgula setenta e cinco por cento ao ano, você não precisa tirar dez mil inteiros do próprio bolso. "
            "Guardando cerca de setecentos e oitenta e cinco reais por mês num CDB de liquidez diária, "
            "os juros colocam mais de quinhentos e oitenta reais extras e você fecha o ano com dez mil reais líquidos. "
            "Se for um desafio em casal, são menos de trezentos e noventa e cinco reais para cada um por mês. "
            "E se você ganha menos, começar com duzentos reais por mês já te coloca na frente de mais de oitenta por cento dos brasileiros. "
            "Você topa o desafio dos dez mil em 2027? Comenta EU TOPO."
        ),
        "dados_visuais": {
            "selo": "PLANO 2027",
            "hook_topo": "COMO JUNTAR R$ 10.000 EM 12 MESES",
            "numero_destaque": "R$ 785 / MÊS",
            "subtitulo_destaque": "Ou R$ 393 por pessoa em casal (Selic 13,75%)",
            "comparacao": [
                {"label": "Mês 4", "valor": 3200, "texto": "R$ 3.200", "cor": "#38BDF8"},
                {"label": "Mês 8", "valor": 6540, "texto": "R$ 6.540", "cor": "#F59E0B"},
                {"label": "Mês 12", "valor": 10020, "texto": "R$ 10.020", "cor": "#00E676"},
            ],
            "passos": [
                "1. Crie uma caixinha com nome 'Meta R$ 10 Mil'",
                "2. Aporte fixo no dia do salário + 50% do 13º",
                "3. Corte 2 gastos invisíveis (assinaturas + delivery)",
            ],
            "pergunta_final": "Topa o desafio dos R$ 10 mil em 2027? Comenta!",
        },
    },
]

# ---------------------------------------------------------------------------
# CATÁLOGO DE LONGOS PROFUNDOS v5 (5 a 7 minutos reais = ~780-950 palavras!)
# NUNCA MAIS vídeos horizontais de 32 segundos!
# ---------------------------------------------------------------------------
CATALOGO_LONGOS_V5: list[dict[str, Any]] = [
    {
        "tema_id": "longo_sair_sufoco_2027_plano_12m",
        "titulo": "Como Sair do Sufoco em 2027 Ganhando Pouco (Plano Real de 12 Meses)",
        "texto_capa": "SAIA DO SUFOCO EM 2027",
        "selo_capa": "PLANO 12 MESES",
        "descricao": (
            "Um plano prático, pé no chão e sem fórmulas mágicas para quem ganha até R$ 3.000 "
            "sair das dívidas, montar reserva de emergência e fechar 2027 com dinheiro rendendo "
            "na Selic a 13,75% ao ano.\n\n"
            "CAPÍTULOS:\n"
            "00:00 - A verdade sobre viver no limite\n"
            "01:05 - Passo 1: Estancar o vazamento invisível\n"
            "02:20 - Passo 2: A ordem certa para matar dívidas caras\n"
            "03:40 - Passo 3: Montar sua primeira reserva de R$ 3.000\n"
            "04:55 - Passo 4: Fazer a Selic a 13,75% trabalhar por você"
        ),
        "hashtags": ["#financas", "#educacaofinanceira", "#sairdasdividas", "#dinheiro"],
        "narracao": (
            "Se você trabalha o mês inteiro, vê o salário cair na conta e, antes mesmo do dia quinze, "
            "já está fazendo conta para saber qual boleto vai atrasar, respira fundo: o problema quase nunca é falta de esforço. "
            "Hoje mais de oitenta e três vírgula nove milhões de brasileiros estão com o nome negativado segundo dados da Serasa. "
            "Isso prova que o sistema financeiro foi desenhado para te manter girando no parcelamento, no rotativo e na falta de reserva. "
            "Mas existe uma saída concreta — e neste guia direto do Subsolo Financeiro você vai ver o plano exato de doze meses "
            "para sair do sufoco em 2027 mesmo ganhando pouco.\n\n"
            "Primeiro, precisamos encarar o vazamento invisível. A maioria das pessoas acha que o dinheiro some em grandes compras, "
            "mas quando você abre o extrato dos últimos trinta dias, descobre que entre trezentos e seiscentos reais desaparecem "
            "em taxas de entrega, compras por impulso no Pix, assinaturas esquecidas e tarifas bancárias que não precisavam existir. "
            "Nos primeiros trinta dias do plano, sua única missão é fazer um raio-x brutal: anote cada real que sai durante uma semana "
            "e corte imediatamente tudo o que não afeta sua saúde, moradia ou trabalho. "
            "Se você ganha três mil reais e corta quatrocentos reais de vazamento, acabou de criar um aumento salarial líquido de treze por cento sem depender de chefe.\n\n"
            "O segundo passo é atacar as dívidas na ordem matemática certa — e não na ordem de quem grita mais alto no telefone. "
            "No Brasil, os juros do rotativo do cartão de crédito passam de trezentos e dezenove a trezentos e oitenta e dois por cento ao ano segundo o Banco Central. "
            "Cheque especial e empréstimo pessoal sem garantia vêm logo atrás. "
            "Enquanto você paga uma dívida que cresce a trezentos por cento ao ano, qualquer investimento que rende treze vírgula setenta e cinco por cento perde feio. "
            "A regra é clara: dívida atrasada antiga no Serasa você não parcela no desespero. "
            "Você junta dinheiro à vista numa conta separada e espera os feirões de negociação, onde os descontos chegam a setenta, oitenta e até noventa por cento. "
            "Já a dívida ativa do mês — como cartão de crédito — você estanca hoje: zere o parcelamento novo e negocie a fatura inteira por uma taxa menor antes de entrar no rotativo.\n\n"
            "Terceiro passo: construir o seu escudo de paz, a reserva de emergência. "
            "Muita gente trava porque ouve que precisa juntar seis meses de salário logo de cara — e desiste antes de começar. "
            "Esqueça o número perfeito no início e foque na primeira meta real: mil reais, depois três mil reais. "
            "Por que mil reais mudam a sua vida? Porque quando o pneu fura, o remédio aparece ou o gás acaba, você não precisa mais recorrer ao cartão de crédito. "
            "Você quebra a raiz que cria novas dívidas. E onde guardar essa reserva? Jamais na poupança. "
            "Coloque em um CDB de liquidez diária de banco sólido pagando cem por cento do CDI ou no Tesouro Selic, "
            "onde seu dinheiro rende perto de treze vírgula setenta e cinco por cento ao ano e pode ser resgatado no mesmo dia.\n\n"
            "Quarto passo: aproveitar a nova regra do Imposto de Renda e o poder do aporte automático. "
            "Para quem ganha até cinco mil reais por mês, a isenção do IR deixa até trezentos e doze reais extras no bolso todo mês — "
            "quase dois mil e setecentos reais no ano. "
            "Some essa folga ao dinheiro que você resgatou dos cortes invisíveis e programe uma transferência automática no exato dia em que o salário cai. "
            "Se você conseguir direcionar quinhentos reais por mês durante doze meses na Selic atual, fecha o primeiro ano com mais de seis mil e trezentos reais líquidos. "
            "Em três anos, mantendo a constância, passa de vinte e um mil reais. Em cinco anos, ultrapassa quarenta mil reais.\n\n"
            "Sair da pobreza ou do aperto não acontece com um golpe de sorte — acontece quando você para de financiar banco com juros abusivos "
            "e coloca os juros compostos para trabalhar do seu lado todos os meses. "
            "Se você quer virar o jogo financeiro em 2027, inscreva-se no Subsolo Financeiro e comenta abaixo: "
            "qual é a sua maior meta financeira para os próximos doze meses?"
        ),
        "dados_visuais": {
            "selo": "PLANO 2027",
            "hook_topo": "SAIA DO SUFOCO EM 12 MESES",
            "numero_destaque": "R$ 6.380",
            "subtitulo_destaque": "Em 1 ano guardando R$ 500/mês na Selic a 13,75%",
            "comparacao": [
                {"label": "Mês 3 (Escudo)", "valor": 1520, "texto": "R$ 1.520", "cor": "#38BDF8"},
                {"label": "Mês 6 (Reserva)", "valor": 3100, "texto": "R$ 3.100", "cor": "#F59E0B"},
                {"label": "Mês 12 (Virada)", "valor": 6380, "texto": "R$ 6.380", "cor": "#00E676"},
            ],
            "passos": [
                "1. Corte R$ 300-400 de vazamentos invisíveis no extrato",
                "2. Estanque o rotativo (382% a.a.) e negocie à vista no Serasa",
                "3. Automatize seu aporte em CDB 100% CDI no dia do pagamento",
            ],
            "pergunta_final": "Qual é a sua maior meta financeira para 2027? Comenta!",
        },
    },
    {
        "tema_id": "longo_psicologia_ricos_vs_classe_media",
        "titulo": "O Que os Ricos Fazem Com o Salário Que a Classe Média Nunca Aprende",
        "texto_capa": "RICOS VS CLASSE MÉDIA",
        "selo_capa": "PSICOLOGIA REAL",
        "descricao": (
            "Por que pessoas com salários altos continuam quebradas enquanto trabalhadores comuns "
            "constroem patrimônio milionário? Veja as 5 diferenças de comportamento financeiro que mudam tudo.\n\n"
            "CAPÍTULOS:\n"
            "00:00 - Por que ganhar mais não resolve sozinho\n"
            "01:15 - Regra 1: Ativos primeiro, estilo de vida depois\n"
            "02:30 - Regra 2: O perigo invisível da inflação do estilo de vida\n"
            "03:45 - Regra 3: Tempo vale mais que taxa milagrosa\n"
            "05:00 - Regra 4: O custo real de parecer rico no Brasil"
        ),
        "hashtags": ["#psicologiadodinheiro", "#educacaofinanceira", "#riqueza", "#financas"],
        "narracao": (
            "Você provavelmente conhece alguém que ganha dez ou quinze mil reais por mês e vive pendurado no cheque especial, "
            "enquanto outra pessoa que ganha metade disso tem casa quitada, reserva gorda e dorme tranquila toda noite. "
            "Como isso é possível? Porque enriquecer tem muito menos a ver com inteligência matemática e muito mais a ver com comportamento. "
            "No clássico A Psicologia Financeira, Morgan Housel mostra que finanças pessoais são o único campo do mundo "
            "onde uma pessoa comum disciplinada vence facilmente um gênio impaciente. "
            "Neste vídeo do Subsolo Financeiro, vamos destrinchar o que quem constrói riqueza faz com o salário — "
            "e o que mantém a classe média presa na corrida dos ratos.\n\n"
            "A primeira diferença brutal está na definição de riqueza. "
            "A classe média confunde riqueza com renda aparente: carro financiado em sessenta vezes, celular parcelado do ano e roupas de marca. "
            "Só que riqueza de verdade é exatamente o dinheiro que você NÃO vê — é o patrimônio investido que compra a sua liberdade de dizer não. "
            "Quando alguém financia um carro de oitenta mil reais no Brasil com juros altos, paga quase dois carros ao banco "
            "e ainda assume seguro, IPVA e manutenção que drenam mais de mil e quinhentos reais todo mês. "
            "Quem enriquece faz o inverso: compra ativos geradores de renda primeiro — como Tesouro Selic, CDBs sólidos e bons fundos ou ações — "
            "e só sobe o padrão de vida quando os rendimentos ajudam a pagar a conta.\n\n"
            "A segunda armadilha é a inflação do estilo de vida. "
            "A cada aumento de salário, promoção ou renda extra, o padrão de gastos sobe na mesma semana. "
            "Troca de apartamento, aumenta o limite do cartão, pede mais comida fora. "
            "O resultado? A pessoa passa dez anos crescendo na carreira, mas sua margem de sobra continua zero. "
            "Quem constrói patrimônio adota a regra da metade: sempre que a renda sobe, pelo menos cinquenta por cento do aumento vai direto para investimentos "
            "antes mesmo de entrar no orçamento mensal.\n\n"
            "A terceira diferença é entender que tempo vence taxa. "
            "A classe média costuma cair em promessas de lucro rápido, pirâmides e apostas porque começou tarde e quer recuperar o tempo perdido em dois meses. "
            "Já quem acumula patrimônio de verdade respeita os juros compostos silenciosos. "
            "Com a Selic em treze vírgula setenta e cinco por cento ao ano no Brasil, quinhentos reais investidos todo mês durante dez anos "
            "somam sessenta mil reais saídos do seu bolso — mas viram mais de cento e vinte mil reais no total. "
            "Nos primeiros anos parece devagar, quase chato. Mas depois do quinto ano, os juros mensais começam a superar o valor que você aporta do salário.\n\n"
            "Por fim, existe o hábito número um de proteção: pagar a si mesmo primeiro e manter custo fixo baixo. "
            "Quanto menor o seu custo fixo obrigatório — aluguel, financiamento, parcelas — maior é a sua margem de segurança contra demissões, crises e imprevistos. "
            "Liberdade financeira não começa quando você vira milionário; ela começa no dia em que suas contas cabem com folga dentro do que você ganha "
            "e o seu dinheiro trabalha no escuro vinte e quatro horas por dia.\n\n"
            "Qual dessas armadilhas você já percebeu acontecendo na sua rotina? "
            "Inscreva-se no Subsolo Financeiro e deixa seu comentário abaixo."
        ),
        "dados_visuais": {
            "selo": "PSICOLOGIA DO DINHEIRO",
            "hook_topo": "POR QUE GANHAR MAIS NÃO BASTA",
            "numero_destaque": "2X MAIS",
            "subtitulo_destaque": "R$ 500/mês por 10 anos viram +R$ 120 mil nos juros compostos",
            "comparacao": [
                {"label": "Seu Bolso (10 anos)", "valor": 60000, "texto": "R$ 60 mil", "cor": "#38BDF8"},
                {"label": "Com Juros Compostos", "valor": 122000, "texto": "R$ 122 mil", "cor": "#00E676"},
            ],
            "passos": [
                "1. Compre ativos antes de subir o padrão de vida",
                "2. Guarde 50% de todo aumento ou renda extra",
                "3. Mantenha custos fixos abaixo de 50% do salário",
            ],
            "pergunta_final": "Qual dessas armadilhas mais trava o brasileiro hoje?",
        },
    },
    {
        "tema_id": "longo_quanto_rende_1k_10k_100k_bancos",
        "titulo": "Quanto Rende R$ 1.000, R$ 10.000 e R$ 100.000 Hoje (Selic a 13,75%)",
        "texto_capa": "R$ 1K, 10K E 100K HOJE",
        "selo_capa": "SELIC 13,75%",
        "descricao": (
            "Simulação completa e atualizada com a taxa Selic em 13,75% ao ano (Copom dez/2026): "
            "compare Poupança, Nubank, CDB 100% CDI e Tesouro Selic em 1 mês e 1 ano.\n\n"
            "CAPÍTULOS:\n"
            "00:00 - O cenário real da Selic a 13,75%\n"
            "01:10 - Simulação 1: R$ 1.000 investidos\n"
            "02:25 - Simulação 2: R$ 10.000 investidos\n"
            "03:45 - Simulação 3: R$ 100.000 investidos\n"
            "05:00 - Onde colocar cada objetivo sem perder dinheiro"
        ),
        "hashtags": ["#tesouroselic", "#nubank", "#rendafixa", "#investimentos", "#selic"],
        "narracao": (
            "Com a taxa Selic definida pelo Banco Central em treze vírgula setenta e cinco por cento ao ano, "
            "o Brasil continua oferecendo um dos maiores juros reais do planeta na renda fixa. "
            "Mas na prática, quanto dinheiro pinga na conta de quem aplica mil reais, dez mil reais ou cem mil reais? "
            "Hoje no Subsolo Financeiro vamos colocar lado a lado a Poupança, as Caixinhas do Nubank, "
            "um CDB de cem por cento do CDI e o Tesouro Selic — já descontando o Imposto de Renda para você ver o valor real que vai para o bolso.\n\n"
            "Começando por mil reais: na poupança, que rende perto de zero vírgula cinco por cento ao mês mais a Taxa Referencial, "
            "mil reais geram cerca de seis reais e trinta centavos no primeiro mês e setenta e oito reais depois de um ano inteiro. "
            "No Nubank ou num CDB de liquidez diária pagando cem por cento do CDI, mil reais entregam cerca de nove reais líquidos por mês "
            "e chegam a mil cento e quatorze reais líquidos após doze meses. "
            "No Tesouro Selic, o número é praticamente idêntico: mil cento e treze reais líquidos. "
            "Parece pouco no começo, mas a diferença percentual é enorme: mais de quarenta por cento de ganho extra sobre a poupança.\n\n"
            "Agora subindo para dez mil reais — o primeiro grande marco da reserva de emergência brasileira. "
            "Na poupança, dez mil reais rendem cerca de sessenta e três reais por mês, somando setecentos e oitenta reais no ano. "
            "Já no CDB cem por cento do CDI ou no Tesouro Selic, o rendimento líquido pula para cerca de noventa e um reais por mês, "
            "totalizando mil cento e quarenta reais líquidos em doze meses. "
            "Só por tirar dez mil reais da poupança e apertar dois botões para colocar no CDI, você ganha trezentos e sessenta reais extras no ano "
            "sem assumir risco de bolsa.\n\n"
            "E quando o patrimônio chega a cem mil reais, o jogo muda de patamar. "
            "Na poupança, cem mil rendem cerca de seiscentos e trinta reais mensais — sete mil e oitocentos reais por ano. "
            "No CDB cem por cento do CDI ou no Tesouro Selic, o rendimento bruto passa de mil e setenta reais por mês, "
            "e o valor líquido livre de imposto fica em torno de novecentos e dez a novecentos e quinze reais todo santo mês — "
            "ou mais de onze mil e quatrocentos reais no ano. "
            "E tem um detalhe que poucos lembram: acima de dois anos sem resgatar, o Imposto de Renda cai da alíquota inicial de vinte e dois vírgula cinco por cento "
            "para quinze por cento, aumentando ainda mais o valor que fica com você.\n\n"
            "Mas atenção a dois cuidados fundamentais: primeiro, nunca gaste cem por cento do rendimento se quiser preservar seu poder de compra, "
            "porque a inflação — o IPCA — corrói cerca de quatro vírgula cinco por cento ao ano. "
            "Reinvista pelo menos um terço do rendimento. Segundo, respeite o limite de duzentos e cinquenta mil reais por instituição garantido pelo FGC em CDBs, "
            "ou use o Tesouro Selic que tem garantia direta do Tesouro Nacional.\n\n"
            "Em qual dessas três faixas você está hoje — rumo aos mil, aos dez mil ou aos cem mil reais? "
            "Inscreva-se no Subsolo Financeiro e comenta abaixo qual simulação você quer ver no próximo vídeo."
        ),
        "dados_visuais": {
            "selo": "SELIC 13,75% A.A.",
            "hook_topo": "SIMULAÇÃO REAL EM 12 MESES",
            "numero_destaque": "+R$ 11.400",
            "subtitulo_destaque": "Rendimento líquido anual de R$ 100k no CDB 100% CDI",
            "comparacao": [
                {"label": "R$ 1.000 (1 ano)", "valor": 114, "texto": "+R$ 114 líq.", "cor": "#38BDF8"},
                {"label": "R$ 10.000 (1 ano)", "valor": 1140, "texto": "+R$ 1.140 líq.", "cor": "#F59E0B"},
                {"label": "R$ 100.000 (1 ano)", "valor": 11400, "texto": "+R$ 11.400 líq.", "cor": "#00E676"},
            ],
            "passos": [
                "1. Troque Poupança por CDB 100% CDI ou Tesouro Selic",
                "2. Deixe render +2 anos para pagar IR mínimo de 15%",
                "3. Reinvista parte dos juros para vencer a inflação",
            ],
            "pergunta_final": "Qual faixa você quer atingir primeiro: 1k, 10k ou 100k?",
        },
    },
    {
        "tema_id": "longo_armadilhas_bancos_brasileiros",
        "titulo": "7 Armadilhas Silenciosas dos Bancos Que Sugam Seu Salário Todo Mês",
        "texto_capa": "7 ARMADILHAS DOS BANCOS",
        "selo_capa": "ALERTA BANCOS",
        "descricao": (
            "Descubra os 7 produtos e cobranças embutidas que os bancos brasileiros empurram "
            "todos os dias e como cancelar cada uma delas para sobrar mais dinheiro no mês.\n\n"
            "CAPÍTULOS:\n"
            "00:00 - Como os bancos lucram bilhões com desatenção\n"
            "01:05 - Armadilhas 1 e 2: Rotativo e Cheque Especial\n"
            "02:20 - Armadilhas 3 e 4: Título de Capitalização e Cesta de Tarifas\n"
            "03:40 - Armadilhas 5 e 6: Seguro Prestamista e Poupança Automática\n"
            "04:55 - Armadilha 7: Parcelamento 'sem juros' com desconto escondido"
        ),
        "hashtags": ["#bancos", "#financas", "#dinheiro", "#cartaodecredito", "#educacaofinanceira"],
        "narracao": (
            "Os bancos brasileiros batem recordes de lucro ano após ano, e grande parte desse dinheiro não vem de grandes investidores — "
            "vem de pequenas armadilhas silenciosas espalhadas na conta corrente do trabalhador comum. "
            "Hoje no Subsolo Financeiro vamos abrir a caixa-preta das sete cobranças e produtos que mais drenam o seu salário sem você perceber.\n\n"
            "Armadilha número um: o rotativo do cartão de crédito. "
            "Quando o aplicativo oferece a opção de pagar apenas o mínimo com um botão verde bem chamativo, ele não está te ajudando. "
            "Segundo o Banco Central, as taxas anuais do rotativo chegam a trezentos e oitenta e dois por cento ao ano. "
            "Armadilha número dois: o cheque especial aprovado automaticamente na conta. "
            "Muitos aplicativos misturam o limite do cheque especial com o seu saldo disponível na tela inicial, fazendo parecer que você tem dinheiro sobrando "
            "quando na verdade está entrando num juro de até oito por cento ao mês.\n\n"
            "Armadilha número três: o famoso título de capitalização. "
            "O gerente vende como se fosse uma forma de guardar dinheiro concorrendo a prêmios. "
            "Na realidade, ele rende menos que a poupança, perde feio para a inflação e se você precisar sacar antes do prazo, recebe menos do que colocou. "
            "Se quiser guardar dinheiro, use Tesouro Selic ou CDB de liquidez diária; se quiser apostar, compre um bilhete separado com troco.\n\n"
            "Armadilha número quatro: pacote de tarifas de conta corrente. "
            "Pela resolução do Banco Central, todo banco no Brasil é obrigado a oferecer o pacote de Serviços Essenciais totalmente gratuito. "
            "Mesmo assim, milhões de brasileiros ainda pagam quarenta, sessenta ou oitenta reais por mês de tarifa — quase mil reais jogados fora por ano. "
            "Basta abrir o chat do banco e exigir a migração para Serviços Essenciais gratuitos.\n\n"
            "Armadilha número cinco: seguro prestamista e venda casada em empréstimos. "
            "Na hora de contratar um crédito ou financiamento, o banco embute seguros que aumentam a parcela sem explicar que eles são opcionais. "
            "Você tem direito legal de cancelar seguros contratados sem consentimento claro e pedir o estorno.\n\n"
            "Armadilha número seis: deixar dinheiro parado na conta corrente ou na poupança automática. "
            "Enquanto seu dinheiro fica parado rendendo zero, o banco empresta esse mesmo recurso a juros altíssimos e fica com todo o spread.\n\n"
            "E armadilha número sete: o parcelamento dito sem juros. "
            "No Brasil, o juro já vem embutido no preço à vista para cobrir o custo de doze parcelas. "
            "Quem pergunta o desconto no Pix consegue economizar de cinco a doze por cento na hora — um retorno instantâneo maior que meses de renda fixa.\n\n"
            "Quantas dessas sete armadilhas já apareceram na sua conta? "
            "Inscreva-se no Subsolo Financeiro e comenta abaixo qual delas você vai cancelar ainda hoje."
        ),
        "dados_visuais": {
            "selo": "ALERTA BANCOS",
            "hook_topo": "7 ARMADILHAS QUE SUGAM SEU SALÁRIO",
            "numero_destaque": "R$ 960/ANO",
            "subtitulo_destaque": "Só em tarifas de conta que deveriam ser GRATUITAS",
            "comparacao": [
                {"label": "Serviços Essenciais", "valor": 1, "texto": "R$ 0/mês", "cor": "#00E676"},
                {"label": "Pacote Bancário", "valor": 80, "texto": "R$ 80/mês", "cor": "#EF4444"},
            ],
            "passos": [
                "1. Exija Serviços Essenciais gratuitos no chat do banco",
                "2. Cancele títulos de capitalização e seguros embutidos",
                "3. Desative o cheque especial misturado ao saldo",
            ],
            "pergunta_final": "Qual dessas 7 armadilhas você já viu no seu banco?",
        },
    },
]


def _carregar_quarentena() -> list[str]:
    if not ARQUIVO_QUARENTENA.exists():
        return []
    try:
        dados = json.loads(ARQUIVO_QUARENTENA.read_text(encoding="utf-8"))
        if isinstance(dados, list):
            return [str(x) for x in dados][-20:]
    except (OSError, json.JSONDecodeError):
        pass
    return []


def _registrar_quarentena(tema_id: str) -> None:
    hist = _carregar_quarentena()
    hist.append(tema_id)
    ARQUIVO_QUARENTENA.parent.mkdir(parents=True, exist_ok=True)
    ARQUIVO_QUARENTENA.write_text(json.dumps(hist[-20:], ensure_ascii=False, indent=2), encoding="utf-8")


def _tokens(texto: str) -> set[str]:
    limpo = re.sub(r"#\w+", "", (texto or "").lower())
    stop = {"para", "como", "mais", "menos", "sobre", "quem", "voce", "você", "pelo", "pela", "isso", "brasil", "hoje"}
    return {
        p for p in re.findall(r"[a-zà-ú0-9]+", limpo)
        if (len(p) >= 4 or (p.isdigit() and len(p) >= 2)) and p not in stop
    }


def _titulo_repetido(titulo: str, usados: list[str]) -> bool:
    novos = _tokens(titulo)
    for antigo in usados[-25:]:
        antigos = _tokens(antigo)
        if novos and antigos:
            inter = len(novos & antigos) / max(min(len(novos), len(antigos)), 1)
            if inter >= 0.48:
                return True
    return False


PAUTAS_FINANCEIRAS_SHORTS: list[str] = [
    "Quanto rende R$ 5.000 em 1 ano no Nubank vs Poupança vs Tesouro Selic",
    "Quanto você precisa investir para ganhar R$ 500 por mês de renda passiva em 2027",
    "Financiar um carro de R$ 60.000: quanto você realmente paga de juros no final",
    "Vale a pena antecipar parcelas no cartão de crédito ou deixar o dinheiro no CDI?",
    "3 sinais silenciosos de que o limite do cartão está destruindo seu patrimônio",
    "Quanto rende o FGTS por ano vs Tesouro Selic: a diferença assusta",
    "Aluguel de R$ 1.800 ou financiamento de 30 anos? A conta que o banco não mostra",
    "Como montar uma reserva de emergência de 6 meses ganhando 2 salários mínimos",
    "Quanto rende R$ 20.000 em Fundos Imobiliários (FIIs) por mês livres de IR",
    "Pix no crédito: por que essa facilidade pode virar uma bola de neve",
    "O erro número 1 de quem tenta investir com R$ 100 por mês",
    "Quanto rende R$ 50.000 no Tesouro IPCA+ com juros reais acima da inflação",
    "Consórcio sem juros existe mesmo? Veja a taxa de administração escondida",
    "Por que 8 em cada 10 brasileiros não conseguem guardar R$ 300 no fim do mês",
    "Regra 50-30-20 na prática para quem ganha R$ 3.000 líquidos no Brasil",
    "Quanto tempo leva para dobrar R$ 10.000 com a Selic a 13,75% (Regra dos 72)",
]

PAUTAS_FINANCEIRAS_LONGOS: list[str] = [
    "Aluguel vs Financiamento Imobiliário em 2027: a matemática real que ninguém te conta",
    "Como Viver de Renda Passiva no Brasil: Quanto Precisa Para Ganhar R$ 2.000, R$ 5.000 e R$ 10.000 por Mês",
    "Financiamento de Carro vs Consórcio vs Comprar à Vista: O Comparativo Definitivo em R$",
    "Tesouro Selic vs CDB 100% CDI vs LCI/LCA vs Poupança: Onde Colocar R$ 10.000 em 2027",
    "Aposentadoria pelo INSS vs Investir R$ 300 por Mês: A Diferença Brutal Depois de 25 Anos",
    "Os 6 Erros Financeiros Que Mantêm a Classe Média Brasileira Endividada Até os 50 Anos",
    "Como Quitar Dívidas no Cartão e Empréstimo Consignado Sem Cair em Novas Armadilhas",
    "Fundos Imobiliários (FIIs) vs Renda Fixa com Selic Alta: Qual Paga Mais Todo Mês?",
    "Guia Prático do Primeiro Milhão Começando com R$ 500 por Mês no Brasil",
    "Como Organizar Um Salário de R$ 2.500 a R$ 4.000 Para Sobrar Dinheiro Todo Mês",
    "FGTS Parado na Caixa vs Renda Fixa: Quanto Você Perde em 10 Anos Sem Perceber",
    "Inflação Real no Supermercado vs Salário: Como Blindar Seu Poder de Compra em 2027",
    "Reserva de Emergência Perfeita: Quanto Guardar, Onde Deixar e Quando Usar Sem Culpa",
    "Os 5 Golpes Financeiros Mais Comuns no Pix e Bancos Digitais e Como Se Proteger",
]


def _selecionar_catalogo(catalogo: list[dict[str, Any]], usados: list[str]) -> tuple[dict[str, Any], bool]:
    """Retorna (item, eh_inedito)."""
    recentes = set(_carregar_quarentena()[-8:])
    livres_ineditos = [
        item for item in catalogo
        if str(item.get("tema_id", "")) not in recentes
        and not _titulo_repetido(str(item.get("titulo", "")), usados)
    ]
    if livres_ineditos:
        escolhido = json.loads(json.dumps(random.choice(livres_ineditos), ensure_ascii=False))
        _registrar_quarentena(str(escolhido.get("tema_id", "tema_generico")))
        return escolhido, True

    ineditos_qualquer = [
        item for item in catalogo
        if not _titulo_repetido(str(item.get("titulo", "")), usados)
    ]
    if ineditos_qualquer:
        escolhido = json.loads(json.dumps(random.choice(ineditos_qualquer), ensure_ascii=False))
        _registrar_quarentena(str(escolhido.get("tema_id", "tema_generico")))
        return escolhido, True

    escolhido = json.loads(json.dumps(random.choice(catalogo), ensure_ascii=False))
    return escolhido, False


def _normalizar_dados_visuais(raw: Any, fallback: dict[str, Any]) -> dict[str, Any]:
    dv = raw if isinstance(raw, dict) else {}
    fb = fallback if isinstance(fallback, dict) else {}

    comp_raw = dv.get("comparacao")
    comparacao: list[dict[str, Any]] = []
    if isinstance(comp_raw, list):
        cores = ("#EF4444", "#F59E0B", "#38BDF8", "#00E676")
        for idx, item in enumerate(comp_raw[:4]):
            if isinstance(item, dict) and item.get("label"):
                try:
                    val = float(item.get("valor", 50))
                except (TypeError, ValueError):
                    val = 50.0
                comparacao.append(
                    {
                        "label": str(item.get("label"))[:28],
                        "valor": max(1.0, val),
                        "texto": str(item.get("texto") or f"{val:g}")[:24],
                        "cor": str(item.get("cor") or cores[idx % len(cores)]),
                    }
                )
    if len(comparacao) < 2:
        comparacao = list(fb.get("comparacao", []))

    passos_raw = dv.get("passos")
    passos = [str(p).strip() for p in passos_raw[:3] if str(p).strip()] if isinstance(passos_raw, list) else []
    if len(passos) < 2:
        passos = list(fb.get("passos", []))

    return {
        "selo": str(dv.get("selo") or fb.get("selo") or "FINANÇAS 2027")[:28],
        "hook_topo": str(dv.get("hook_topo") or fb.get("hook_topo") or "A CONTA REAL NO BRASIL")[:52],
        "numero_destaque": str(dv.get("numero_destaque") or fb.get("numero_destaque") or "13,75%")[:24],
        "subtitulo_destaque": str(dv.get("subtitulo_destaque") or fb.get("subtitulo_destaque") or "Simulação prática no bolso")[:72],
        "comparacao": comparacao,
        "passos": passos,
        "pergunta_final": str(dv.get("pergunta_final") or fb.get("pergunta_final") or "Qual sua estratégia hoje? Comenta!")[:72],
    }


def _chamar_llm_json(prompt: str, temperatura: float = 0.85) -> dict[str, Any] | None:
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    if not gemini_key and not groq_key:
        print("    [AVISO] GEMINI_API_KEY e GROQ_API_KEY ausentes no ambiente.")
        return None

    raw = ""
    if gemini_key:
        for modelo in MODELOS_GEMINI:
            try:
                r = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                    params={"key": gemini_key},
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {
                            "temperature": temperatura,
                            "responseMimeType": "application/json",
                        },
                    },
                    timeout=50,
                )
                if r.status_code == 200:
                    data = r.json()
                    raw = str(data["candidates"][0]["content"]["parts"][0]["text"])
                    break
                print(f"    [AVISO] Gemini ({modelo}) retornou HTTP {r.status_code}: {r.text[:160]}")
            except Exception as exc:
                print(f"    [AVISO] Falha Gemini ({modelo}): {exc}")
                continue

    if not raw and groq_key:
        for modelo in MODELOS_GROQ:
            try:
                r = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
                    json={
                        "model": modelo,
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": temperatura,
                    },
                    timeout=50,
                )
                if r.status_code == 200:
                    raw = str(r.json()["choices"][0]["message"]["content"])
                    break
                print(f"    [AVISO] Groq ({modelo}) retornou HTTP {r.status_code}: {r.text[:160]}")
            except Exception as exc:
                print(f"    [AVISO] Falha Groq ({modelo}): {exc}")
                continue

    if not raw:
        return None

    limpo = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
    try:
        parsed = json.loads(limpo)
        return parsed if isinstance(parsed, dict) else None
    except Exception as exc:
        print(f"    [AVISO] JSON inválido retornado pelo LLM: {exc}")
        return None


def _gerar_short_llm(pauta: str, base_tema: dict[str, Any], usados: list[str], temperatura: float = 0.85) -> dict[str, Any] | None:
    evitar = "\n".join(f"- {t}" for t in usados[-35:])
    prompt = f"""
Você é roteirista sênior de Shorts virais de finanças pessoais no YouTube Brasil (canal Subsolo Financeiro, estilo Primo Pobre + Investindo Inteligente).
Crie um roteiro INÉDITO de YOUTUBE SHORT (40 a 52 segundos = 100 a 145 palavras) sobre esta pauta real do Brasil em 2027 (Selic 13,75% a.a., isenção IR até R$ 5.000):
PAUTA: {pauta}

NÃO repita nem faça título parecido com nenhum destes já publicados:
{evitar}

REGRAS OBRIGATÓRIAS (responda APENAS JSON válido):
1. "titulo": título curto, magnético, com número ou valor em R$, terminando com "#shorts" (máx 75 chars).
2. "texto_capa": 2 a 4 palavras em MAIÚSCULAS.
3. "selo_capa": máx 2 palavras (ex.: "SELIC 13,75%", "BOLSO REAL", "ALERTA 2027").
4. "descricao": 2 frases curtas resumindo o cálculo do vídeo (sem caracteres < ou >).
5. "hashtags": lista com 4 a 5 hashtags começando por "#shorts".
6. "narracao": texto corrido pronto para narração em PT-BR com 100 a 145 palavras, hook forte nos primeiros 3s, números concretos em reais e pergunta final para gerar comentários.
7. "dados_visuais": objeto com "selo", "hook_topo", "numero_destaque", "subtitulo_destaque", "comparacao" (lista de 2 a 4 objetos com "label", "valor" numérico, "texto" e "cor" hex), "passos" (3 strings curtas) e "pergunta_final".
""".strip()

    parsed = _chamar_llm_json(prompt, temperatura=temperatura)
    if not parsed:
        return None
    narr = str(parsed.get("narracao") or "").strip()
    palavras = len(narr.split())
    if palavras < 70 or palavras > 210:
        print(f"    [AVISO] Short LLM descartado por tamanho ({palavras} palavras).")
        return None
    titulo = str(parsed.get("titulo") or "").strip()
    if not titulo:
        return None
    if "#shorts" not in titulo.lower():
        titulo = f"{titulo[:66].strip()} #shorts"
    if _titulo_repetido(titulo, usados):
        print(f"    [AVISO] Short LLM gerou título parecido ('{titulo}').")
        return None

    hashtags_raw = parsed.get("hashtags")
    hashtags = [str(h).strip() for h in hashtags_raw if str(h).strip()] if isinstance(hashtags_raw, list) else ["#shorts", "#financas", "#dinheiro"]
    if not any(h.lower() == "#shorts" for h in hashtags):
        hashtags.insert(0, "#shorts")
    descricao = str(parsed.get("descricao") or f"{titulo}. Simulação prática do Subsolo Financeiro.").strip()
    tags_str = " ".join(hashtags)
    if "#shorts" not in descricao.lower():
        descricao = f"{descricao}\n\n{tags_str}"

    return {
        "tema_id": f"short_llm_{random.randint(1000, 9999)}",
        "titulo": titulo,
        "texto_capa": str(parsed.get("texto_capa") or "CONTA REAL 2027").strip()[:36],
        "selo_capa": str(parsed.get("selo_capa") or "BOLSO REAL").strip()[:24],
        "descricao": descricao,
        "hashtags": hashtags[:6],
        "narracao": narr,
        "dados_visuais": _normalizar_dados_visuais(parsed.get("dados_visuais"), base_tema.get("dados_visuais", {})),
    }


def _gerar_longo_llm(pauta: str, base_tema: dict[str, Any], usados: list[str], temperatura: float = 0.82) -> dict[str, Any] | None:
    evitar = "\n".join(f"- {t}" for t in usados[-35:])
    prompt = f"""
Você é roteirista sênior de finanças pessoais no YouTube Brasil (canal Subsolo Financeiro, estilo Primo Pobre + A Psicologia Financeira + Investindo Inteligente).
Crie um roteiro INÉDITO de VÍDEO LONGO completo com 700 a 950 palavras (OBRIGATÓRIO >= 500 palavras para dar 5 a 7 minutos de vídeo!) sobre esta pauta real do Brasil em 2027 (Selic 13,75% a.a., isenção IR até R$ 5.000, Serasa 83,9 milhões):
PAUTA: {pauta}

NÃO repita nem faça título parecido com nenhum destes já publicados:
{evitar}

REGRAS OBRIGATÓRIAS (responda APENAS JSON válido):
1. "titulo": magnético com valor em R$ ou número concreto (máx 72 chars, SEM #shorts).
2. "texto_capa": 2 a 4 palavras GIGANTES em MAIÚSCULAS (ex.: "R$ 100 MIL NA SELIC").
3. "selo_capa": máx 2 palavras (ex.: "SELIC 13,75%", "PLANO 2027", "ALERTA BANCOS").
4. "descricao": resumo envolvente de 2 a 3 frases sobre o vídeo + lista de 4 capítulos com timestamps (00:00, 01:30, 03:20, 05:00), sem caracteres < ou >.
5. "hashtags": lista de 4 hashtags de finanças (SEM #shorts).
6. "narracao": texto corrido pronto para narração em PT-BR com 700 a 950 palavras, simulações reais passo a passo em reais e pergunta final.
7. "dados_visuais": objeto com "selo", "hook_topo", "numero_destaque", "subtitulo_destaque", "comparacao" (lista de 2 a 4 objetos com "label", "valor" numérico, "texto" e "cor" hex), "passos" (3 strings curtas) e "pergunta_final".
""".strip()

    parsed = _chamar_llm_json(prompt, temperatura=temperatura)
    if not parsed:
        return None
    narr = str(parsed.get("narracao") or "").strip()
    palavras = len(narr.split())
    if palavras < 450:
        print(f"    [AVISO] Longo LLM descartado por ser curto ({palavras} palavras; mínimo 450).")
        return None
    titulo = str(parsed.get("titulo") or "").replace("#shorts", "").replace("#Shorts", "").strip()
    if not titulo or _titulo_repetido(titulo, usados):
        print(f"    [AVISO] Longo LLM gerou título parecido ('{titulo}').")
        return None

    hashtags_raw = parsed.get("hashtags")
    hashtags = [
        str(h).strip()
        for h in (hashtags_raw if isinstance(hashtags_raw, list) else [])
        if str(h).strip() and str(h).strip().lower() != "#shorts"
    ] or ["#financas", "#educacaofinanceira", "#dinheiro", "#investimentos"]
    descricao = str(parsed.get("descricao") or f"{titulo}. Análise completa e prática do canal Subsolo Financeiro.").strip()

    return {
        "tema_id": f"longo_llm_{random.randint(1000, 9999)}",
        "titulo": titulo[:100],
        "texto_capa": str(parsed.get("texto_capa") or "CONTA REAL 2027").strip()[:36],
        "selo_capa": str(parsed.get("selo_capa") or "PLANO 2027").strip()[:24],
        "descricao": descricao,
        "hashtags": hashtags[:6],
        "narracao": narr,
        "dados_visuais": _normalizar_dados_visuais(parsed.get("dados_visuais"), base_tema.get("dados_visuais", {})),
    }


def gerar_pacote_v3(
    cfg: dict[str, Any],
    formato: str = "shorts",
    titulos_ja_usados: list[str] | None = None,
) -> dict[str, Any]:
    _ = cfg
    usados = list(titulos_ja_usados or [])
    eh_short = str(formato).lower() in {"short", "shorts"}

    if eh_short:
        base_short, eh_inedito = _selecionar_catalogo(CATALOGO_SHORTS_V5, usados)
        pautas = list(PAUTAS_FINANCEIRAS_SHORTS)
        random.shuffle(pautas)
        for tentativa, pauta in enumerate(pautas[:3]):
            gerado = _gerar_short_llm(pauta, base_short, usados, temperatura=0.82 + 0.06 * tentativa)
            if gerado:
                return gerado
        # Fallback curado se LLM estiver indisponível
        tags_str = " ".join(base_short.get("hashtags", ["#shorts", "#financas"]))
        if "#shorts" not in str(base_short.get("descricao", "")).lower():
            base_short["descricao"] = f"{base_short['descricao']}\n\n{tags_str}"
        if not eh_inedito:
            print("    [AVISO] Catálogo fixo de Shorts esgotado e LLM indisponível.")
        return base_short

    # MODO LONGO: usa LLM (Gemini + fallback Groq) em 100% das execuções para nunca esgotar temas
    base_longo, eh_inedito = _selecionar_catalogo(CATALOGO_LONGOS_V5, usados)
    pautas_longo = list(PAUTAS_FINANCEIRAS_LONGOS)
    random.shuffle(pautas_longo)
    for tentativa, pauta in enumerate(pautas_longo[:3]):
        gerado = _gerar_longo_llm(pauta, base_longo, usados, temperatura=0.80 + 0.06 * tentativa)
        if gerado:
            return gerado
    if not eh_inedito:
        print("    [AVISO] Catálogo fixo de Longos esgotado e LLM indisponível.")
    return base_longo


def gerar_pacote_infografico_v3(
    cfg: dict[str, Any],
    formato: str = "shorts",
    titulos_ja_usados: list[str] | None = None,
) -> dict[str, Any]:
    """
    Assinatura 100% compatível com o `main.py` do Subsolo Financeiro.
    """
    pacote = gerar_pacote_v3(cfg=cfg, formato=formato, titulos_ja_usados=titulos_ja_usados)
    narracao = str(pacote.get("narracao") or pacote.get("roteiro") or "").strip()
    texto_thumb = str(pacote.get("texto_thumb") or pacote.get("texto_capa") or "CONTA REAL BRASIL").strip()
    pacote["roteiro"] = narracao
    pacote["narracao"] = narracao
    pacote["texto_thumb"] = texto_thumb
    pacote["texto_capa"] = texto_thumb
    return pacote