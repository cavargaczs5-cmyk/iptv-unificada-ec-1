import urllib.request
import re
from collections import defaultdict

URLS = [
    "https://raw.githubusercontent.com/JMigue85/IPTV-SV/refs/heads/main/IPTVSV.m3u",
    "https://iptv-org.github.io/iptv/languages/spa.m3u",
    "https://www.tdtchannels.com/lists/tv.m3u8",
    "https://www.m3u.cl/lista/total.m3u"
]

EPG_HEADER = '#EXTM3U x-tvg-url="https://iptv-epg.org"'

# Diccionario de Marcas y Plataformas (Prioridad 1)
MARCAS = [
    ("Pluto TV", [r"pluto\s*tv", r"plu-"]),
    ("FreeTV", [r"freetv", r"free\s*tv", r"mi\s*raza", r"mi\s*miedo", r"gritos\s*tv"]),
    ("ViX", [r"\bvix\b"]),
    ("Rakuten TV", [r"rakuten"]),
    ("Plex", [r"provider-static\.plex", r"\bplex\b"]),
    ("Tubi", [r"\btubi\b", r"adrise\.io"]),
    ("Canela TV", [r"canela\s*tv", r"canela\b"]),
    ("RUN:TIME", [r"run:?time"]),
    ("LG Channels", [r"\blg\s*1"]),
    ("HBO", [r"\bhbo\b"]),
    ("Universal", [r"universal\s*tv", r"studio\s*universal", r"universal\s*premiere", r"universal\s*cinema", r"universal\s*comedy", r"universal\s*crime", r"calle\s*13", r"\bsyfy\b"]),
    ("ESPN", [r"\bespn\b"]),
    ("FOX Sports", [r"fox\s*sports", r"fox\s*deportes"]),
    ("FOX", [r"\bfox\b"]),
    ("Sony", [r"\bsony\b", r"\baxn\b"]),
    ("Warner / TNT", [r"warner", r"\btnt\b", r"space\b", r"\btcm\b", r"cinemax", r"cartoon\s*network", r"cartoonito", r"adult\s*swim", r"tooncast"]),
    ("Discovery", [r"discovery", r"animal\s*planet", r"\btlc\b", r"\bhgtv\b", r"food\s*network", r"investigation\s*discovery"]),
    ("Disney", [r"\bdisney\b"]),
    ("Paramount / MTV / Nick", [r"paramount", r"\bmtv\b", r"nickelodeon", r"nick\s*jr", r"comedy\s*central"]),
    ("Starz", [r"\bstarz\b"]),
    ("AMC", [r"\bamc\b", r"europa\s*europa", r"film\s*&\s*arts", r"el\s*gourmet", r"mas\s*chic"]),
    ("History / A&E", [r"\bhistory\b", r"\bh2\b", r"\ba&e\b", r"\blifetime\b"]),
    ("DSports", [r"dsports", r"directv\s*sports"]),
    ("Sky Sports", [r"sky\s*sports", r"sky\s*sport"]),
    ("ESPN / TUDN / Claro Sports", [r"\btudn\b", r"claro\s*sports"]),
    ("FIFA+", [r"fifa\+", r"fifaplus"]),
    ("Telemundo", [r"telemundo"]),
    ("Univision", [r"univision", r"unimas", r"galavision"]),
    ("RTVE", [r"rtve", r"\bla\s*1\b", r"\bla\s*2\b", r"\b24h\b", r"teledeporte", r"\bclan\b", r"tve\s*"]),
    ("Atresmedia", [r"antena\s*3", r"la\s*sexta", r"neox", r"nova", r"mega\s*\(spain\)", r"atreseries", r"atrescine"]),
    ("Mediaset", [r"telecinco", r"cuatro", r"divinity", r"boing", r"energy", r"be\s*mad"]),
    ("Televisa", [r"las\s*estrellas", r"canal\s*5\s*\(m", r"tlnovelas", r"distrito\s*comedia", r"unicable", r"de\s*pelicula", r"\bgolden\b", r"bandamax", r"telehit"])
]
# Mapeo de códigos ISO y nombres de países (Prioridad 2)
PAISES_MAP = {
    "ec": "Ecuador", "ecuador": "Ecuador",
    "ar": "Argentina", "argentina": "Argentina",
    "bo": "Bolivia", "bolivia": "Bolivia",
    "cl": "Chile", "chile": "Chile",
    "co": "Colombia", "colombia": "Colombia",
    "cr": "Costa Rica", "costa rica": "Costa Rica",
    "cu": "Cuba", "cuba": "Cuba",
    "do": "República Dominicana", "dr": "República Dominicana", "republica dominicana": "República Dominicana", "república dominicana": "República Dominicana",
    "sv": "El Salvador", "el salvador": "El Salvador",
    "es": "España", "espana": "España", "españa": "España", "andalucia": "España", "andalucía": "España", "cataluna": "España", "cataluña": "España", "madrid": "España", "galicia": "España", "valencia": "España", "canarias": "España", "pais vasco": "España", "país vasco": "España", "murcia": "España", "castilla": "España", "cantabria": "España", "la rioja": "España", "navarra": "España", "asturias": "España", "illes balears": "España", "extremadura": "España", "melilla": "España",
    "us": "Estados Unidos", "usa": "Estados Unidos", "ee.uu.": "Estados Unidos", "estados unidos": "Estados Unidos",
    "gt": "Guatemala", "guatemala": "Guatemala",
    "hn": "Honduras", "honduras": "Honduras",
    "mx": "México", "mexico": "México", "méxico": "México",
    "ni": "Nicaragua", "nicaragua": "Nicaragua",
    "pa": "Panamá", "panama": "Panamá", "panamá": "Panamá",
    "py": "Paraguay", "paraguay": "Paraguay",
    "pe": "Perú", "peru": "Perú", "perú": "Perú",
    "pr": "Puerto Rico", "puerto rico": "Puerto Rico",
    "uy": "Uruguay", "uruguay": "Uruguay",
    "ve": "Venezuela", "venezuela": "Venezuela",
    "gq": "Guinea Ecuatorial", "guinea ecuatorial": "Guinea Ecuatorial"
}

# Categorías unificadas (Prioridad 3)
CATEGORIAS = [
    ("Deportes", [r"sport", r"deport", r"futbol", r"fútbol", r"gol\b", r"liga", r"ufc", r"mma", r"fight", r"combat", r"motor", r"racing", r"f1", r"turf", r"hipodromo", r"poker", r"billiard", r"tennis", r"golf"]),
    ("Cine / Películas", [r"cine", r"movie", r"pelicula", r"película", r"film", r"horror", r"terror", r"western", r"accion", r"acción", r"suspenso", r"thriller", r"cinema"]),
    ("Series y Novelas", [r"serie", r"novela", r"drama", r"comedia", r"comedy", r"sitcom", r"dorama", r"k-drama", r"asia", r"crimen", r"investigacion"]),
    ("Noticias e Informativos", [r"notic", r"news", r"informativ", r"24h", r"24\s*horas", r"cnn", r"dw\b", r"rt\b", r"france\s*24", r"euronews", r"telesur", r"ntn24", r"parlamento", r"congreso", r"senado", r"justicia", r"legislative", r"public"]),
    ("Música", [r"music", r"músic", r"hit", r"radio", r"fm\b", r"stereo", r"estéreo", r"vevo", r"pop\b", r"rock", r"salsa", r"cumbia", r"vallenat", r"k-?pop", r"urban", r"retro\s*music", r"concert", r"concierto"]),
    ("Infantiles", [r"infant", r"kid", r"niño", r"nino", r"cartoon", r"toon", r"baby", r"junior", r"jr\b", r"peque", r"pocoyo", r"plim\s*plim", r"chavo", r"chespirito", r"simpson", r"bob\s*esponja", r"rugrats"]),
    ("Anime", [r"anime", r"animacion", r"animación", r"dragon\s*ball", r"naruto", r"one\s*piece", r"yu-gi-oh", r"beyblade", r"shin-?chan", r"macross", r"death\s*note", r"locomotion", r"energeek"]),
    ("Documentales y Cultura", [r"docu", r"cultur", r"histor", r"cienc", r"science", r"natur", r"wild", r"travel", r"viaj", r"turis", r"educa", r"universidad", r"platzi", r"agro", r"campo", r"cocina", r"gourmet", r"fashion", r"estilo", r"lifestyle", r"business", r"negocio", r"econom"]),
    ("Religiosos", [r"relig", r"dios", r"jesus", r"jesús", r"cristo", r"iglesia", r"fe\b", r"enlace", r"ewtn", r"bethel", r"advent", r"maná", r"mana\b", r"gospel", r"maria", r"maría", r"evang", r"catolic", r"biblia", r"bendicion", r"bendición"])
]

def limpiar_nombre_canal(nombre):
    # Elimina etiquetas técnicas manteniendo el nombre real del canal
    n = re.sub(r'\[.*?\]', '', nombre)
    n = re.sub(r'\((?:1080p|720p|576p|540p|480p|432p|406p|404p|360p|288p|240p|1080i|576i|480i|SD|HD|FHD|UHD|4K|Auto|ES|EN|PT|FR|IT|DE|AR|RO|PL|NL|CZE|SUB|IA DUB|Nacional|LOCAL|Geo-blocked|Not 24/7|No 24/7|Opc\.\s*\d+|V\d+|YouTube|Dailymotion|Twitch|Kick)\)', '', n, flags=re.IGNORECASE)
    n = re.sub(r'\b(?:1080p|720p|576p|480p|360p|HD|SD|FHD|UHD)\b$', '', n.strip(), flags=re.IGNORECASE)
    n = re.sub(r'\s+', ' ', n).strip()
    return n if n else nombre.strip()

def detectar_pais(tvg_id, group_title, nombre_orig):
    # 1. Buscar por extensión de dominio en tvg-id (ej. Canal2.sv, Ecuavisa.ec@Quito)
    m = re.search(r'\.([a-z]{2})(?:@|$|\s|")', tvg_id.lower())
    if m and m.group(1) in PAISES_MAP:
        return PAISES_MAP[m.group(1)]
    # 2. Buscar en group-title
    gt = group_title.lower()
    for k, v in PAISES_MAP.items():
        if len(k) > 2 and k in gt:
            return v
    # 3. Buscar en paréntesis del nombre original (ej. "(Ecuador)", "(España)")
    parens = re.findall(r'\((.*?)\)', nombre_orig.lower())
    for p in parens:
        for k, v in PAISES_MAP.items():
            if len(k) > 2 and k in p:
                return v
    return None
def clasificar_canal(extinf, nombre_limpio, nombre_orig, url):
    tvg_id_m = re.search(r'tvg-id="([^"]*)"', extinf)
    tvg_id = tvg_id_m.group(1) if tvg_id_m else ""
    
    group_m = re.search(r'group-title="([^"]*)"', extinf)
    group_title = group_m.group(1) if group_m else ""
    
    texto_busqueda = f"{nombre_limpio} {nombre_orig} {tvg_id} {url}".lower()
    
    # PRIORIDAD 1: Marcas / Franquicias / Plataformas (Nunca van dentro de países)
    for marca, patrones in MARCAS:
        for pat in patrones:
            if re.search(pat, texto_busqueda):
                return ("MARCA", marca)
                
    # PRIORIDAD 2: Países (Incluye canales nacionales y regionales de cada país)
    pais = detectar_pais(tvg_id, group_title, nombre_orig)
    if pais:
        return ("PAIS", pais)
        
    # PRIORIDAD 3: Categorías (Incluye resolución técnica para canales antes "Undefined")
    texto_cat = f"{texto_busqueda} {group_title.lower()}"
    for cat, patrones in CATEGORIAS:
        for pat in patrones:
            if re.search(pat, texto_cat):
                return ("CAT", cat)
                
    # PRIORIDAD 4: Sin grupo o no clasificables -> General
    return ("GENERAL", "General")

def main():
    canales_por_url = {}
    
    for url_lista in URLS:
        try:
            req = urllib.request.Request(url_lista, headers={'User-Agent': 'Mozilla/5.0'})
            contenido = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', errors='ignore')
        except Exception as e:
            print(f"Error descargando {url_lista}: {e}")
            continue
            
        lineas = contenido.splitlines()
        i = 0
        while i < len(lineas):
            linea = lineas[i].strip()
            if linea.startswith("#EXTINF:"):
                extinf = linea
                extras = []
                i += 1
                while i < len(lineas) and lineas[i].strip().startswith("#"):
                    extras.append(lineas[i].strip())
                    i += 1
                if i < len(lineas):
                    stream_url = lineas[i].strip()
                    if stream_url and not stream_url.startswith("#"):
                        # Conservar todos excepto duplicados exactos por URL
                        if stream_url not in canales_por_url:
                            partes = extinf.split(",", 1)
                            cabecera = partes[0]
                            nombre_orig = partes[1].strip() if len(partes) > 1 else "Canal"
                            nombre_limpio = limpiar_nombre_canal(nombre_orig)
                            tipo, grupo = clasificar_canal(cabecera, nombre_limpio, nombre_orig, stream_url)
                            
                            canales_por_url[stream_url] = {
                                "cabecera": cabecera,
                                "nombre": nombre_limpio,
                                "extras": extras,
                                "url": stream_url,
                                "tipo": tipo,
                                "grupo": grupo
                            }
            i += 1

    # Agrupar canales
    grupos_dict = defaultdict(list)
    for item in canales_por_url.values():
        grupos_dict[(item["tipo"], item["grupo"])].append(item)

    # Regla: Mínimo 10 canales por grupo (unir grupos pequeños < 10 canales)
    grupos_finales = defaultdict(list)
    for (tipo, grupo), items in grupos_dict.items():
        if grupo == "Ecuador":
            grupos_finales[("EC", "Ecuador")].extend(items)
        elif len(items) < 10:
            if tipo == "PAIS":
                grupos_finales[("PAIS", "Otros Países")].extend(items)
            elif tipo == "MARCA":
                grupos_finales[("MARCA", "Otras Marcas y Plataformas")].extend(items)
            else:
                grupos_finales[("GENERAL", "General")].extend(items)
        else:
            grupos_finales[(tipo, grupo)].extend(items)

    # Verificar máximo de 100 grupos (si excede, fusionar los más pequeños en General)
    if len(grupos_finales) > 100:
        ordenados_tam = sorted(grupos_finales.items(), key=lambda x: len(x[1]), reverse=True)
        top_99 = dict(ordenados_tam[:99])
        for k, v in ordenados_tam[99:]:
            top_99[("GENERAL", "General")].extend(v)
        grupos_finales = top_99

    # Ordenamiento estricto:
    # 1. Ecuador
    # 2. Países (Alfabético)
    # 3. Marcas (Alfabético)
    # 4. Categorías (Alfabético)
    # 5. General
    def orden_bloque(clave):
        tipo, nombre = clave
        if tipo == "EC":
            return (0, nombre.lower())
        elif tipo == "PAIS":
            return (1, nombre.lower())
        elif tipo == "MARCA":
            return (2, nombre.lower())
        elif tipo == "CAT":
            return (3, nombre.lower())
        else:
            return (4, nombre.lower())

    salida = [EPG_HEADER]
    for (tipo, nombre_grupo) in sorted(grupos_finales.keys(), key=orden_bloque):
        # Ordenar canales alfabéticamente dentro de cada grupo
        canales = sorted(grupos_finales[(tipo, nombre_grupo)], key=lambda c: c["nombre"].lower())
        for c in canales:
            cab = c["cabecera"]
            if 'group-title="' in cab:
                cab = re.sub(r'group-title="[^"]*"', f'group-title="{nombre_grupo}"', cab)
            else:
                cab = f'{cab} group-title="{nombre_grupo}"'
            salida.append(f'{cab},{c["nombre"]}')
            for ex in c["extras"]:
                salida.append(ex)
            salida.append(c["url"])

    with open("lista_unificada.m3u", "w", encoding="utf-8") as f:
        f.write("\n".join(salida) + "\n")

if __name__ == "__main__":
    main()
