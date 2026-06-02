
TEMPERATURA_MAXIMA = 65
BATERIA_BAIXA = 20
BATERIA_CRITICA = 5
LATENCIA_ALTA = 900
THROUGHPUT_BAIXO = 35
SAUDE_ANTENA_BAIXA = 80
BEAM_STEERING_ERRO = 7


def avaliar(dados, incluir_normal=True):
    alertas = []

    if dados["temperatura"] > TEMPERATURA_MAXIMA:
        alertas.append({
            "tipo": "temperature",
            "severidade": "critica",
            "mensagem": "Temperatura acima do limite seguro do transponder."
        })

    if dados["bateria"] < BATERIA_BAIXA:
        alertas.append({
            "tipo": "power",
            "severidade": "alta",
            "mensagem": "Bateria baixa. Modo economia deve permanecer ativo."
        })

    if dados["bateria"] < BATERIA_CRITICA:
        alertas.append({
            "tipo": "power",
            "severidade": "critica",
            "mensagem": "Bateria em nivel critico."
        })

    if dados["latencia"] > LATENCIA_ALTA:
        alertas.append({
            "tipo": "communication",
            "severidade": "alta",
            "mensagem": "Latencia uplink alta, podendo prejudicar a comunicacao dos usuarios."
        })

    if dados["throughput"] < THROUGHPUT_BAIXO:
        alertas.append({
            "tipo": "communication",
            "severidade": "alta",
            "mensagem": "Throughput do feixe abaixo do esperado."
        })

    if dados["saude_antena"] < SAUDE_ANTENA_BAIXA:
        alertas.append({
            "tipo": "antenna",
            "severidade": "media",
            "mensagem": "Saude da antena phased-array abaixo do ideal."
        })

    if dados["beam_steering"] > BEAM_STEERING_ERRO:
        alertas.append({
            "tipo": "beam",
            "severidade": "media",
            "mensagem": "Erro de beam steering acima do normal."
        })

    if incluir_normal and not alertas:
        alertas.append({
            "tipo": "operation",
            "severidade": "normal",
            "mensagem": "Parametros principais dentro do esperado."
        })

    return alertas
