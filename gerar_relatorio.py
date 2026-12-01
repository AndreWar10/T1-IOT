"""Gera o relatorio tecnico (PDF) do projeto Camara Fria IoT."""
import math
from pathlib import Path

from PIL import Image as PILImage
from reportlab.graphics.shapes import Drawing, Line, PolyLine, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Flowable, Image, KeepTogether, PageBreak, Paragraph, Preformatted,
    SimpleDocTemplate, Spacer, Table, TableStyle,
)

BASE = Path(__file__).parent
PRINTS = BASE / "prints"
SAIDA = BASE / "Relatorio_Camara_Fria_IoT.pdf"

ALUNO = "André Guerra Santos"
PROFESSOR = "Marcio Maestrelo Funes"
DISCIPLINA = "IoT – Internet das Coisas"
CURSO = "Desenvolvimento de Software Multiplataforma"
DATA = "Franca, novembro de 2026"
FACULDADE = "Fatec Franca"

# ---------------------------------------------------------------- fontes
FONTES = Path("C:/Windows/Fonts")
pdfmetrics.registerFont(TTFont("Corpo", str(FONTES / "segoeui.ttf")))
pdfmetrics.registerFont(TTFont("Corpo-Bold", str(FONTES / "segoeuib.ttf")))
pdfmetrics.registerFont(TTFont("Corpo-Italic", str(FONTES / "segoeuii.ttf")))
pdfmetrics.registerFont(TTFont("Corpo-Light", str(FONTES / "segoeuil.ttf")))
pdfmetrics.registerFont(TTFont("Arial", str(FONTES / "arial.ttf")))
pdfmetrics.registerFont(TTFont("Arial-Bold", str(FONTES / "arialbd.ttf")))
pdfmetrics.registerFont(TTFont("Consolas", str(FONTES / "consola.ttf")))
pdfmetrics.registerFontFamily("Corpo", normal="Corpo", bold="Corpo-Bold",
                              italic="Corpo-Italic", boldItalic="Corpo-Bold")

AZUL_ESCURO = colors.HexColor("#0E2A47")
AZUL = colors.HexColor("#1F5FAD")
CIANO = colors.HexColor("#4FB3E8")
LARANJA = colors.HexColor("#D9731A")
VERDE = colors.HexColor("#2E8B57")
CINZA = colors.HexColor("#5A6472")
TEXTO = colors.HexColor("#1E2630")
FUNDO = colors.HexColor("#F2F6FB")
BORDA = colors.HexColor("#C9D4E3")

st = {
    "h1": ParagraphStyle("h1", fontName="Corpo-Bold", fontSize=16, leading=21,
                         textColor=AZUL_ESCURO, spaceBefore=4, spaceAfter=2),
    "h2": ParagraphStyle("h2", fontName="Corpo-Bold", fontSize=11.5, leading=15,
                         textColor=AZUL, spaceBefore=10, spaceAfter=4),
    "p": ParagraphStyle("p", fontName="Corpo", fontSize=10.5, leading=16,
                        alignment=TA_JUSTIFY, spaceAfter=7, textColor=TEXTO),
    "leg": ParagraphStyle("leg", fontName="Corpo-Italic", fontSize=8.8, leading=12,
                          textColor=CINZA, spaceAfter=12),
    "cel": ParagraphStyle("cel", fontName="Corpo", fontSize=9.3, leading=12.5, textColor=TEXTO),
    "celm": ParagraphStyle("celm", fontName="Consolas", fontSize=8.8, leading=12.5,
                           textColor=AZUL_ESCURO),
    "celb": ParagraphStyle("celb", fontName="Corpo-Bold", fontSize=9.3, leading=12.5,
                           textColor=colors.white),
    "code": ParagraphStyle("code", fontName="Consolas", fontSize=7.2, leading=9, textColor=TEXTO),
}

LARGURA_UTIL = A4[0] - 4.4 * cm
MONO = "<font face='Consolas' color='#0E2A47'>%s</font>"


def p(texto, estilo="p"):
    return Paragraph(texto, st[estilo])


class Titulo(Flowable):
    """Titulo de secao com numero destacado e fio abaixo."""

    def __init__(self, numero, texto):
        super().__init__()
        self.numero, self.texto = numero, texto
        self.width, self.height = LARGURA_UTIL, 34

    def draw(self):
        c = self.canv
        if self.numero:
            c.setFillColor(AZUL)
            c.roundRect(0, 10, 24, 24, 4, fill=1, stroke=0)
            c.setFillColor(colors.white)
            c.setFont("Corpo-Bold", 13)
            c.drawCentredString(12, 16.5, self.numero)
            x = 34
        else:
            x = 0
        c.setFillColor(AZUL_ESCURO)
        c.setFont("Corpo-Bold", 16)
        c.drawString(x, 15, self.texto)
        c.setStrokeColor(BORDA)
        c.setLineWidth(0.8)
        c.line(0, 2, self.width, 2)


def secao(numero, texto):
    return [Titulo(numero, texto), Spacer(1, 10)]


def tabela(cabecalho, linhas, larguras, mono_col=None):
    dados = [[Paragraph(c, st["celb"]) for c in cabecalho]]
    for linha in linhas:
        dados.append([Paragraph(str(c), st["celm"] if i == mono_col else st["cel"])
                      for i, c in enumerate(linha)])
    t = Table(dados, colWidths=larguras, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), AZUL_ESCURO),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, FUNDO]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, BORDA),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def figura(nome, legenda, largura=LARGURA_UTIL, altura_max=11 * cm):
    caminho = PRINTS / nome
    if not caminho.exists():
        return [p(f"<i>[imagem ausente: {nome}]</i>", "leg")]
    w, h = PILImage.open(caminho).size
    escala = min(largura / w, altura_max / h)
    img = Image(str(caminho), width=w * escala, height=h * escala)
    moldura = Table([[img]], colWidths=[w * escala + 8])
    moldura.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.6, BORDA),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    moldura.hAlign = "CENTER"
    leg = ParagraphStyle("legc", parent=st["leg"], alignment=1)
    return [KeepTogether([moldura, Spacer(1, 5), Paragraph(legenda, leg)])]


# ---------------------------------------------------------------- diagrama
def seta(d, x1, y1, x2, y2, cor, tracejada=False, largura=1.4):
    ln = Line(x1, y1, x2, y2, strokeColor=cor, strokeWidth=largura)
    if tracejada:
        ln.strokeDashArray = [4, 3]
    d.add(ln)
    ang = math.atan2(y2 - y1, x2 - x1)
    tam = 6
    pts = [x2, y2,
           x2 - tam * math.cos(ang - 0.4), y2 - tam * math.sin(ang - 0.4),
           x2 - tam * math.cos(ang + 0.4), y2 - tam * math.sin(ang + 0.4)]
    d.add(Polygon(pts, fillColor=cor, strokeColor=cor))


def caixa(d, x, y, w, h, titulo, linhas, cor_borda=AZUL, fundo=FUNDO):
    d.add(Rect(x, y, w, h, rx=5, ry=5, fillColor=fundo, strokeColor=cor_borda, strokeWidth=1.2))
    topo = y + h - 13
    d.add(String(x + w / 2, topo, titulo, fontName="Arial-Bold", fontSize=8.2,
                 textAnchor="middle", fillColor=TEXTO))
    for i, linha in enumerate(linhas):
        d.add(String(x + w / 2, topo - 11 - i * 9.5, linha, fontName="Arial", fontSize=6.8,
                     textAnchor="middle", fillColor=CINZA))


def diagrama_arquitetura():
    W, H = LARGURA_UTIL, 255
    d = Drawing(W, H)
    n, gap = 6, 10
    bw = (W - (n - 1) * gap) / n
    by, bh = 150, 72
    xs = [i * (bw + gap) for i in range(n)]
    blocos = [
        ("Sensores", ["DHT22 (temp./umid.)", "chave deslizante", "(sensor de porta)"]),
        ("ESP32 (Wokwi)", ["lê os sensores", "aplica as regras", "cliente MQTT"]),
        ("Wi-Fi / Internet", ["rede Wokwi-GUEST", "TCP/IP"]),
        ("Broker MQTT", ["Blynk.Cloud", "ny3.blynk.cloud", "porta 1883"]),
        ("Dashboard Blynk", ["medidores, LEDs,", "gráfico, botão", "e slider"]),
        ("Usuário", ["responsável pela", "câmara fria", "(web / celular)"]),
    ]
    for x, (t, ls) in zip(xs, blocos):
        caixa(d, x, by, bw, bh, t, ls)

    y_up = by + bh - 22
    for i in range(n - 1):
        seta(d, xs[i] + bw, y_up, xs[i + 1], y_up, AZUL)
    y_dn = by + 16
    for i in range(1, n - 1):
        seta(d, xs[i + 1], y_dn, xs[i] + bw, y_dn, LARANJA, tracejada=True)

    d.add(String(xs[1] + bw / 2, by + bh + 22,
                 "Dados (uplink):  ds/Temperatura,  ds/Umidade,  ds/Porta,  ds/Compressor,  ds/Alarme",
                 fontName="Arial-Bold", fontSize=7.6, fillColor=AZUL))
    seta(d, xs[1] + bw / 2, by + bh + 14, xs[4] + bw / 2, by + bh + 14, AZUL, largura=1)
    d.add(String(xs[2], by - 16,
                 "Comandos (downlink):  downlink/ds/Luz,  downlink/ds/Setpoint",
                 fontName="Arial-Bold", fontSize=7.6, fillColor=LARANJA))

    ay, ah = 18, 56
    caixa(d, 0, ay, 2 * bw + gap, ah, "Atuadores automáticos",
          ["(regra de negócio no ESP32)", "Relé → compressor de refrigeração", "Buzzer → alarme sonoro"],
          cor_borda=VERDE, fundo=colors.HexColor("#EAF6EF"))
    ax2 = 2 * (bw + gap)
    caixa(d, ax2, ay, 2 * bw + gap, ah, "Atuador manual",
          ["(botão no dashboard Blynk)", "LED amarelo → luz interna da câmara"],
          cor_borda=LARANJA, fundo=colors.HexColor("#FDF1E6"))
    cx = xs[1] + bw / 2
    seta(d, cx, by, cx - bw * 0.5, ay + ah, VERDE)
    d.add(PolyLine([cx + 10, by, cx + 10, by - 34, ax2 + bw, by - 34, ax2 + bw, ay + ah + 6],
                   strokeColor=LARANJA, strokeWidth=1.4, strokeDashArray=[4, 3]))
    seta(d, ax2 + bw, ay + ah + 8, ax2 + bw, ay + ah, LARANJA)

    lx, ly = xs[4] + 4, ay + ah - 10
    for i, (cor, tr, txt) in enumerate([
        (AZUL, False, "dados dos sensores"),
        (LARANJA, True, "comandos do usuário"),
        (VERDE, False, "acionamento automático"),
    ]):
        yy = ly - i * 15
        seta(d, lx, yy, lx + 22, yy, cor, tracejada=tr, largura=1.2)
        d.add(String(lx + 28, yy - 3, txt, fontName="Arial", fontSize=7.3, fillColor=CINZA))
    return d


# ---------------------------------------------------------------- paginas
def capa(c, doc):
    W, H = A4
    c.saveState()
    # faixa superior
    c.setFillColor(AZUL_ESCURO)
    c.rect(0, H - 13 * cm, W, 13 * cm, fill=1, stroke=0)
    c.setFillColor(AZUL)
    c.rect(0, H - 13 * cm, W, 0.35 * cm, fill=1, stroke=0)
    # padrao discreto de "sinal" no canto
    c.setStrokeColor(colors.HexColor("#1C4A78"))
    c.setLineWidth(1.4)
    for r in (2.2, 3.4, 4.6, 5.8):
        c.arc(W - 3.5 * cm - r * cm, H - 4 * cm - r * cm, W - 3.5 * cm + r * cm,
              H - 4 * cm + r * cm, startAng=200, extent=70)
    c.setFillColor(CIANO)
    c.circle(W - 3.5 * cm, H - 4 * cm, 0.25 * cm, fill=1, stroke=0)

    x = 2.2 * cm
    c.setFillColor(colors.white)
    c.setFont("Corpo-Bold", 12)
    c.drawString(x, H - 2.2 * cm, FACULDADE.upper())
    c.setFillColor(CIANO)
    c.setFont("Corpo-Bold", 10)
    c.drawString(x, H - 4.2 * cm, "RELATÓRIO TÉCNICO  |  PROJETO DE IOT")
    c.setFillColor(colors.white)
    c.setFont("Corpo-Bold", 34)
    c.drawString(x, H - 6.2 * cm, "Câmara Fria")
    c.drawString(x, H - 7.6 * cm, "Inteligente")
    c.setFont("Corpo-Light", 13.5)
    c.setFillColor(colors.HexColor("#C9DDF2"))
    c.drawString(x, H - 9.0 * cm, "Monitoramento e controle de armazenamento refrigerado")
    c.drawString(x, H - 9.7 * cm, "com ESP32, MQTT e Blynk IoT")

    # chips de tecnologia
    cx, cy = x, H - 11.4 * cm
    c.setFont("Corpo-Bold", 9)
    for chip in ("Wokwi", "ESP32", "MQTT", "Blynk IoT"):
        w = c.stringWidth(chip, "Corpo-Bold", 9) + 18
        c.setFillColor(colors.HexColor("#1C4A78"))
        c.roundRect(cx, cy, w, 18, 9, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.drawCentredString(cx + w / 2, cy + 5.5, chip)
        cx += w + 8

    # bloco de identificacao
    y = 9.5 * cm
    itens = [("Aluno", ALUNO), ("Professor", PROFESSOR), ("Disciplina", DISCIPLINA),
             ("Curso", CURSO)]
    c.setStrokeColor(BORDA)
    c.setLineWidth(0.8)
    for rotulo, valor in itens:
        c.setFillColor(CINZA)
        c.setFont("Corpo", 9)
        c.drawString(x, y + 14, rotulo.upper())
        c.setFillColor(TEXTO)
        c.setFont("Corpo-Bold", 13)
        c.drawString(x, y - 2, valor)
        c.line(x, y - 9, W - x, y - 9)
        y -= 1.65 * cm
    c.setFillColor(CINZA)
    c.setFont("Corpo", 10)
    c.drawString(x, 2.2 * cm, DATA)
    c.restoreState()


def paginas_internas(c, doc):
    W, H = A4
    c.saveState()
    c.setFillColor(AZUL_ESCURO)
    c.rect(0, H - 0.45 * cm, W, 0.45 * cm, fill=1, stroke=0)
    c.setFont("Corpo", 8.5)
    c.setFillColor(CINZA)
    c.drawString(2.2 * cm, H - 1.3 * cm, "Câmara Fria Inteligente")
    c.drawRightString(W - 2.2 * cm, H - 1.3 * cm, f"{DISCIPLINA}  |  {ALUNO}")
    c.setStrokeColor(BORDA)
    c.setLineWidth(0.5)
    c.line(2.2 * cm, 1.6 * cm, W - 2.2 * cm, 1.6 * cm)
    c.drawRightString(W - 2.2 * cm, 1.05 * cm, str(doc.page))
    c.drawString(2.2 * cm, 1.05 * cm, f"{FACULDADE}  |  {CURSO}")
    c.restoreState()


# ---------------------------------------------------------------- conteudo
def montar():
    s = [Spacer(1, 1), PageBreak()]

    # ---------------- 1
    s += secao("1", "Descrição do problema e objetivo")
    s += [
        p("Câmaras frias são usadas para guardar alimentos perecíveis, vacinas e medicamentos, "
          "produtos que precisam ficar numa faixa estreita de temperatura, normalmente entre "
          "2 °C e 8 °C. Em muitos restaurantes, mercados e postos de saúde essa conferência ainda "
          "é feita olhando o termômetro algumas vezes ao dia. Se a porta fica entreaberta ou o "
          "compressor falha durante a noite, o problema só aparece na manhã seguinte, quando o "
          "estoque já pode estar perdido. Além do prejuízo, existe o risco sanitário de usar um "
          "produto que saiu da temperatura correta."),
        p("A solução atende quem depende de armazenamento refrigerado no dia a dia: donos e "
          "gerentes de restaurantes e mercados, responsáveis por cozinhas industriais, farmácias "
          "e salas de vacina da rede pública, além de pequenos produtores."),
        p("O objetivo do projeto é monitorar continuamente a temperatura, a umidade e o estado "
          "da porta da câmara, controlar o compressor de forma automática para manter a "
          "temperatura no valor desejado (setpoint) e disparar um alarme quando houver risco ao "
          "produto. O responsável acompanha tudo e pode agir à distância pelo dashboard do Blynk."),
        p("A IoT resolve justamente a parte que hoje depende de alguém ir até a câmara. O ESP32 "
          "envia as leituras a cada 2 segundos para a nuvem, onde ficam disponíveis no navegador "
          "ou no celular, junto com o histórico, útil em uma fiscalização sanitária ou para "
          "entender falhas que se repetem. As decisões críticas, como ligar o compressor e soar o "
          "alarme, são tomadas no próprio dispositivo e continuam funcionando mesmo que ninguém "
          "esteja olhando o painel. Pelo dashboard, o usuário ainda consegue acender a luz interna "
          "e ajustar o setpoint de forma remota."),
        PageBreak(),
    ]

    # ---------------- 2
    s += secao("2", "Desenho da arquitetura IoT")
    s += [
        p("A figura abaixo mostra o caminho completo da informação, dos sensores até o usuário, e "
          "o caminho de volta dos comandos enviados pelo dashboard até os atuadores."),
        Spacer(1, 4), diagrama_arquitetura(),
        p("Figura 1 – Arquitetura da solução.", "leg"),
        p("Envio dos dados", "h2"),
        p("O ESP32 lê o DHT22 e a chave da porta a cada 2 segundos, aplica as regras de negócio "
          "e aciona o relé e o buzzer quando necessário. Em seguida publica os valores no broker "
          "MQTT do Blynk.Cloud (" + MONO % "ny3.blynk.cloud:1883" + "), usando a rede Wi-Fi do "
          "simulador. O Blynk relaciona cada tópico a um datastream e atualiza os widgets do "
          "dashboard."),
        p("Envio dos comandos", "h2"),
        p("O caminho inverso acontece quando o usuário interage com o dashboard. Ao ligar o "
          "interruptor da luz ou mover o slider do setpoint, o Blynk publica a mensagem em um "
          "tópico de downlink. Como o ESP32 está inscrito em " + MONO % "downlink/#" + ", ele "
          "recebe o comando na hora e acende o LED ou atualiza o setpoint usado pela regra do "
          "compressor."),
        PageBreak(),
    ]

    # ---------------- 3
    s += secao("3", "Tópicos MQTT utilizados")
    s += [
        p("A comunicação usa a API MQTT do próprio Blynk.Cloud, com a biblioteca PubSubClient "
          "no ESP32. Nessa API o nome do tópico vem do nome do datastream cadastrado no template, "
          "por isso os datastreams foram nomeados de acordo com o contexto da câmara fria."),
        tabela(["Tópico MQTT", "Direção", "Pino", "Finalidade"], [
            ["ds/Temperatura", "ESP32 → Blynk", "V0", "Envio da temperatura interna da câmara (°C), lida do DHT22"],
            ["ds/Umidade", "ESP32 → Blynk", "V1", "Envio da umidade relativa (%) lida do DHT22"],
            ["ds/Porta", "ESP32 → Blynk", "V2", "Estado da porta (1 = aberta, 0 = fechada)"],
            ["ds/Compressor", "ESP32 → Blynk", "V3", "Estado do compressor, definido pela regra automática"],
            ["ds/Alarme", "ESP32 → Blynk", "V5", "Estado do alarme (porta aberta por mais de 20 s ou temperatura acima de 10 °C)"],
            ["downlink/ds/Luz", "Blynk → ESP32", "V4", "Controle manual da luz interna pelo botão do dashboard"],
            ["downlink/ds/Setpoint", "Blynk → ESP32", "V6", "Ajuste remoto da temperatura alvo usada pela regra do compressor"],
            ["get/ds", "ESP32 → Blynk", "–", "Ao conectar, pede os últimos valores de Luz e Setpoint para sincronizar"],
        ], [4.1 * cm, 2.7 * cm, 1.2 * cm, LARGURA_UTIL - 8.0 * cm], mono_col=0),
        Spacer(1, 6),
        p("Parâmetros da conexão", "h2"),
        tabela(["Parâmetro", "Valor"], [
            ["Broker", "ny3.blynk.cloud (servidor regional da conta Blynk)"],
            ["Porta", "1883 (MQTT sobre TCP)"],
            ["Usuário", "device (valor fixo da API MQTT do Blynk)"],
            ["Senha", "Auth Token do dispositivo “Camara Fria 01” (omitido no relatório)"],
            ["Client ID", "camara-fria-&lt;MAC do ESP32&gt;"],
            ["Assinatura", "downlink/# (recebe todos os comandos do dashboard)"],
            ["Keep-alive", "45 s"],
        ], [3.6 * cm, LARGURA_UTIL - 3.6 * cm]),
        PageBreak(),
    ]

    # ---------------- 4
    s += secao("4", "Prints do Wokwi")
    s += figura("wokwi_circuito.jpg",
                "Figura 2 – Protótipo no Wokwi: ESP32 DevKit-C, DHT22, chave deslizante (porta), "
                "módulo relé (compressor), buzzer (alarme) e LED com resistor de 220 Ω (luz interna).",
                altura_max=11 * cm)
    s += [p("Conexões", "h2"),
          tabela(["Componente", "Pino do componente", "Pino do ESP32"], [
              ["DHT22", "VCC / SDA / GND", "3V3 / GPIO15 / GND"],
              ["Chave deslizante (porta)", "comum / extremo 1 / extremo 3", "GPIO4 / GND / 3V3"],
              ["Módulo relé (compressor)", "VCC / GND / IN", "5V / GND / GPIO26"],
              ["Buzzer (alarme)", "+ / −", "GPIO27 / GND"],
              ["LED amarelo (luz) + resistor 220 Ω", "ânodo (via resistor) / cátodo", "GPIO18 / GND"],
          ], [5.2 * cm, 5.2 * cm, LARGURA_UTIL - 10.4 * cm]),
          PageBreak()]
    s += figura("wokwi_serial.jpg",
                "Figura 3 – Simulação em execução: compressor ligado (LED do relé aceso), luz "
                "interna acesa e buzzer tocando. No Monitor Serial aparecem o comando "
                "downlink/ds/Luz = 1 vindo do dashboard e o alarme disparado quando a temperatura "
                "passou de 10 °C.",
                altura_max=12 * cm)
    s.append(PageBreak())

    # ---------------- 5
    s += secao("5", "Prints do dashboard Blynk")
    s += figura("blynk_dashboard.jpg",
                "Figura 4 – Dashboard do dispositivo “Camara Fria 01” em tempo real, com a "
                "temperatura em 12,5 °C: compressor e alarme acionados pela regra e luz interna "
                "ligada pelo botão.",
                altura_max=11 * cm)
    s += [p("Elementos do dashboard", "h2"),
          tabela(["Widget", "Datastream", "Função"], [
              ["Interruptor “Luz interna (manual)”", "Luz (V4)", "Controle manual do atuador 2 (LED)"],
              ["Medidor “Temperatura”", "Temperatura (V0)", "Temperatura atual da câmara (−10 a 40 °C)"],
              ["Medidor radial “Umidade”", "Umidade (V1)", "Umidade relativa atual (%)"],
              ["Slider “Setpoint (°C)”", "Setpoint (V6)", "Temperatura alvo da regra (2 a 10 °C)"],
              ["LED “Porta aberta”", "Porta (V2)", "Indica porta aberta"],
              ["LED “Compressor (auto)”", "Compressor (V3)", "Mostra o acionamento automático do compressor"],
              ["LED vermelho “Alarme (auto)”", "Alarme (V5)", "Indica situação de risco ao produto"],
              ["Gráfico “Histórico da câmara”", "V0 e V1", "Histórico de temperatura e umidade"],
          ], [5.2 * cm, 3.3 * cm, LARGURA_UTIL - 8.5 * cm]),
          PageBreak()]
    s += figura("blynk_datastreams.jpg",
                "Figura 5 – Datastreams do template “Camara Fria” (pinos virtuais V0 a V6). Os nomes "
                "cadastrados aqui formam os tópicos MQTT.",
                altura_max=10 * cm)
    s.append(PageBreak())

    # ---------------- 6
    s += secao("6", "Descrição dos componentes utilizados")
    s += [
        tabela(["Componente", "Função", "Como é utilizado"], [
            ["ESP32 DevKit-C V4", "Microcontrolador com Wi-Fi",
             "Lê os sensores, executa as regras, aciona os atuadores e conversa com o Blynk via "
             "MQTT (biblioteca PubSubClient) pela rede Wokwi-GUEST."],
            ["DHT22", "Sensor de temperatura e umidade",
             "Mede a temperatura e a umidade internas (GPIO15). No Wokwi os valores são ajustados "
             "manualmente para simular as variações."],
            ["Chave deslizante", "Sensor de porta (no lugar de um reed switch)",
             "Nível alto no GPIO4 indica porta aberta. É usada na regra do alarme."],
            ["Módulo relé", "Atuador 1 (automático)",
             "Representa a contatora do compressor (GPIO26), ligada e desligada pela regra com "
             "histerese."],
            ["Buzzer", "Atuador automático complementar",
             "Alarme sonoro (GPIO27) para temperatura acima de 10 °C ou porta aberta por mais de 20 s."],
            ["LED amarelo + resistor 220 Ω", "Atuador 2 (manual)",
             "Representa a iluminação interna (GPIO18), comandada pelo botão do dashboard. O "
             "resistor limita a corrente do LED."],
            ["Blynk IoT (Blynk.Cloud)", "Plataforma em nuvem e broker MQTT",
             "Recebe e guarda os dados, hospeda o dashboard e envia os comandos do usuário ao "
             "dispositivo."],
            ["Wokwi", "Simulador de hardware",
             "Ambiente onde o circuito foi montado e o firmware foi executado, com acesso à internet."],
        ], [3.8 * cm, 3.6 * cm, LARGURA_UTIL - 7.4 * cm]),
        Spacer(1, 4),
        p("Regras de negócio", "h2"),
        p("A regra principal controla o compressor com histerese: ele liga quando a temperatura "
          "passa de setpoint + 1 °C e só desliga quando cai abaixo de setpoint − 1 °C. Com o "
          "setpoint padrão de 5 °C, o compressor liga acima de 6 °C e desliga abaixo de 4 °C. Essa "
          "faixa evita que ele fique ligando e desligando sem parar, o que reduziria sua vida útil."),
        p("A segunda regra cuida do alarme, que dispara quando a temperatura passa de 10 °C ou "
          "quando a porta fica aberta por mais de 20 segundos. A luz interna é controlada apenas "
          "pelo botão do dashboard, e o setpoint pode ser alterado a qualquer momento pelo slider; "
          "ao reconectar, o ESP32 pede ao Blynk o último valor configurado."),
        KeepTogether([
            p("Testes realizados", "h2"),
            tabela(["Ação na simulação", "Resultado observado"], [
                ["Iniciar a simulação", "ESP32 conecta ao Wi-Fi e ao broker; dispositivo aparece “Online” no Blynk"],
                ["DHT22 em 4 °C e 85 %", "Medidores mostram 4 °C e 85 %; compressor desligado"],
                ["Ligar “Luz interna” no Blynk", "ESP32 recebe downlink/ds/Luz = 1 e acende o LED amarelo"],
                ["DHT22 em 8 °C", "Compressor (relé) liga e o LED “Compressor” acende no dashboard"],
                ["DHT22 em 12 °C", "Buzzer toca e o LED vermelho “Alarme” acende no dashboard"],
                ["DHT22 de volta a 4 °C", "Alarme desliga; o compressor só desliga abaixo de 4 °C (histerese)"],
            ], [5.2 * cm, LARGURA_UTIL - 5.2 * cm]),
        ]),
    ]

    # ---------------- anexo
    s += [PageBreak()] + secao("", "Anexo – Código-fonte do firmware (sketch.ino)")
    codigo = (BASE / "sketch.ino").read_text(encoding="utf-8")
    codigo = codigo.replace(
        codigo.split('#define BLYNK_AUTH_TOKEN')[1].split('"')[1], "SEU_AUTH_TOKEN")
    s.append(Preformatted(codigo, st["code"]))
    return s


if __name__ == "__main__":
    doc = SimpleDocTemplate(str(SAIDA), pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm,
                            topMargin=2.1 * cm, bottomMargin=2.1 * cm,
                            title="Câmara Fria Inteligente – Relatório Técnico", author=ALUNO,
                            subject=DISCIPLINA)
    doc.build(montar(), onFirstPage=capa, onLaterPages=paginas_internas)
    print("PDF gerado:", SAIDA)
