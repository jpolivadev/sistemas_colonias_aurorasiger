"""
 SISTEMA INTELIGENTE DA COLÔNIA AURORA SIGER
====================================================================
Sistema integrado que organiza os dados da colônia, toma decisões
automáticas com base em regras lógicas, prevê comportamentos futuros
por meio de regressão linear simples e analisa o uso de energia.

Arquitetura (separação de responsabilidades):
    1) DADOS      -> organização das informações (listas, chave-valor,
                     hierarquia)
    2) LÓGICA     -> regras de decisão (if/elif/else) e priorização
    3) PREVISÃO   -> regressão linear simples (implementada na mão)
    4) ANÁLISE    -> comparação geração x consumo de energia
    5) ORQUESTRAÇÃO -> fluxo entrada -> processamento -> saída

Sistemas da colônia:
    suporte_medico, habitacao, energia, logistica,
    laboratorio, comunicacao 
    (seguindo O mgpeb da Fase 2)
====================================================================
"""


# ====================================================================
# 1) CAMADA DE DADOS
#    Organiza as informações da colônia em estruturas eficientes:
#    - dicionário (chave-valor) para leituras instantâneas dos sensores
#    - dicionário hierárquico para representar os subsistemas
#    - listas para armazenar séries históricas (usadas na previsão)
# ====================================================================

def criar_leitura_sensores(energia, consumo, geracao_solar,
                           geracao_eolica, vento, temp_interna,
                           temp_externa):
    """
    Organiza as leituras atuais dos sensores em uma estrutura
    chave-valor (dicionário), permitindo acesso rápido a cada
    informação crítica.
    """
    leitura = {
        "energia": energia,            # carga atual das baterias (%)
        "consumo": consumo,            # consumo total dos módulos
        "geracao_solar": geracao_solar,
        "geracao_eolica": geracao_eolica,
        "vento": vento,                # velocidade do vento
        "temp_interna": temp_interna,
        "temp_externa": temp_externa,
    }
    return leitura


def criar_estrutura_hierarquica():
    """
    Representa os sistemas da colônia de forma hierárquica
    (dicionário aninhado). Cada sistema possui subsistemas.

    O campo "essencial" indica se o sistema é vital (não pode ser
    desligado em emergência). Os sistemas suporte_medico e habitacao
    são essenciais (mantêm a tripulação viva). Os demais podem ser
    desligados para economizar energia em situação crítica.
    """
    colonia = {
        "suporte_medico": {
            "essencial": True,
            "subsistemas": {
                "oxigenio": {"ativo": True, "essencial": True},
                "monitoramento_vital": {"ativo": True, "essencial": True},
                "enfermaria": {"ativo": True, "essencial": True},
            },
        },
        "habitacao": {
            "essencial": True,
            "subsistemas": {
                "aquecimento": {"ativo": True, "essencial": True},
                "pressurizacao": {"ativo": True, "essencial": True},
                "agua": {"ativo": True, "essencial": True},
            },
        },
        "energia": {
            "essencial": False,
            "subsistemas": {
                "solar": {"ativo": True, "essencial": False},
                "eolico": {"ativo": True, "essencial": False},
                "baterias": {"ativo": True, "essencial": False},
            },
        },
        "logistica": {
            "essencial": False,
            "subsistemas": {
                "armazenamento": {"ativo": True, "essencial": False},
                "transporte": {"ativo": True, "essencial": False},
            },
        },
        "laboratorio": {
            "essencial": False,
            "subsistemas": {
                "pesquisa": {"ativo": True, "essencial": False},
                "cultivo": {"ativo": True, "essencial": False},
            },
        },
        "comunicacao": {
            "essencial": False,
            "subsistemas": {
                "antena_terra": {"ativo": True, "essencial": False},
                "rede_interna": {"ativo": True, "essencial": False},
            },
        },
    }
    return colonia


def criar_historico():
    """
    Cria as séries históricas em forma de listas. São pares de
    valores usados pela regressão para prever a energia eólica
    a partir da velocidade do vento.

    historico["vento"][i]   -> velocidade do vento na medição i
    historico["energia"][i] -> energia eólica gerada naquela medição
    """
    historico = {
        "vento": [8, 10, 12, 14, 16],
        "energia": [20, 25, 30, 35, 40],
    }
    return historico


def listar_subsistemas(colonia):
    """
    Percorre a estrutura hierárquica e retorna uma lista com o
    'caminho' de cada subsistema. Demonstra a navegação entre níveis.
    """
    caminhos = []
    for nome_sistema, sistema in colonia.items():
        for nome_sub in sistema["subsistemas"]:
            caminhos.append(nome_sistema + " -> " + nome_sub)
    return caminhos


# ====================================================================
# 2) CAMADA DE LÓGICA (REGRAS DE DECISÃO)
#    Transforma os dados em decisões usando if/elif/else.
#    Inclui regras simples, combinação de condições e priorização.
# ====================================================================

# Limites usados como referência nas regras (constantes do sistema)
ENERGIA_CRITICA = 30      # abaixo disso: situação de emergência
ENERGIA_BAIXA = 50        # abaixo disso: reduzir consumo
CONSUMO_ALTO = 60         # acima disso: consumo considerado alto


def regra_energia(energia):
    """
    Regra básica: avalia somente o nível de energia.
    """
    if energia < ENERGIA_CRITICA:
        return "CRÍTICO: energia muito baixa"
    elif energia < ENERGIA_BAIXA:
        return "ATENÇÃO: reduzir consumo"
    else:
        return "OK: energia em nível seguro"


def regra_combinada(energia, consumo):
    """
    Combina condições (operador lógico E/AND).
    """
    if energia < ENERGIA_BAIXA and consumo > CONSUMO_ALTO:
        return "ativar modo economia"
    elif energia < ENERGIA_BAIXA:
        return "reduzir consumo"
    else:
        return "manter sistemas normais"


def priorizar_subsistemas(colonia, energia):
    """
    Priorização: quando a energia está crítica, mantém os
    subsistemas essenciais (suporte médico e habitação) ligados e
    desliga os não essenciais. Retorna a lista de ações tomadas.
    """
    acoes = []
    if energia < ENERGIA_CRITICA:
        for nome_sistema, sistema in colonia.items():
            for nome_sub, sub in sistema["subsistemas"].items():
                if sub["essencial"]:
                    sub["ativo"] = True
                    acoes.append("MANTER ligado: " + nome_sistema +
                                 " -> " + nome_sub + " (essencial)")
                else:
                    sub["ativo"] = False
                    acoes.append("DESLIGAR: " + nome_sistema +
                                 " -> " + nome_sub + " (não essencial)")
    else:
        acoes.append("Nenhum desligamento necessário")
    return acoes


def tomar_decisao(leitura, colonia):
    """
    Função central de decisão. Recebe os dados (entrada),
    aplica as regras (processamento) e devolve uma decisão
    organizada (saída).
    """
    energia = leitura["energia"]
    consumo = leitura["consumo"]

    decisao = {
        "status_energia": regra_energia(energia),
        "acao_recomendada": regra_combinada(energia, consumo),
        "priorizacao": priorizar_subsistemas(colonia, energia),
    }
    return decisao


# ====================================================================
# 3) CAMADA DE PREVISÃO (REGRESSÃO LINEAR SIMPLES)
#    Ajusta uma reta y = a*x + b aos dados históricos e usa essa
#    reta para estimar valores futuros. Implementada manualmente
#    com o método dos mínimos quadrados (sem bibliotecas).
# ====================================================================

def calcular_regressao(xs, ys):
    """
    Calcula os coeficientes 'a' (inclinação) e 'b' (intercepto)
    da reta que melhor se ajusta aos pontos (xs, ys).

    Fórmulas (mínimos quadrados):
        a = (n*Soma(x*y) - Soma(x)*Soma(y)) / (n*Soma(x^2) - Soma(x)^2)
        b = (Soma(y) - a*Soma(x)) / n
    """
    n = len(xs)
    soma_x = sum(xs)
    soma_y = sum(ys)
    soma_xy = sum(xs[i] * ys[i] for i in range(n))
    soma_x2 = sum(x * x for x in xs)

    denominador = n * soma_x2 - soma_x * soma_x
    if denominador == 0:
        # evita divisão por zero quando todos os x são iguais
        return 0.0, soma_y / n

    a = (n * soma_xy - soma_x * soma_y) / denominador
    b = (soma_y - a * soma_x) / n
    return a, b


def prever(valor_x, a, b):
    """
    Usa a reta ajustada para estimar y a partir de um novo x.
    """
    return a * valor_x + b


def prever_energia_eolica(historico, vento_atual):
    """
    Aplica a regressão aos dados históricos de vento x energia
    e estima a energia eólica para a velocidade de vento informada.
    """
    a, b = calcular_regressao(historico["vento"], historico["energia"])
    estimativa = prever(vento_atual, a, b)
    return round(estimativa, 1)


# ====================================================================
# 4) CAMADA DE ANÁLISE DE ENERGIA
#    Compara geração x consumo e gera uma ação simples.
# ====================================================================

def analisar_energia(geracao, consumo):
    """
    Compara a geração total com o consumo e devolve uma mensagem:
        - consumo > geração -> risco (alerta)
        - geração > consumo -> possível desperdício (sugestão)
        - iguais            -> equilíbrio
    """
    if consumo > geracao:
        return "ALERTA: consumo maior que geração"
    elif geracao > consumo:
        return "SUGESTÃO: armazenar energia excedente"
    else:
        return "EQUILÍBRIO: geração igual ao consumo"


# ====================================================================
# 5) ORQUESTRAÇÃO (entrada -> processamento -> saída)
# ====================================================================

def exibir_relatorio(leitura, decisao, previsao_eolica, analise):
    """
    Apresenta de forma organizada a saída do sistema.
    """
    print("=" * 55)
    print(" RELATÓRIO DO SISTEMA - COLÔNIA AURORA SIGER")
    print("=" * 55)

    print("\n[ENTRADA] Leitura dos sensores:")
    for chave, valor in leitura.items():
        print("   - {:<15}: {}".format(chave, valor))

    print("\n[DECISÃO] Status e ações:")
    print("   - Status energia : " + decisao["status_energia"])
    print("   - Ação           : " + decisao["acao_recomendada"])
    print("   - Priorização    :")
    for acao in decisao["priorizacao"]:
        print("       * " + acao)

    print("\n[PREVISÃO] Energia eólica estimada:")
    print("   - Vento atual = {} -> energia prevista ≈ {}"
          .format(leitura["vento"], previsao_eolica))

    print("\n[ANÁLISE] Uso de energia:")
    print("   - " + analise)

    print("=" * 55)


def main():
    """
    Função principal: monta os dados, processa e mostra a saída.
    """
    # --- ENTRADA: organização dos dados ---
    leitura = criar_leitura_sensores(
        energia=40,
        consumo=70,
        geracao_solar=25,
        geracao_eolica=15,
        vento=11,
        temp_interna=21,
        temp_externa=-60,
    )
    colonia = criar_estrutura_hierarquica()
    historico = criar_historico()

    # --- PROCESSAMENTO ---
    decisao = tomar_decisao(leitura, colonia)

    previsao_eolica = prever_energia_eolica(historico, leitura["vento"])

    geracao_total = leitura["geracao_solar"] + leitura["geracao_eolica"]
    analise = analisar_energia(geracao_total, leitura["consumo"])

    # --- SAÍDA ---
    exibir_relatorio(leitura, decisao, previsao_eolica, analise)

    # Demonstração da navegação hierárquica
    print("\nSubsistemas da colônia (navegação hierárquica):")
    for caminho in listar_subsistemas(colonia):
        print("   - " + caminho)


if __name__ == "__main__":
    main()