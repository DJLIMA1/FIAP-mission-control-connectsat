import os
import threading
from pathlib import Path

from ollama import Client

from src import alertas, telemetria

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv():
        env_path = Path(".env")
        if not env_path.exists():
            return False

        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            value = value.strip().strip('"').strip("'")
            os.environ.setdefault(key.strip(), value)

        return False


load_dotenv()

MODEL = "gpt-oss:120b"
TRILHA = "connectsat"
OLLAMA_API_KEY = os.environ.get("OLLAMA_API_KEY", "").strip()

client = Client(
    host="https://ollama.com",
    headers={"Authorization": f"Bearer {OLLAMA_API_KEY}"} if OLLAMA_API_KEY else {}
)


def load_system_prompt():
    path = Path("prompts/system_prompt.md")
    if path.exists():
        return path.read_text(encoding="utf-8")
    return "Voce e a Mission Control AI."


def llm(prompt=None, system=None, messages=None, tools=None, max_tokens=800, temperature=0.3):

    chamada_com_historico = messages is not None

    if messages is None:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

    try:
        response = client.chat(
            model=MODEL,
            messages=messages,
            tools=tools,
            options={"num_predict": max_tokens, "temperature": temperature},
            stream=False
        )
        if chamada_com_historico or tools:
            return response
        return response.message.content.strip()
    except Exception as erro:
        return f"Erro ao consultar IA: {erro}"


def precisa_telemetria(texto):
    palavras = [
        "status", "telemetria", "alerta", "missao", "missão",
        "bateria", "energia", "latencia", "latência",
        "temperatura", "conexao", "conexão", "risco"
    ]
    texto = texto.lower()
    return any(palavra in texto for palavra in palavras)


class MissionEngine:
    def __init__(self):
        self.trilha = TRILHA
        self.system_prompt = load_system_prompt()
        self.conversation = []
        self.tools = {"get_system_status": telemetria.get_system_status}
        self.on_alert = None
        self.simulation_started = False
        self.reset()

    def reset(self):
        self.conversation = [{
            "role": "system",
            "content": self.system_prompt
        }]

    def is_ready(self):
        return True

    def start_simulation(self, on_alert=None):
        if self.simulation_started:
            return

        self.on_alert = on_alert
        thread = threading.Thread(
            target=telemetria.start_simulation,
            kwargs={"on_alert": self.register_natural_alerts},
            daemon=True
        )
        thread.start()
        self.simulation_started = True

    def register_natural_alerts(self, eventos):
        self.register_alerts(eventos, "telemetry")

    def register_alert(self, alert_type, message):
        self.conversation.append({
            "role": "system",
            "content": (
                f"Alerta automatico de telemetria. Tipo: {alert_type}. "
                f"Mensagem: {message}. Considere isso nas proximas respostas."
            )
        })

        analysis = self.analyze_alert(alert_type, message)

        if self.on_alert:
            self.on_alert(alert_type, message, analysis)

    def register_alerts(self, eventos, origem):
        mensagens = []

        for alert_type, message in eventos:
            mensagens.append(f"{alert_type}: {message}")
            self.conversation.append({
                "role": "system",
                "content": (
                    f"Alerta automatico de telemetria. Tipo: {alert_type}. "
                    f"Mensagem: {message}. Considere isso nas proximas respostas."
                )
            })

        analysis = self.analyze_alert(origem, "; ".join(mensagens))

        if self.on_alert:
            self.on_alert(origem, "; ".join(mensagens), analysis)

    def analyze_alert(self, alert_type, message):
        dados = telemetria.get_system_status()
        resultado_alertas = alertas.avaliar(dados)
        prompt = (
            "Um alerta automatico foi detectado na Mission Control AI.\n\n"
            f"Tipo do alerta: {alert_type}\n"
            f"Mensagem do alerta: {message}\n\n"
            f"Telemetria atual: {dados}\n"
            f"Alertas calculados em Python: {resultado_alertas}\n\n"
            "Explique em portugues do Brasil, de forma curta e tecnica:\n"
            "1. o que aconteceu;\n"
            "2. qual o risco operacional;\n"
            "3. qual impacto em comunicacao e inclusao digital;\n"
            "4. uma acao recomendada."
        )

        response = llm(prompt=prompt, system=self.system_prompt, max_tokens=450)
        self.conversation.append({
            "role": "assistant",
            "content": response
        })
        return response

    def status_snapshot(self):
        dados = telemetria.get_system_status()
        resultado_alertas = alertas.avaliar(dados)
        linhas = [
            "Trilha: ConnectSat",
            "Setor: Comunicacao e inclusao digital",
            f"Dia/Hora da simulacao: D{dados['dia']} {dados['hora']}h",
            f"Latencia uplink: {dados['latencia']} ms",
            f"Throughput do feixe: {dados['throughput']} Mbps",
            f"Saude da antena phased-array: {dados['saude_antena']}%",
            f"Erro de beam steering: {dados['beam_steering']} graus",
            f"Carga termica do transponder: {dados['temperatura']} C",
            f"Bateria: {dados['bateria']}%",
            f"Consumo: {dados['consumo']} unidades",
            f"Geracao solar: {dados['geracao_solar']} unidades",
            "",
            "Alertas:"
        ]

        for alerta in resultado_alertas:
            linhas.append(f"- {alerta['severidade'].upper()}: {alerta['mensagem']}")

        return "\n".join(linhas)

    def apply_scenario(self, scenario_name):
        eventos = telemetria.aplicar_cenario(scenario_name)

        if eventos is None:
            return "Cenario nao encontrado. Use: normal, power, thermal, link ou antenna."

        if eventos:
            self.register_alerts(eventos, f"scenario {scenario_name}")

        return self.status_snapshot()

    def telemetry_context(self):
        dados = telemetria.get_system_status()
        resultado_alertas = alertas.avaliar(dados)
        return (
            "Contexto tecnico atual calculado pelo Python:\n"
            f"Telemetria: {dados}\n"
            f"Alertas: {resultado_alertas}\n"
            "Use esses dados para responder. Relacione a falha com comunicacao e inclusao digital."
        )

    def answer(self, user_input, on_tool=None):
        ferramentas_usadas = set()

        def avisar_ferramenta(nome, status):
            if on_tool and nome not in ferramentas_usadas:
                on_tool(nome, status)

        def marcar_ferramenta_usada(nome):
            if nome not in ferramentas_usadas:
                ferramentas_usadas.add(nome)

        def avisar_pensando():
            if on_tool:
                on_tool("", "thinking")

        if precisa_telemetria(user_input):
            avisar_ferramenta("get_system_status", "using")
            self.conversation.append({
                "role": "system",
                "content": self.telemetry_context()
            })
            avisar_ferramenta("get_system_status", "used")
            marcar_ferramenta_usada("get_system_status")

        self.conversation.append({
            "role": "user",
            "content": user_input
        })

        avisar_pensando()
        response = llm(
            messages=self.conversation,
            tools=[telemetria.get_system_status]
        )

        if isinstance(response, str):
            return response

        message = response.message
        self.conversation.append(message)

        tool_calls = getattr(message, "tool_calls", None)
        if not tool_calls:
            return response.message.content

        for tool_call in tool_calls:
            tool_name = tool_call.function.name
            if tool_name not in self.tools:
                continue

            avisar_ferramenta(tool_name, "using")
            result = self.tools[tool_name]()
            avisar_ferramenta(tool_name, "used")
            marcar_ferramenta_usada(tool_name)
            self.conversation.append({
                "role": "tool",
                "content": str(result)
            })

        avisar_pensando()
        final_response = llm(messages=self.conversation)

        if isinstance(final_response, str):
            return final_response

        self.conversation.append(final_response.message)
        return final_response.message.content

    def analyze(self, pergunta_usuario):
        return self.answer(pergunta_usuario)
