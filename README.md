# Mission Control AI - ConnectSat

Projeto simples para a Global Solution 2026.1 da FIAP. A ideia é simular uma central de controle de um satélite de telecomunicações em LEO, usando telemetria em Python e IA generativa para explicar o estado da missão.

## Integrantes

- Murillo Lima de Carvalho - RM570156
- Augusto de Souza Ávila - RM570839

## Trilha escolhida

**ConnectSat - Comunicação e inclusão digital**

O satélite simulado representa uma operação de telecomunicações em órbita baixa, parecida com constelações usadas para levar internet a regiões com pouca infraestrutura terrestre.

## O que o sistema monitora

- Latência uplink
- Throughput do feixe
- Saúde da antena phased-array
- Beam steering
- Carga térmica do transponder
- Bateria disponível
- Consumo de energia
- Geração solar simulada
- Dia e hora da simulação

## Como funciona

O arquivo `src/telemetria.py` simula a passagem do tempo e também expõe a ferramenta `get_system_status()`, usada pela IA quando ela precisa consultar o estado atual. O arquivo `src/engine.py` mantém o histórico da conversa, chama a Ollama Cloud e envia alertas automáticos para análise da IA. A tela do terminal fica em `src/ui.py`.

## Tecnologias

- Python 3.10+
- Ollama Cloud API
- Modelo `gpt-oss:120b`
- Rich
- python-dotenv

## Como executar

1. Crie e ative o ambiente virtual.
2. Instale as dependências:

```bash
pip install -r requirements.txt
```

3. Crie o arquivo `.env` com base no `.env.example`:

```bash
OLLAMA_API_KEY=sua_chave_aqui
```

4. Execute:

```bash
python main.py
```

## Comandos da CLI

- `/help` mostra os comandos disponíveis
- `/status` mostra a telemetria atual
- `/scenario normal` volta para uma condição normal
- `/scenario power` força um cenário de energia baixa
- `/scenario thermal` força um cenário de temperatura crítica
- `/scenario link` força um cenário de comunicação degradada
- `/scenario antenna` força um cenário de antena degradada
- `/clear` limpa a tela e reinicia o contexto da IA
- `/exit` encerra o sistema

## System Prompt

O system prompt está em `prompts/system_prompt.md`. Ele define a persona da Mission Control AI e orienta a resposta para conectar telemetria espacial com impacto terrestre.

## Prints reais do sistema

![Banner da CLI](assets/screenshot_banner.png)
![Alerta com análise automática da IA](assets/screenshot_alerta.png)

## Proposta de valor / modelo de negócio

**Problema terrestre:** escolas, postos de saúde, comunidades sem fibra e pequenos negócios dependem de internet via satélite para aulas online, telemedicina e serviços digitais.

**Quem paga:** modelo híbrido, com contratos públicos para escolas e postos de saúde, além de assinatura privada para pequenos negócios e provedores locais.

**Métrica de impacto:** se a missão operar saudável por 1 ano, a proposta é manter conectadas cerca de 50 escolas e 20 unidades de atendimento remoto em regiões com pouca infraestrutura terrestre.

**Modelo de negócio:** assinatura mensal de conectividade e monitoramento, com painel de status vendido como serviço para prefeituras, operadoras e programas de inclusão digital.

## Vídeo de demonstração

`https://youtu.be/VTKnRreQ7Gk`

## Limitações conhecidas

- A telemetria é simulada e simplificada.
- O sistema não usa dados reais de satélite.
- Os alertas são baseados em thresholds simples.
