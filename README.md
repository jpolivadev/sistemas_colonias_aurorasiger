# Sistema Inteligente da Colônia Aurora Siger

Sistema integrado, em Python puro, que representa o funcionamento inteligente de uma colônia em Marte. Ele organiza os dados dos sensores, toma decisões automáticas com base em regras lógicas, prevê a geração de energia eólica por regressão e analisa o uso de energia da colônia.

## Como funciona

O sistema é organizado em funções, separando claramente os dados, a lógica e as decisões. O fluxo segue o modelo **entrada → processamento → saída**:

1. **Organização dos dados (entrada)**
   Os dados são guardados em estruturas eficientes:
   - **Dicionário chave-valor** com a leitura atual dos sensores (energia, consumo, geração solar e eólica, vento, temperaturas).
   - **Dicionário hierárquico** representando os sistemas da colônia e seus subsistemas. Cada um indica se é *essencial* (vital para a tripulação):

     | Sistema | Essencial? | Subsistemas |
     |---|---|---|
     | suporte_medico | Sim | oxigenio, monitoramento_vital, enfermaria |
     | habitacao | Sim | aquecimento, pressurizacao, agua |
     | energia | Não | solar, eolico, baterias |
     | logistica | Não | armazenamento, transporte |
     | laboratorio | Não | pesquisa, cultivo |
     | comunicacao | Não | antena_terra, rede_interna |

   - **Listas** com o histórico de vento e energia, usadas na previsão.

2. **Regras de decisão (lógica)**
   Usando `if / elif / else`, o sistema:
   - Avalia o nível de energia (regra simples).
   - Combina condições com o operador `E` (ex.: energia baixa **E** consumo alto → ativar modo economia).
   - Prioriza o que importa: quando a energia fica crítica, mantém ligados os sistemas essenciais (suporte médico e habitação) e desliga os não essenciais.

3. **Previsão (regressão linear simples)**
   A partir do histórico de vento × energia, o sistema ajusta uma reta (`y = a·x + b`) pelo método dos mínimos quadrados — implementado manualmente, sem bibliotecas, e usa essa reta para estimar a energia eólica de um novo valor de vento.

4. **Análise de energia**
   Compara a geração total com o consumo e gera uma ação simples: alerta de risco (consumo maior que geração) ou sugestão de armazenamento (geração maior que consumo).

5. **Saída**
   O sistema apresenta um relatório organizado com a leitura dos sensores, as decisões tomadas, a previsão de energia e a análise de uso.

## Como executar

```bash
python3 sistema_colonia.py
```

## Exemplo de entrada e saída

**Entrada** (definida na função `main`):

```python
energia = 40
consumo = 70
geracao_solar = 25
geracao_eolica = 15
vento = 11
```

**Saída:**

```
=======================================================
 RELATÓRIO DO SISTEMA - COLÔNIA AURORA SIGER
=======================================================

[ENTRADA] Leitura dos sensores:
   - energia        : 40
   - consumo        : 70
   - geracao_solar  : 25
   - geracao_eolica : 15
   - vento          : 11
   - temp_interna   : 21
   - temp_externa   : -60

[DECISÃO] Status e ações:
   - Status energia : ATENÇÃO: reduzir consumo
   - Ação           : ativar modo economia
   - Priorização    :
       * Nenhum desligamento necessário

[PREVISÃO] Energia eólica estimada:
   - Vento atual = 11 -> energia prevista ≈ 27.5

[ANÁLISE] Uso de energia:
   - ALERTA: consumo maior que geração
=======================================================
```

### Interpretação do exemplo

- Com **energia = 40** (abaixo de 50) e **consumo = 70** (alto), o sistema recomenda **ativar modo economia**.
- Com **vento = 11**, a regressão estima cerca de **27.5** de energia eólica.
- Como a geração total (solar 25 + eólica 15 = 40) é menor que o consumo (70), o sistema emite o **ALERTA: consumo maior que geração**.