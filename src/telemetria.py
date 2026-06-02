import random
import time

from src import alertas


stats = {
    "latencia": 330,
    "throughput": 80,
    "saude_antena": 96,
    "beam_steering": 2,
}

temp = {
    "temperature": 36,
    "max_Temperature": alertas.TEMPERATURA_MAXIMA,
    "min_Temperature": -10
}

power = {
    "battery_Power": 67,
    "consumption": 5,
    "solar_Gen": 20
}

economy = {
    "active": False
}

clock = {
    "hora_anterior": -1,
    "dia_anterior": 0,
    "hora": 0,
    "dia": 1
}

alertas_ativos = set()
cenarios_validos = {"normal", "power", "thermal", "link", "antenna"}


def get_system_status():
    """Retorna o estado atual do sistema monitorado."""
    return {
        "latencia": stats["latencia"],
        "throughput": stats["throughput"],
        "saude_antena": stats["saude_antena"],
        "beam_steering": stats["beam_steering"],
        "temperatura": temp["temperature"],
        "bateria": power["battery_Power"],
        "consumo": power["consumption"],
        "geracao_solar": power["solar_Gen"],
        "hora": clock["hora"],
        "dia": clock["dia"]
    }


def calcular_energia_solar():
    if clock["hora"] < 6 or clock["hora"] > 18:
        return 0
    if 6 <= clock["hora"] <= 12:
        return (clock["hora"] - 6) * 5
    return (18 - clock["hora"]) * 5


def calcular_temperatura():
    temp_base = 20
    if 10 <= clock["hora"] <= 16:
        temp_base += 30

    return temp_base + random.randint(-5, 10)


def aplicar_anomalia_natural():
    ciclo = clock["dia"] % 5

    if ciclo == 1 and clock["hora"] == 10:
        temp["temperature"] = 72
    elif ciclo == 2 and clock["hora"] == 4:
        stats["latencia"] = 980
    elif ciclo == 3 and clock["hora"] == 8:
        stats["throughput"] = 28
    elif ciclo == 4 and clock["hora"] == 13:
        stats["beam_steering"] = 8
    elif ciclo == 0 and clock["hora"] == 2:
        power["battery_Power"] = 12
        stats["latencia"] = 980
        stats["throughput"] = 32


def nova_hora():
    power["solar_Gen"] = calcular_energia_solar()
    temp["temperature"] = calcular_temperatura()
    stats["latencia"] = random.randint(100, 800)
    stats["throughput"] = random.randint(55, 120)
    stats["beam_steering"] = random.randint(0, 5)

    power["battery_Power"] += power["solar_Gen"] - power["consumption"]
    power["battery_Power"] = max(0, min(100, power["battery_Power"]))
    aplicar_anomalia_natural()

    if power["battery_Power"] < alertas.BATERIA_BAIXA:
        power["consumption"] = 2
        if not economy["active"]:
            stats["latencia"] = max(stats["latencia"], 980)
            stats["throughput"] = min(stats["throughput"], 32)
            economy["active"] = True
    else:
        power["consumption"] = 5
        economy["active"] = False

    return novos_alertas()


def novo_dia():
    stats["saude_antena"] = max(70, stats["saude_antena"] - 1)


def novos_alertas():
    eventos = []
    alertas_atualizados = set()
    tipos_automaticos = {"power", "temperature", "antenna", "communication", "beam"}

    for alerta in alertas.avaliar(get_system_status(), incluir_normal=False):
        if alerta["tipo"] not in tipos_automaticos:
            continue

        assinatura = (alerta["tipo"], alerta["mensagem"])
        alertas_atualizados.add(assinatura)

        if assinatura not in alertas_ativos:
            eventos.append(assinatura)

    alertas_ativos.clear()
    alertas_ativos.update(alertas_atualizados)

    return eventos


def estado_normal():
    stats["latencia"] = 330
    stats["throughput"] = 90
    stats["saude_antena"] = 96
    stats["beam_steering"] = 2
    temp["temperature"] = 36
    power["battery_Power"] = 67
    power["consumption"] = 5
    economy["active"] = False


def aplicar_cenario(nome):
    nome = nome.lower().strip()

    if nome not in cenarios_validos:
        return None

    estado_normal()
    alertas_ativos.clear()

    if nome == "normal":
        pass
    elif nome == "power":
        power["battery_Power"] = 12
        power["consumption"] = 2
        stats["latencia"] = 980
        stats["throughput"] = 32
    elif nome == "thermal":
        temp["temperature"] = 72
    elif nome == "link":
        stats["latencia"] = 980
        stats["throughput"] = 28
        stats["beam_steering"] = 8
    elif nome == "antenna":
        stats["saude_antena"] = 78

    return novos_alertas()


def start_simulation(on_alert=None):
    while True:
        if clock["dia"] != clock["dia_anterior"]:
            clock["dia_anterior"] = clock["dia"]
            novo_dia()

        if clock["hora"] != clock["hora_anterior"]:
            eventos = nova_hora()
            clock["hora_anterior"] = clock["hora"]

            if on_alert and eventos:
                on_alert(eventos)

        clock["hora"] += 1

        if clock["hora"] >= 24:
            clock["hora"] = 0
            clock["dia"] += 1

        time.sleep(1)
