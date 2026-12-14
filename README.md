# Análise de Partidas de Futebol

Projeto que analisa partidas de futebol com dados do StatsBomb e o LLM Groq.
Os exemplos abaixo usam a final da Copa do Mundo de 2022, Argentina x França (match_id 3869685).

## Funcionalidades

- Resumo da partida
- Perfil de jogador (passes, finalizações, desarmes e minutos jogados)
- Narração em três estilos: formal, humorístico e técnico
- Interface com filtros, gráficos e comparação entre dois jogadores
- Agente que responde perguntas sobre a partida

## Como instalar

1. Baixe o projeto:
   ```
   git clone https://github.com/JosiVictor/projeto-futebol.git
   cd projeto-futebol
   ```
2. Crie e ligue o ambiente virtual:
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
3. Instale as bibliotecas:
   ```
   pip install -r requirements.txt
   ```
4. Crie uma chave gratuita em console.groq.com, copie o arquivo `.env.example` para `.env` e coloque a chave nele:
   ```
   GROQ_API_KEY=sua_chave_aqui
   ```

## Como rodar

Interface Streamlit:

```
streamlit run app\app.py
```

API FastAPI:

```
cd app
uvicorn main:app --reload
```

Depois abra http://127.0.0.1:8000/docs para testar os endpoints.

## Exemplos

**POST /match_summary**

Entrada:
```json
{"match_id": 3869685}
```
Saída (exemplo):
```json
{"match_id": 3869685, "resumo": "A Argentina abriu o placar com Messi aos 22 minutos... A partida terminou 3 a 3 e a Argentina venceu nos pênaltis por 4 a 2."}
```

**POST /player_profile**

Entrada:
```json
{"match_id": 3869685, "nome": "Messi"}
```
Saída:
```json
{"nome": "Lionel Andrés Messi Cuccittini", "time": "Argentina", "passes": 60, "finalizacoes": 5, "desarmes": 2, "minutos_jogados": 125}
```

**POST /narration**

Entrada (estilos: formal, humoristico ou tecnico):
```json
{"match_id": 3869685, "estilo": "humoristico"}
```
Saída (início):
```json
{"match_id": 3869685, "estilo": "humoristico", "narracao": "Aos 22 minutos, Messi abriu o placar para a Argentina..."}
```

**Agente (aba Agente do Streamlit)**

- Pergunta: Quem deu mais passes na partida?
- Resposta: Enzo Fernandez, com 94 passes.