# Gera o site estatico (index.html, paginas de condicoes, sitemap, robots, 404).
# Uso:  python tools/build.py
# Para trocar o endereco (ex.: dominio proprio) altere BASE e rode de novo.
import json, os, shutil, datetime
from html import escape
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://ricarddo33.github.io/site-marcella-fisioterapia/"
TODAY = datetime.date.today().isoformat()
import hashlib


def _h(f):
    return hashlib.md5(open(os.path.join(ROOT, f), "rb").read()).hexdigest()[:8]


ASSET_V = {"style.css": _h("style.css"), "app.js": _h("app.js")}

NAME = "Marcella Fernandes Motta"
PHONE_DISPLAY = "(21) 98419-8884"
PHONE_INTL = "+55 21 98419-8884"
WA = "5521984198884"
CREFITO = "CREFITO-2 165495-F"
IG = "https://www.instagram.com/marcellaf_fisioterapia/"
MAPS = "https://www.google.com/maps/place/Fisioterapeuta+Marcella+Fernandes+Motta/data=!4m3!3m2!1s0x2a912c10c8610b45:0x75cccb339618fa2b!12e1"
REVIEW_LINK = "https://www.google.com/maps/place//data=!4m3!3m2!1s0x2a912c10c8610b45:0x75cccb339618fa2b!12e1?source=g.page.m.kd._&laa=lu-desktop-review-solicitation"
OG_IMAGE = BASE + "imagens/marcella.jpg"
LOGO = BASE + "imagens/logo.jpg"


REVIEW_LINK_H = REVIEW_LINK.replace("&", "&amp;")


def wa(msg):
    from urllib.parse import quote
    return f"https://wa.me/{WA}?text={quote(msg)}"


WA_GENERIC = wa("Olá, Marcella! Vi seu site e gostaria de agendar uma avaliação de fisioterapia domiciliar.")

WA_ICON = '<svg class="ico" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.04 2a9.9 9.9 0 0 0-8.4 15.1L2 22l5-1.6A9.9 9.9 0 1 0 12.04 2Zm0 18.1a8.2 8.2 0 0 1-4.2-1.15l-.3-.18-3 .97.98-2.9-.2-.31a8.2 8.2 0 1 1 6.72 3.57Zm4.5-6.1c-.25-.12-1.46-.72-1.69-.8-.23-.08-.39-.12-.56.12-.16.25-.64.8-.78.97-.14.16-.29.18-.54.06a6.7 6.7 0 0 1-3.3-2.9c-.25-.43.25-.4.72-1.33.08-.16.04-.3-.02-.43-.06-.12-.56-1.35-.76-1.85-.2-.48-.4-.42-.56-.43h-.47c-.16 0-.43.06-.65.3-.23.25-.87.85-.87 2.07s.9 2.4 1.02 2.57c.12.16 1.75 2.67 4.24 3.75 1.58.68 2.2.74 3 .62.49-.07 1.46-.6 1.67-1.17.2-.58.2-1.07.14-1.17-.06-.1-.23-.16-.48-.28Z"/></svg>'


# ---------------------------------------------------------------- imagens
def optimize_images():
    img = os.path.join(ROOT, "imagens")
    orig = os.path.join(img, "originais")
    os.makedirs(orig, exist_ok=True)
    for f in sorted(os.listdir(img)):
        p = os.path.join(img, f)
        if not (os.path.isfile(p) and f.lower().endswith(".jpg")) or f in ("marcella.jpg", "marcella-sentada.jpg", "logo.jpg"):
            continue
        keep = os.path.join(orig, f)
        if not os.path.exists(keep):
            shutil.copy2(p, keep)
        im = Image.open(keep).convert("RGB")
        w = 900
        if im.width > w:
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(p, "JPEG", quality=80, optimize=True, progressive=True)


def _logo_png(src, out, color, pad=0.06):
    import numpy as np
    im = Image.open(src).convert("RGB")
    a = np.asarray(im).astype(float)
    bg = np.array([112, 134, 111], dtype=float)
    d = np.sqrt(((a - bg) ** 2).sum(axis=2))
    alpha = np.clip(d / (d.max() * 0.78), 0, 1)
    ys, xs = np.where(alpha > 0.12)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    px, py = int((x1 - x0) * pad), int((y1 - y0) * pad)
    y0, x0 = max(0, y0 - py), max(0, x0 - px)
    y1, x1 = min(im.height, y1 + py), min(im.width, x1 + px)
    rgba = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = color
    rgba[..., 3] = (alpha[y0:y1, x0:x1] * 255).astype(np.uint8)
    out_im = Image.fromarray(rgba, "RGBA")
    h = 160 if "horizontal" not in out and "selo" not in out else 260
    out_im = out_im.resize((round(out_im.width * h / out_im.height), h), Image.LANCZOS)
    out_im.save(out, optimize=True)


def prepare_assets():
    img = os.path.join(ROOT, "imagens")
    orig = os.path.join(img, "originais")
    light, dark = (243, 247, 241), (47, 74, 55)
    for name, src in [("monograma", "logo-monograma.jpeg"), ("selo", "logo-selo.jpeg"), ("horizontal", "logo-horizontal.jpeg")]:
        _logo_png(os.path.join(orig, src), os.path.join(img, f"logo-{name}-claro.png"), light)
        _logo_png(os.path.join(orig, src), os.path.join(img, f"logo-{name}-escuro.png"), dark)
    # fotos
    for out, src, w in [("marcella.jpg", "foto-consultorio-em-pe.jpeg", 900), ("marcella-sentada.jpg", "foto-consultorio-sentada.jpeg", 900)]:
        im = Image.open(os.path.join(orig, src)).convert("RGB")
        if im.width > w:
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(os.path.join(img, out), "JPEG", quality=82, optimize=True, progressive=True)
    # logo para dados estruturados e icones (monograma sobre o verde da marca)
    sq = Image.open(os.path.join(orig, "logo-selo.jpeg")).convert("RGB").crop((340, 340, 1260, 1260)).resize((512, 512), Image.LANCZOS)
    sq.save(os.path.join(img, "logo.jpg"), "JPEG", quality=88, optimize=True)
    mono = Image.open(os.path.join(orig, "logo-monograma.jpeg")).convert("RGB").crop((300, 560, 1300, 1260))
    side = 1000
    icon = Image.new("RGB", (side, side), (112, 134, 111))
    icon.paste(mono, (0, (side - mono.height) // 2))
    icon.resize((192, 192), Image.LANCZOS).save(os.path.join(ROOT, "favicon.png"), optimize=True)
    icon.resize((180, 180), Image.LANCZOS).save(os.path.join(ROOT, "apple-touch-icon.png"), optimize=True)


def dims(name):
    im = Image.open(os.path.join(ROOT, "imagens", name))
    return im.width, im.height


def img_tag(name, alt, cls="", lazy=True, extra=""):
    w, h = dims(name)
    return (f'<img src="{{P}}imagens/{name}" alt="{escape(alt)}" width="{w}" height="{h}"'
            f'{" class=" + chr(34) + cls + chr(34) if cls else ""}'
            f'{" loading=" + chr(34) + "lazy" + chr(34) + " decoding=" + chr(34) + "async" + chr(34) if lazy else " fetchpriority=" + chr(34) + "high" + chr(34)} {extra}>')


# ---------------------------------------------------------------- layout
NAV = [("#condicoes", "Atendimento"), ("#teste", "Teste"), ("#sobre", "Sobre mim"), ("#avaliacoes", "Avaliações"), ("#duvidas", "Dúvidas")]

COND = [
    ("prevencao-de-quedas", "Prevenção de quedas", "Equilíbrio, força e marcha para andar com segurança e evitar fraturas."),
    ("parkinson", "Parkinson", "Mobilidade, equilíbrio e independência para quem convive com a doença."),
    ("alzheimer", "Alzheimer", "Preservar a mobilidade e a segurança no dia a dia, com apoio à família."),
    ("osteoporose", "Osteoporose", "Fortalecer músculos e melhorar o equilíbrio para proteger os ossos."),
    ("sarcopenia", "Sarcopenia", "Recuperar e manter a força muscular que se perde com o envelhecimento."),
]


def head(title, desc, canon, extra_ld, og_type="website"):
    ld = "".join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False, separators=(",", ":"))}</script>\n' for o in extra_ld)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{canon}">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'sha256-qOhFsq0QMV2REqNwk5hGH5bZE9SkX6gt6yeyKdYPv+U='; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-src https://www.instagram.com; base-uri 'self'; form-action 'none'; object-src 'none'; upgrade-insecure-requests">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="author" content="{NAME}">
<meta name="geo.region" content="BR-RJ">
<meta name="geo.placename" content="Rio de Janeiro">
<meta name="theme-color" content="#2F4A37">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="{NAME} · Fisioterapia domiciliar">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{OG_IMAGE}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{{P}}fonts/nunito-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{{P}}fonts/fraunces-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" type="image/png" sizes="192x192" href="{{P}}favicon.png">
<link rel="apple-touch-icon" href="{{P}}apple-touch-icon.png">
<link rel="stylesheet" href="{{P}}style.css?v={ASSET_V['style.css']}">
<script>document.documentElement.classList.add("js")</script>
{ld}</head>
<body>
<a class="skip" href="#conteudo">Ir para o conteúdo</a>
"""


def header():
    links = "".join(f'<a href="{{H}}{h}">{t}</a>' for h, t in NAV)
    return f"""<header class="top">
  <div class="wrap">
    <a class="logo" href="{{H}}#inicio" aria-label="{NAME}, página inicial"><img class="mark" src="{{P}}imagens/logo-monograma-escuro.png" alt="" width="60" height="34" aria-hidden="true"><span>{NAME}</span><img class="wordmark" src="{{P}}imagens/logo-horizontal-escuro.png" alt="" width="806" height="260" aria-hidden="true"></a>
    <nav aria-label="Principal">{links}<a class="btn" href="{WA_GENERIC}" target="_blank" rel="noopener">Agendar</a></nav>
  </div>
</header>
"""


def footer():
    cl = "".join(f'<li><a href="{{P}}{s}/">{t}</a></li>' for s, t, _ in COND)
    return f"""<footer class="site">
  <div class="wrap">
    <div class="cols">
      <div>
        <img class="flogo" src="{{P}}imagens/logo-horizontal-escuro.png" alt="{NAME}, fisioterapeuta" width="806" height="260" loading="lazy">
        <p>Fisioterapeuta. Fisioterapia domiciliar para idosos na Zona Sul do Rio de Janeiro.<br>{CREFITO}</p>
      </div>
      <div>
        <h4>Atendimento</h4>
        <ul>{cl}</ul>
      </div>
      <div>
        <h4>Contato</h4>
        <ul>
          <li><a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp {PHONE_DISPLAY}</a></li>
          <li><a href="{IG}" target="_blank" rel="noopener">Instagram @marcellaf_fisioterapia</a></li>
          <li><a href="{MAPS}" target="_blank" rel="noopener">Perfil no Google</a></li>
        </ul>
      </div>
    </div>
    <div class="legal"><span>© {datetime.date.today().year} {NAME} · Fisioterapeuta · {CREFITO}</span><span><a href="{{P}}privacidade/">Política de privacidade</a> · As informações do site são educativas e não substituem consulta ou avaliação individual.</span></div>
  </div>
</footer>
<a class="btn wa" href="{WA_GENERIC}" target="_blank" rel="noopener" aria-label="Falar pelo WhatsApp">{WA_ICON}WhatsApp</a>
<script src="{{P}}app.js?v={ASSET_V['app.js']}" defer></script>
</body>
</html>
"""


def finish(html, depth):
    P = "../" * depth
    H = P if depth else ""
    return html.replace("{P}", P).replace("{H}", H)


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def faq_html(items):
    return "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in items)


# ---------------------------------------------------------------- dados
FAQ_HOME = [
    ("Em quais bairros você atende?", "Atendo na Zona Sul do Rio de Janeiro. Fale comigo pelo WhatsApp para confirmar se o seu bairro está na área de atendimento."),
    ("O que é fisioterapia domiciliar e quando ela é indicada?", "É o atendimento fisioterapêutico feito na casa do paciente. É indicada para idosos com dificuldade para caminhar, levantar ou se locomover, com risco de quedas, ou em recuperação após cirurgia ou internação, sempre conforme a avaliação clínica."),
    ("Preciso ter equipamentos em casa?", "Não. Na avaliação inicial combinamos o que será usado em cada atendimento, de acordo com a necessidade do paciente e o ambiente da casa."),
    ("Quem pode ser atendido?", "Idosos com limitações funcionais, pessoas com risco de quedas, pacientes após internação e pacientes oncológicos, sempre respeitando a condição clínica e os objetivos do cuidado."),
    ("Você atende por indicação médica?", "Sim. Estou disponível para avaliações domiciliares e para encaminhamentos de médicos e de outros profissionais de saúde, com comunicação com a equipe assistencial quando pertinente."),
    ("A fisioterapia ajuda a prevenir quedas em idosos?", "Sim. O treino de equilíbrio, coordenação, força e marcha reduz fatores de risco para quedas. Ele diminui o risco, mas não o elimina, por isso também orientamos adaptações na casa."),
    ("Como funcionam valores, frequência e formas de pagamento?", "Dependem de cada caso. Fale comigo pelo WhatsApp que explico valores, formas de pagamento e a frequência indicada depois de entender a necessidade do paciente."),
]

REVIEWS = [
    ("Ida Kottler", "2 anos atrás", "A fisioterapeuta Marcella foi fundamental na recuperação da minha mãe no pós-operatório da fratura do fêmur. É uma profissional muito competente, dedicada e comprometida com o tratamento e com foco no resultado além de motivar o paciente o que o estimula a dar o seu melhor."),
    ("Ricardo", "5 meses atrás", "Gostei muito do atendimento da Marcella, muito atenciosa. Cuidou mt bem da minha lesao no tornozelo, excelente fisioterapeuta."),
    ("Felipe Macedo Junior Macedo", "avaliação recente", "Excelente profissional que alia aos vastos conhecimentos técnicos, a sua dedicação o entusiasmo, o alto astral, a capacidade de motivar pacientes e a sua presenca muito agradável. No ano passado, muito contribuiu.para a minha recuperação…"),
]

VIDEOS = [
    ("DM_GwZrRgOh", "Circuito para idoso", "Equilíbrio e marcha com cones e degraus"),
    ("DCtyZkAxiBK", "Treino de marcha com andador", "Equilíbrio, controle postural e troca de passos"),
    ("DMvPAepsdw6", "Atividades de vida diária aos 90 anos", "Mais independência no dia a dia"),
]

PAGES = {
    "prevencao-de-quedas": dict(
        title="Prevenção de quedas em idosos | Fisioterapia em casa no RJ",
        desc="Fisioterapia domiciliar para prevenir quedas em idosos na Zona Sul do Rio: treino de equilíbrio, força e marcha, e orientações para uma casa mais segura.",
        h1="Prevenção de quedas em idosos: fisioterapia em casa na Zona Sul do Rio",
        lead="Cair não precisa fazer parte do envelhecimento. Em muitos casos, a queda tem causas que podem ser identificadas e trabalhadas: força, equilíbrio, marcha e o próprio ambiente da casa.",
        wa=wa("Olá, Marcella! Li sua página sobre prevenção de quedas e gostaria de agendar uma avaliação para um familiar."),
        sections=[
            ("Sinais de que o risco de queda pode estar alto", "ul", [
                "A pessoa caiu ou quase caiu nos últimos meses.",
                "Anda com insegurança, arrasta os pés ou se apoia em paredes e móveis.",
                "Tem dificuldade para levantar da cama, da cadeira ou do vaso sanitário.",
                "Sente fraqueza nas pernas ou se cansa com facilidade.",
                "Evita sair de casa por medo de cair.",
            ]),
            ("Como a fisioterapia ajuda", "p", [
                "O atendimento começa com uma avaliação de força, equilíbrio, marcha e transferências (como sentar e levantar). A partir dela, monto um plano individual, adequado à condição clínica e ao ambiente da casa.",
            ]),
            (None, "ul", [
                "Treino de equilíbrio e coordenação, em diferentes posições e com obstáculos seguros.",
                "Fortalecimento muscular, principalmente das pernas, essencial para a estabilidade.",
                "Treino de marcha, com ou sem bengala e andador.",
                "Exercício de levantar e sentar, adaptado a cada paciente, para ganhar força e autonomia.",
                "Orientações à família sobre como acompanhar e estimular a pessoa no dia a dia.",
            ]),
            ("Como deixar a casa mais segura", "ul", [
                "Retire tapetes soltos, que causam escorregões.",
                "Instale barras de apoio no banheiro, nos corredores e ao lado da cama.",
                "Mantenha boa iluminação em todos os cômodos, com interruptores de fácil acesso.",
                "Evite desníveis, fios soltos, objetos pontiagudos e móveis com cantos vivos.",
            ]),
            ("Por que fazer em casa", "p", [
                "É na própria casa que a maioria das quedas acontece. No atendimento domiciliar, o treino acontece no mesmo piso, no mesmo corredor e nos mesmos móveis da rotina do paciente, o que torna os exercícios mais úteis e mais seguros. Também evita o deslocamento para uma clínica, que pode ser difícil para quem tem pouca mobilidade.",
            ]),
        ],
        faq=[
            ("A fisioterapia realmente previne quedas?", "O treino de equilíbrio, força e marcha reduz fatores de risco para quedas. Ele diminui o risco, mas não o elimina, por isso a avaliação também considera o ambiente e a orientação à família."),
            ("Quando procurar um fisioterapeuta?", "Após uma queda, ao notar insegurança para andar, dificuldade para levantar ou fraqueza nas pernas. Também vale buscar a prevenção antes que o problema apareça."),
            ("Serve para quem já usa andador ou bengala?", "Sim. O treino de marcha e de equilíbrio é adaptado ao dispositivo de apoio e ajuda a usá-lo com mais segurança."),
        ],
    ),
    "parkinson": dict(
        title="Fisioterapia para Parkinson em casa | Zona Sul do Rio",
        desc="Fisioterapia domiciliar para pessoas com doença de Parkinson na Zona Sul do Rio: mobilidade, equilíbrio, força e redução do risco de quedas.",
        h1="Fisioterapia para Parkinson em casa, na Zona Sul do Rio",
        lead="A doença de Parkinson afeta o sistema nervoso e pode causar tremores, rigidez muscular e dificuldade de movimento. A fisioterapia é uma grande aliada para manter a mobilidade e a independência.",
        wa=wa("Olá, Marcella! Li sua página sobre fisioterapia para Parkinson e gostaria de agendar uma avaliação."),
        sections=[
            ("Como o Parkinson pode afetar o movimento", "ul", [
                "Tremores e rigidez muscular.",
                "Lentidão e dificuldade para iniciar movimentos, como dar o primeiro passo.",
                "Alterações de equilíbrio e da forma de andar.",
                "Maior risco de quedas.",
                "Perda de força e de condicionamento por redução da atividade.",
            ]),
            ("Como a fisioterapia ajuda", "ul", [
                "Melhorar a mobilidade e o equilíbrio.",
                "Reduzir o risco de quedas.",
                "Manter a força muscular.",
                "Promover maior independência nas atividades do dia a dia, como levantar, virar na cama e caminhar pela casa.",
            ]),
            ("Atendimento em casa", "p", [
                "Cada sessão é personalizada de acordo com as necessidades do paciente, trazendo mais segurança e autonomia. Em casa, treinamos as atividades reais da rotina, no ambiente onde elas acontecem, e orientamos a família sobre como estimular e acompanhar a pessoa.",
                "O trabalho é complementar ao acompanhamento médico, e existe comunicação com a equipe de saúde quando for pertinente.",
            ]),
        ],
        faq=[
            ("A fisioterapia substitui o tratamento médico do Parkinson?", "Não. Ela complementa o acompanhamento médico e a medicação, com foco em movimento, equilíbrio, força e funcionalidade."),
            ("Em que fase da doença a fisioterapia pode ser feita?", "Pode ser indicada em diferentes fases. A avaliação define os objetivos de cada momento, e o plano é ajustado conforme a evolução."),
            ("Quem tem dificuldade para sair de casa pode fazer?", "Sim. O atendimento domiciliar evita o deslocamento e permite treinar no ambiente onde a pessoa vive."),
        ],
    ),
    "alzheimer": dict(
        title="Fisioterapia para idosos com Alzheimer | Atendimento em casa",
        desc="Fisioterapia domiciliar para idosos com Alzheimer no Rio de Janeiro: preservar a mobilidade, reduzir o risco de quedas e apoiar a família no dia a dia.",
        h1="Fisioterapia para idosos com Alzheimer, em casa",
        lead="A doença de Alzheimer afeta a memória e também a capacidade física, o que compromete as atividades do dia a dia. A fisioterapia ajuda a preservar a mobilidade e a segurança, com conforto para o paciente.",
        wa=wa("Olá, Marcella! Li sua página sobre fisioterapia para Alzheimer e gostaria de conversar sobre o atendimento."),
        sections=[
            ("Como o Alzheimer pode afetar o corpo", "ul", [
                "Perda gradual de força e de condicionamento, por redução da atividade.",
                "Alterações de equilíbrio e da forma de andar.",
                "Maior risco de quedas.",
                "Dificuldade em atividades de vida diária, como levantar, vestir-se e caminhar.",
            ]),
            ("O papel da fisioterapia", "ul", [
                "Preservar a mobilidade.",
                "Reduzir o risco de quedas.",
                "Promover mais conforto e qualidade de vida.",
                "Ajudar o paciente a manter a independência por mais tempo.",
                "Contribuir para a saúde cognitiva e o bem-estar, por meio do movimento regular.",
            ]),
            ("Atendimento em casa", "p", [
                "O ambiente familiar traz mais segurança e evita o estresse do deslocamento, que costuma ser difícil para quem tem Alzheimer. Os exercícios são simples, com rotina previsível e adaptados ao momento de cada dia, com movimentos que o paciente consegue realizar com conforto.",
                "A família e os cuidadores recebem orientações para estimular a mobilidade e para adaptar a casa.",
            ]),
        ],
        faq=[
            ("A fisioterapia melhora a memória?", "Ela não trata a doença nem substitui o acompanhamento médico. O principal objetivo é preservar a função física. O movimento regular pode contribuir para a saúde cognitiva e para o bem-estar."),
            ("E se o paciente não colaborar com os exercícios?", "As sessões são adaptadas ao momento e ao ritmo de cada dia, com atividades simples e respeito aos limites do paciente."),
            ("A família participa do atendimento?", "Sim. Familiares e cuidadores recebem orientações para dar continuidade ao estímulo no dia a dia e para deixar a casa mais segura."),
        ],
    ),
    "osteoporose": dict(
        title="Fisioterapia para osteoporose em idosos | Atendimento em casa",
        desc="Fisioterapia domiciliar para osteoporose no Rio de Janeiro: fortalecimento muscular, equilíbrio e prevenção de quedas para reduzir o risco de fraturas.",
        h1="Fisioterapia para osteoporose em idosos, no conforto de casa",
        lead="A osteoporose é uma condição silenciosa: os ossos perdem densidade e o risco de fraturas aumenta. A fisioterapia ajuda a fortalecer os músculos, melhorar o equilíbrio e evitar quedas.",
        wa=wa("Olá, Marcella! Li sua página sobre fisioterapia para osteoporose e gostaria de agendar uma avaliação."),
        sections=[
            ("Por que prevenir a queda é tão importante", "p", [
                "Com os ossos mais frágeis, uma queda pode causar fratura, principalmente de fêmur, punho e coluna. Por isso, o foco da fisioterapia é reduzir o risco de queda e preservar a autonomia, além de fortalecer a musculatura que protege e sustenta o corpo.",
            ]),
            ("Como a fisioterapia ajuda", "ul", [
                "Fortalecimento muscular, ajustado à condição de cada pessoa.",
                "Treino de equilíbrio e de marcha para evitar quedas.",
                "Orientações sobre postura e movimentos seguros no dia a dia.",
                "Adaptações do ambiente da casa.",
                "Progressão gradual, respeitando os limites e a orientação médica.",
            ]),
            ("E depois de uma fratura?", "p", [
                "A fisioterapia também é importante na reabilitação após cirurgias e fraturas, como as de fêmur: recuperar força, mobilidade e confiança para voltar às atividades. Fazer isso em casa evita o deslocamento durante a recuperação.",
            ]),
        ],
        faq=[
            ("Posso fazer exercício com osteoporose?", "Sim, com avaliação e orientação profissional. Os exercícios são escolhidos conforme o grau da doença, a condição clínica e a liberação médica."),
            ("A fisioterapia substitui a medicação e o acompanhamento médico?", "Não. Ela complementa o tratamento médico, com foco em força, equilíbrio, mobilidade e prevenção de quedas."),
            ("Serve para quem já sofreu fratura?", "Sim. A reabilitação ajuda a recuperar a função e a reduzir o risco de uma nova queda."),
        ],
    ),
    "sarcopenia": dict(
        title="Sarcopenia em idosos: fisioterapia para recuperar a força",
        desc="Fisioterapia domiciliar para sarcopenia, a perda de massa muscular no envelhecimento, na Zona Sul do Rio: fortalecimento, equilíbrio e mais autonomia.",
        h1="Sarcopenia em idosos: fisioterapia para recuperar e manter a força",
        lead="A sarcopenia é a perda progressiva de massa muscular que ocorre com o envelhecimento. Ela afeta a força, a mobilidade e a qualidade de vida, e a boa notícia é que pode ser combatida e prevenida com fortalecimento muscular.",
        wa=wa("Olá, Marcella! Li sua página sobre sarcopenia e gostaria de agendar uma avaliação de fisioterapia em casa."),
        sections=[
            ("Sinais de perda de força muscular", "ul", [
                "Dificuldade para levantar de uma cadeira ou do sofá.",
                "Fraqueza nas pernas e nos braços.",
                "Cansaço fácil em atividades simples.",
                "Caminhar mais devagar do que antes.",
                "Dificuldade para subir escadas, e quedas.",
            ]),
            ("Como a fisioterapia ajuda", "ul", [
                "Exercícios de fortalecimento progressivos, planejados para as necessidades e possibilidades de cada paciente.",
                "Treino de equilíbrio e de marcha para ganhar segurança.",
                "Exercícios funcionais, como levantar e sentar, para manter a independência no dia a dia.",
                "Fortalecimento da panturrilha, importante para o equilíbrio, a postura e a circulação nas pernas.",
            ]),
            ("Atendimento em casa", "p", [
                "O plano respeita os limites de cada pessoa e valoriza cada conquista. Em casa, os exercícios usam objetos e espaços da própria rotina, o que facilita manter a regularidade, essencial para ganhar e preservar força.",
                "Hábitos como boa hidratação e alimentação adequada, com orientação de nutricionista e do médico, complementam o trabalho.",
            ]),
        ],
        faq=[
            ("A sarcopenia tem cura?", "É uma condição que pode ser prevenida e combatida com exercício regular e acompanhamento. O objetivo é recuperar e manter força e funcionalidade."),
            ("Com que frequência são os atendimentos?", "A frequência é definida na avaliação, de acordo com a condição clínica, os objetivos e a rotina do paciente."),
            ("Quem tem mais de 80 anos pode treinar força?", "Sim. Os exercícios são adaptados à idade, à condição clínica e à liberação médica, e a progressão é gradual."),
        ],
    ),
}


# ---------------------------------------------------------------- JSON-LD
def ld_business():
    return {
        "@context": "https://schema.org",
        "@type": ["Physiotherapy", "LocalBusiness"],
        "@id": BASE + "#negocio",
        "name": f"{NAME} · Fisioterapia domiciliar",
        "url": BASE,
        "image": OG_IMAGE,
        "logo": LOGO,
        "description": "Fisioterapia domiciliar para idosos na Zona Sul do Rio de Janeiro: prevenção de quedas, mobilidade, equilíbrio e reabilitação.",
        "telephone": PHONE_INTL,
        "medicalSpecialty": "PhysicalTherapy",
        "address": {"@type": "PostalAddress", "addressLocality": "Rio de Janeiro", "addressRegion": "RJ", "addressCountry": "BR"},
        "areaServed": [{"@type": "AdministrativeArea", "name": "Zona Sul do Rio de Janeiro"}, {"@type": "City", "name": "Rio de Janeiro"}],
        "knowsAbout": ["Fisioterapia domiciliar", "Fisioterapia geriátrica", "Prevenção de quedas", "Doença de Parkinson", "Doença de Alzheimer", "Osteoporose", "Sarcopenia", "Fisioterapia respiratória", "Fisioterapia em UTI"],
        "sameAs": [IG, MAPS],
        "employee": {"@id": BASE + "#marcella"},
    }


def ld_person():
    return {
        "@context": "https://schema.org",
        "@type": "Person",
        "@id": BASE + "#marcella",
        "name": NAME,
        "jobTitle": "Fisioterapeuta",
        "image": OG_IMAGE,
        "telephone": PHONE_INTL,
        "url": BASE,
        "sameAs": [IG],
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "UNI-IBMR"},
        "hasCredential": {"@type": "EducationalOccupationalCredential", "credentialCategory": "license", "name": CREFITO},
        "knowsAbout": ["Fisioterapia em UTI", "Fisioterapia cardiorrespiratória", "Risco de quedas em idosos"],
        "worksFor": {"@id": BASE + "#negocio"},
    }


def ld_website():
    return {"@context": "https://schema.org", "@type": "WebSite", "@id": BASE + "#site", "url": BASE, "name": f"{NAME} · Fisioterapia domiciliar", "inLanguage": "pt-BR"}


def ld_breadcrumb(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}


# ---------------------------------------------------------------- home
def build_home():
    star = "★★★★★"
    cond_cards = "".join(
        f'<a class="card reveal d{i % 4 + 1}" href="{{P}}{s}/"><span class="n">{i + 1:02d}</span><h3>{t}</h3><p>{d}</p><span class="more">Saiba mais <span aria-hidden="true">→</span></span></a>'
        for i, (s, t, d) in enumerate(COND))
    cond_cards += (f'<a class="card reveal d1" href="{wa("Olá, Marcella! Gostaria de saber se você atende o caso de um familiar. ")}" target="_blank" rel="noopener">'
                   '<span class="n">06</span><h3>Pós-internação e oncológicos</h3><p>Recuperação funcional após internação, cirurgia ou tratamento, com conforto e segurança.</p><span class="more">Conversar no WhatsApp <span aria-hidden="true">→</span></span></a>')
    revs = "".join(
        f'<blockquote class="rev reveal d{i + 1}"><span class="st" aria-label="5 estrelas">{star}</span><p>“{escape(t)}”</p><footer><b>{escape(n)}</b> · {escape(w)} · avaliação no Google</footer></blockquote>'
        for i, (n, w, t) in enumerate(REVIEWS))
    vids = "".join(
        f'<div class="vid reveal d{i + 1}"><button type="button" data-id="{vid}" data-title="{escape(t)}"><span class="t">{escape(t)}</span><span class="s">{escape(s)}</span></button></div>'
        for i, (vid, t, s) in enumerate(VIDEOS))
    gal = "".join(
        f'<figure class="reveal d{i + 1}">{img_tag(f, a)}<figcaption>{escape(c)}</figcaption></figure>'
        for i, (f, a, c) in enumerate([
            ("formatura.jpg", "Marcella Fernandes Motta na formatura em Fisioterapia, com o diploma nas mãos", "Formatura em Fisioterapia, 2011."),
            ("certificado-instituto-beta.jpg", "Marcella segurando o certificado de um curso do Instituto Beta", "Certificado de curso no Instituto Beta, julho de 2025."),
            ("curso-reabilitair.jpg", "Marcella com a equipe de professoras durante curso do Reabilitair", "Curso presencial com a equipe do Reabilitair, junho de 2025."),
            ("atuacao-hospitalar.jpg", "Marcella de jaleco e máscara em plantão hospitalar", "Atuação hospitalar: plantão como fisioterapeuta."),
            ("fortalecimento-halteres.jpg", "Exercício de fortalecimento com halter durante atendimento", "Fortalecer é cuidar da independência."),
        ]))
    areas = "".join(
        f'<div class="card reveal d{i + 1}"><span class="n">{i + 1:02d}</span><h3>{t}</h3><p>{d}</p></div>'
        for i, (t, d) in enumerate([
            ("Fortalecimento muscular", "Exercícios individualizados para manutenção ou recuperação da força."),
            ("Mobilidade e funcionalidade", "Treino de marcha, transferências e movimentos relacionados à rotina."),
            ("Equilíbrio e coordenação", "Exercícios voltados à estabilidade e à prevenção de quedas."),
            ("Fisioterapia respiratória", "Intervenções conforme avaliação e indicação clínica."),
        ]))
    para = "".join(
        f'<div class="card reveal d{i + 1}"><span class="n">{i + 1:02d}</span><h3>{t}</h3><p>{d}</p></div>'
        for i, (t, d) in enumerate([
            ("Idosos com limitações funcionais", "Dificuldade para caminhar, levantar, realizar transferências ou atividades do dia a dia."),
            ("Pessoas com risco de quedas", "Fraqueza muscular, alterações de equilíbrio ou insegurança ao caminhar."),
            ("Pacientes após internação", "Perda de mobilidade e condicionamento, conforme avaliação clínica."),
            ("Pacientes oncológicos", "Suporte funcional e conforto, respeitando a condição clínica e os objetivos do cuidado."),
        ]))
    steps = "".join(
        f'<li class="reveal d{i + 1}"><h3>{t}</h3><p>{d}</p></li>'
        for i, (t, d) in enumerate([
            ("Avaliação fisioterapêutica", "Identificação das necessidades, limitações e objetivos terapêuticos."),
            ("Plano individualizado", "Condutas adequadas à condição clínica e ao ambiente domiciliar."),
            ("Acompanhamento da evolução", "Reavaliações e ajustes conforme a resposta do paciente."),
            ("Cuidado integrado", "Orientações à família e comunicação com a equipe assistencial, quando pertinente."),
        ]))
    tl = "".join(
        f'<li><span class="year">{y}</span><h3>{t}</h3><p>{d}</p></li>' for y, t, d in [
            ("2011", "Formação em Fisioterapia", "Graduação no UNI-IBMR, no Rio de Janeiro."),
            ("Pós-graduação", "Fisioterapia em UTI", "INTERFISIO, com foco no cuidado de pacientes graves e na reabilitação funcional."),
            ("Atuação", "Hospital e domicílio", "Experiência na reabilitação dentro do hospital e em casa, com equipes multidisciplinares."),
            ("Atualização", "Cursos e capacitações", "Fisioterapia Cardiorrespiratória, avaliação e tratamento do risco de quedas em idosos e cursos presenciais em 2025."),
            ("Hoje", "Fisioterapia domiciliar", "Atendimento individual na casa do paciente, na Zona Sul do Rio de Janeiro."),
        ])

    title = "Fisioterapia domiciliar para idosos na Zona Sul do Rio"
    desc = "Fisioterapeuta há 15 anos, pós em UTI. Fisioterapia em casa para idosos na Zona Sul do Rio: prevenção de quedas, mobilidade e reabilitação. 5,0 no Google."
    body = f"""{head(title, desc, BASE, [ld_business(), ld_person(), ld_website(), faq_ld(FAQ_HOME)])}{header()}
<main id="conteudo">

<div class="hero" id="inicio">
  <svg class="sprig" viewBox="0 0 200 300" aria-hidden="true"><g fill="none" stroke="#F3F7F1" stroke-width="1.6" stroke-linecap="round"><path d="M100 295C92 200 108 110 100 10"/><path d="M99 240c-42-6-60-36-58-62 38 6 60 28 58 62z"/><path d="M101 200c40-8 58-38 56-62-38 6-58 28-56 62z"/><path d="M99 160c-38-6-54-32-52-56 34 6 54 26 52 56z"/><path d="M101 120c36-8 52-34 50-56-34 6-52 26-50 56z"/><path d="M100 80c-26-6-38-26-36-44 24 4 38 18 36 44z"/></g></svg>
  <svg class="wave" viewBox="0 0 1440 80" preserveAspectRatio="none" aria-hidden="true"><path d="M0 44C240 92 480 4 720 32s480 60 720 12V80H0z" fill="#FFFFFF"/></svg>
  <div class="wrap">
    <div>
      <span class="kicker">Fisioterapeuta · Zona Sul · Rio de Janeiro</span>
      <h1>Fisioterapia domiciliar para idosos na Zona Sul do Rio</h1>
      <p class="tag">Cuidado que acolhe. Movimento com propósito.</p>
      <p class="lead">Atendimento individualizado, no conforto de casa, para recuperar força, equilíbrio e independência. Com experiência hospitalar e domiciliar.</p>
      <ul class="badges">
        <li><span class="star" aria-hidden="true">★</span> 5,0 no Google</li>
        <li>15 anos de formada</li>
        <li>Pós-graduada em UTI</li>
        <li>{CREFITO}</li>
      </ul>
      <div class="btns">
        <a class="btn light" href="{WA_GENERIC}" target="_blank" rel="noopener">{WA_ICON}Agendar avaliação</a>
        <a class="btn ghost light" href="#teste">Fazer o teste rápido</a>
      </div>
    </div>
    <div class="portrait-wrap">
      {img_tag("marcella.jpg", "Marcella Fernandes Motta, fisioterapeuta, sorrindo em seu consultório", "portrait", lazy=False)}
      <div class="float a" aria-hidden="true"><div><b>15 anos</b>de profissão</div></div>
      <div class="float b" aria-hidden="true"><div><b>5,0 ★</b>no Google</div></div>
    </div>
  </div>
</div>

<div class="stats"><div class="wrap">
  <div class="stat"><b data-count="15">15</b><span>anos de formada</span></div>
  <div class="stat"><b data-count="5" data-dec="1">5,0</b><span>nota no Google</span></div>
  <div class="stat"><b data-count="16">16</b><span>avaliações no Google</span></div>
</div></div>

<section id="para-quem">
  <div class="wrap">
    <h2 class="reveal">Para quem é o atendimento</h2>
    <p class="lead reveal">Cada pessoa tem seu ritmo, e o cuidado deve respeitá-lo. O atendimento considera a condição clínica, a rotina e os objetivos de cada paciente.</p>
    <div class="grid">{para}</div>
  </div>
</section>

<section class="alt" id="condicoes">
  <div class="wrap">
    <h2 class="reveal">Condições que acompanho em casa</h2>
    <p class="lead reveal">Conheça como a fisioterapia domiciliar ajuda em cada situação, com sinais de alerta, objetivos e como é o atendimento.</p>
    <div class="grid">{cond_cards}</div>
  </div>
</section>

<section class="quiz-sec" id="teste">
  <div class="wrap center">
    <h2 class="reveal">Seu familiar precisa de fisioterapia?</h2>
    <p class="lead reveal">Responda 6 perguntas rápidas sobre sinais de alerta no movimento. Leva menos de um minuto.</p>
    <div class="quiz reveal" id="quiz" style="text-align:left">
      <div class="bar" aria-hidden="true"><i></i></div>
      <div class="qbody" aria-live="polite"><noscript>Ative o JavaScript para fazer o teste ou fale direto com a Marcella pelo <a href="{WA_GENERIC}">WhatsApp</a>.</noscript></div>
    </div>
  </div>
</section>

<section id="atuacao">
  <div class="wrap">
    <h2 class="reveal">Movimento para a vida cotidiana</h2>
    <p class="lead reveal">Áreas de atuação, sempre adaptadas à avaliação de cada paciente.</p>
    <div class="grid">{areas}</div>
  </div>
</section>

<section class="alt about" id="sobre">
  <div class="wrap">
    <figure class="reveal">
      {img_tag("marcella-sentada.jpg", "Marcella Fernandes Motta, fisioterapeuta, sorrindo sentada em seu consultório")}
      <figcaption>Marcella Fernandes Motta · Fisioterapeuta · {CREFITO}</figcaption>
    </figure>
    <div>
      <h2 class="reveal">Sobre mim</h2>
      <p class="reveal">Sou {NAME}, fisioterapeuta formada há 15 anos pelo UNI-IBMR, com pós-graduação em Fisioterapia em Unidade de Terapia Intensiva (UTI) pela INTERFISIO.</p>
      <p class="reveal">Tenho experiência em fisioterapia hospitalar e em atendimento domiciliar, com atualização em Fisioterapia Cardiorrespiratória e capacitação em avaliação e tratamento do risco de quedas em idosos.</p>
      <p class="reveal">Minha atuação é voltada à reabilitação funcional, com uma abordagem individualizada e humanizada, respeitando as necessidades de cada paciente.</p>
      <ol class="timeline">{tl}</ol>
    </div>
  </div>
</section>

<section id="galeria">
  <div class="wrap">
    <h2 class="reveal">Formação e atualização constante</h2>
    <p class="lead reveal">Estudo, cursos e a rotina de quem cuida de perto.</p>
    <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(220px,1fr))">{gal}</div>
  </div>
</section>

<section class="videos" id="videos">
  <div class="wrap">
    <h2 class="reveal">Veja o atendimento em movimento</h2>
    <p class="lead reveal">Exercícios reais, do perfil da Marcella no Instagram. Toque para assistir.</p>
    <div class="vgrid">{vids}</div>
    <p class="vnote">Ao tocar em um vídeo, você carrega conteúdo do Instagram, que pode usar cookies próprios (veja a <a href="{{P}}privacidade/">política de privacidade</a>). <a href="{IG}" target="_blank" rel="noopener">Ver todos os vídeos no Instagram</a>.</p>
  </div>
</section>

<section class="reviews" id="avaliacoes">
  <div class="wrap">
    <h2 class="reveal">O que dizem pacientes e familiares</h2>
    <div class="rhead reveal">
      <div class="score"><b>5,0</b><div><span class="st" aria-hidden="true">{star}</span><span>16 avaliações no Google</span></div></div>
      <div class="btns" style="margin:0"><a class="btn" href="{MAPS}" target="_blank" rel="noopener">Ver todas no Google</a><a class="btn ghost" href="{REVIEW_LINK_H}" target="_blank" rel="noopener">Deixar minha avaliação</a></div>
    </div>
    <div class="rgrid">{revs}</div>
    <p class="gnote">Avaliações públicas publicadas no Google. Trechos reproduzidos como estão no perfil.</p>
  </div>
</section>

<section class="alt" id="como-funciona">
  <div class="wrap">
    <h2 class="reveal">Um plano de cuidado para cada pessoa</h2>
    <p class="lead reveal">Do primeiro contato ao acompanhamento, tudo acontece de forma simples e sem sair de casa.</p>
    <ol class="steps">{steps}</ol>
  </div>
</section>

<section class="faq" id="duvidas">
  <div class="wrap">
    <h2 class="reveal">Perguntas frequentes</h2>
    {faq_html(FAQ_HOME)}
  </div>
</section>

<section class="contact" id="contato">
  <div class="wrap">
    <h2 class="reveal">Vamos conversar?</h2>
    <p class="reveal">Disponível para avaliações domiciliares e encaminhamentos de médicos e outros profissionais de saúde.</p>
    <div class="info">
      <div><strong>WhatsApp</strong><a href="https://wa.me/{WA}" target="_blank" rel="noopener">{PHONE_DISPLAY}</a></div>
      <div><strong>Onde atendo</strong>Na sua casa, na Zona Sul do Rio de Janeiro</div>
      <div><strong>Instagram</strong><a href="{IG}" target="_blank" rel="noopener">@marcellaf_fisioterapia</a></div>
    </div>
    <div class="btns">
      <a class="btn light" href="{WA_GENERIC}" target="_blank" rel="noopener">{WA_ICON}Agendar pelo WhatsApp</a>
      <a class="btn ghost light" href="{IG}" target="_blank" rel="noopener">Falar pelo Instagram</a>
    </div>
  </div>
</section>

</main>
{footer()}"""
    write("index.html", finish(body, 0))


# ---------------------------------------------------------------- paginas internas
def build_page(slug, p):
    url = BASE + slug + "/"
    secs = ""
    for h, kind, items in p["sections"]:
        if h:
            secs += f"<h2>{escape(h)}</h2>"
        if kind == "ul":
            secs += '<ul class="check">' + "".join(f"<li>{escape(i)}</li>" for i in items) + "</ul>"
        else:
            secs += "".join(f"<p>{escape(i)}</p>" for i in items)
    rel = "".join(f'<li><a href="{{P}}{s}/">{t}</a></li>' for s, t, _ in COND if s != slug)
    crumbs = [("Início", BASE), (p["h1"].split(":")[0].split(",")[0], url)]
    title = p["title"]
    body = f"""{head(title, p["desc"], url, [ld_business(), ld_breadcrumb(crumbs), faq_ld(p["faq"])])}{header()}
<main id="conteudo">
<div class="phero">
  <div class="wrap">
    <div class="crumbs" role="navigation" aria-label="Você está em"><a href="{{H}}">Início</a> › <a href="{{H}}#condicoes">Atendimento</a> › {escape(crumbs[1][0])}</div>
    <h1>{escape(p["h1"])}</h1>
    <p class="lead">{escape(p["lead"])}</p>
    <div class="btns"><a class="btn light" href="{p["wa"]}" target="_blank" rel="noopener">{WA_ICON}Agendar avaliação</a><a class="btn ghost light" href="{{H}}#teste">Fazer o teste rápido</a></div>
  </div>
</div>
<section>
  <div class="wrap article">
    <article>
      {secs}
      <h2>Perguntas frequentes</h2>
      <div class="faq">{faq_html(p["faq"])}</div>
      <p class="disclaimer">As informações desta página são educativas e não substituem consulta médica nem avaliação fisioterapêutica individual. Cada caso é avaliado individualmente.</p>
    </article>
    <aside class="aside">
      <div class="box dark">
        <h3>Atendimento em casa</h3>
        <p>Fisioterapia domiciliar na Zona Sul do Rio de Janeiro, com avaliação e plano individualizado.</p>
        <a class="btn light" href="{p["wa"]}" target="_blank" rel="noopener">{WA_ICON}Falar pelo WhatsApp</a>
      </div>
      <div class="box">
        <h3>{NAME}</h3>
        <p>Fisioterapeuta há 15 anos, pós-graduada em UTI. {CREFITO}.</p>
        <p style="margin:0"><b>5,0 ★</b> no Google · 16 avaliações</p>
      </div>
      <div class="box">
        <h3>Veja também</h3>
        <ul class="related">{rel}</ul>
      </div>
    </aside>
  </div>
</section>
</main>
{footer()}"""
    write(f"{slug}/index.html", finish(body, 1))


def build_privacy():
    url = BASE + "privacidade/"
    title = "Política de privacidade | " + NAME
    desc = "Como este site trata dados pessoais: não usa cookies de rastreamento, não guarda respostas do teste e só compartilha informações quando você escolhe falar pelo WhatsApp."
    sections = [
        ("Quem é responsável", [
            f"Este site é de {NAME}, fisioterapeuta ({CREFITO}). Para qualquer pedido sobre dados pessoais, fale pelo WhatsApp {PHONE_DISPLAY}.",
        ]),
        ("O que o site coleta", [
            "O site não tem formulário de cadastro, não usa cookies de publicidade nem de rastreamento e não usa ferramentas de estatística de visitas.",
            "As fontes e as imagens são hospedadas junto com o site, sem chamadas ao Google Fonts.",
        ]),
        ("Cookies", [
            "O site em si não grava cookies. Por isso não exibe aviso de cookies. Os únicos cookies possíveis vêm de serviços de terceiros que você escolhe abrir, descritos mais abaixo (vídeos do Instagram e WhatsApp).",
        ]),
        ("Teste \"Seu familiar precisa de fisioterapia?\"", [
            "As respostas ficam apenas no seu navegador e não são enviadas nem guardadas pelo site. Se você tocar em \"Enviar resultado para a Marcella\", o WhatsApp abre com uma mensagem pronta, que só é enviada se você decidir enviá-la.",
            "Atenção: as respostas descrevem a saúde e a mobilidade de uma pessoa. Se você enviar a mensagem, está compartilhando essas informações com a Marcella por vontade própria, para receber orientação e agendar uma avaliação. Envie apenas o que se sentir à vontade para compartilhar.",
        ]),
        ("Para que usamos os dados e em que base legal", [
            "A única finalidade é responder ao seu contato, esclarecer dúvidas e agendar uma avaliação fisioterapêutica, a pedido de quem escreve. A base legal é o seu consentimento ao enviar a mensagem e a realização de procedimentos preliminares a um atendimento que você solicitou (LGPD, art. 7º, incisos I e V; para dados de saúde, art. 11, inciso I).",
            "Os dados não são vendidos, não são usados para publicidade e não são compartilhados com outras empresas.",
        ]),
        ("Por quanto tempo guardamos", [
            "As mensagens ficam na conversa de WhatsApp da Marcella pelo tempo necessário para o atendimento e para o cumprimento de obrigações profissionais. Se você pedir exclusão, ela atende o pedido, ressalvados os registros que a lei ou as normas da profissão exigem manter.",
        ]),
        ("Serviços de terceiros", [
            "Ao tocar em um botão de WhatsApp, você sai do site e passa a seguir os termos e a política de privacidade do WhatsApp.",
            "Os vídeos só são carregados do Instagram depois que você toca neles. A partir desse momento, o Instagram pode usar cookies e coletar dados segundo a política dele. Links para o Instagram e para o perfil do Google também levam a sites de terceiros.",
            "O site é hospedado no GitHub Pages, que pode registrar dados técnicos de acesso, como o endereço IP, para fins de segurança e funcionamento.",
        ]),
        ("Seus direitos", [
            "Conforme a Lei Geral de Proteção de Dados (Lei 13.709/2018), você pode pedir confirmação de que tratamos seus dados, acesso, correção, anonimização ou exclusão, e a revogação do consentimento. Basta pedir pelo WhatsApp acima, e a resposta será dada em até 15 dias.",
            "Se achar que seus dados foram tratados de forma inadequada, você também pode reclamar à Autoridade Nacional de Proteção de Dados (ANPD).",
        ]),
        ("Atualizações", [
            f"Última atualização: {datetime.date.today().strftime('%d/%m/%Y')}. Se o site passar a usar outra ferramenta que trate dados pessoais, esta página será atualizada.",
        ]),
    ]
    secs = "".join(f"<h2>{escape(h)}</h2>" + "".join(f"<p>{escape(t)}</p>" for t in ps) for h, ps in sections)
    body = f"""{head(title, desc, url, [ld_breadcrumb([("Início", BASE), ("Política de privacidade", url)])])}{header()}
<main id="conteudo">
<div class="phero"><div class="wrap">
  <div class="crumbs" role="navigation" aria-label="Você está em"><a href="{{H}}">Início</a> › Política de privacidade</div>
  <h1>Política de privacidade</h1>
  <p class="lead">Este site foi feito para informar e facilitar o contato. Ele coleta o mínimo possível.</p>
</div></div>
<section><div class="wrap"><article style="max-width:760px">{secs}</article></div></section>
</main>
{footer()}"""
    write("privacidade/index.html", finish(body, 1))


def build_404():
    body = f"""{head("Página não encontrada | " + NAME, "Página não encontrada.", BASE, []).replace('<meta name="robots" content="index, follow, max-image-preview:large">', '<meta name="robots" content="noindex">')}{header()}
<main id="conteudo"><section><div class="wrap center"><h1 style="font-size:2.4rem">Página não encontrada</h1><p class="lead">O endereço não existe ou foi movido.</p><div class="btns" style="justify-content:center"><a class="btn" href="{{P}}">Voltar ao início</a></div></div></section></main>
{footer()}"""
    # 404 usa caminhos absolutos pois pode ser servida de qualquer profundidade
    write("404.html", body.replace("{P}", BASE).replace("{H}", BASE))


def build_seo_files():
    urls = [(BASE, "1.0")] + [(BASE + s + "/", "0.8") for s in PAGES] + [(BASE + "privacidade/", "0.3")]
    x = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u, pr in urls:
        x += f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>\n"
    x += "</urlset>\n"
    write("sitemap.xml", x)
    write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /tools/\nDisallow: /imagens/originais/\n\nSitemap: {BASE}sitemap.xml\n")


if __name__ == "__main__":
    optimize_images()
    prepare_assets()
    build_home()
    for s, p in PAGES.items():
        build_page(s, p)
    build_privacy()
    build_404()
    build_seo_files()
    print("ok:", ["index.html"] + [s + "/index.html" for s in PAGES] + ["404.html", "sitemap.xml", "robots.txt"])
