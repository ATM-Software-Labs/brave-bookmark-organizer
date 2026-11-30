# SPDX-License-Identifier: MIT
# Copyright (c) 2026 ATM Software Labs
"""Brave Bookmark Organizer: organizador local de marcadores de Brave.

Proyecto independiente, sin afiliación con Brave Software, Inc.
Se ofrece «tal cual», sin garantía. Consulta LICENSE y DISCLAIMER.md.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import ipaddress
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

USE_COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ


def _c(codigo: str) -> str:
    return codigo if USE_COLOR else ""


C_CYAN = _c("\033[96m")
C_GREEN = _c("\033[92m")
C_YELLOW = _c("\033[93m")
C_RED = _c("\033[91m")
C_DIM = _c("\033[90m")
C_BOLD = _c("\033[1m")
C_RESET = _c("\033[0m")

__version__ = "2.0.0"

WEBKIT_EPOCH_OFFSET_US = 11644473600 * 1_000_000

EXCLUIR_POR_DEFECTO: list[str] = []

TAXONOMIA_BASE = {
    "Redes": {
        "Twitch": [
            "twitch.tv", "nightbot.tv", "streamlabs.com",
            "streamelements.com", "kick.com", "obsproject.com", "restream.io"
        ],
        "Discord": [
            "discord.com", "discord.gg", "mee6.xyz", "carl.gg", "dyno.gg", "top.gg"
        ],
        "Herramientas": [
            "ssstwitter.com", "snapinsta", "snaptik", "cobalt.tools"
        ],
        "_general": [
            "youtube.com", "x.com", "twitter.com", "reddit.com",
            "instagram.com", "tiktok.com", "linkedin.com", "threads.net",
            "mixcloud.com"
        ],
    },
    "Motor": {
        "Setups": [
            "setup", "iraceplan.com", "tracktitan.io", "briankoponen.com",
            "ultimatesetuphub.com", "simracingsetup.com", "f1setup.it",
            "save.f1setup.it", "f1laps.com", "coachdaveacademy.com", "popometer.io"
        ],
        "F1": [
            "formula1.com", "fantasy.formula1.com", "f1.com", "burnoutf1.com",
            "soymotor.com", "flipax.es", "foroactivo.com", "tiroalpalo.me",
            "tiroalpalo.org", "f1.tfeed.net", "tokyvideo.com", "giskard",
            "racenet.com", "motorsport.com", "autosport.com", "the-race.com"
        ],
        "iRacing": [
            "iracing.com", "iracing.es", "garage61.net", "worldsimseries.com",
            "pitskill.io", "lowfuelmotorsport.com"
        ],
        "Assetto": [
            "assetto", "assettoworld.com", "assettorallygrb.wixsite.com"
        ],
        "_general": [
            "simagic.com", "asetek.com", "moza", "fanatec.com", "sim-lab.eu",
            "trakracer.com", "wrc.com", "motorsport"
        ],
    },
    "Gaming": {
        "EA FC": [
            "futbin.com", "easysbc.io", "paletools", "fut.gg", "ea.com",
            "eafc", "fifa", "ultimate-team", "web-app"
        ],
        "NBA 2K": [
            "2kdb.net", "lockercodes.io", "nba2k"
        ],
        "Mods": [
            "promods.net", "truckersmp.com", "krashnz.com", "modsfire.com",
            "nexusmods.com"
        ],
        "Tiendas": [
            "eneba.com", "instant-gaming.com", "pccomponentes.com",
            "lifeinformatica.com", "gumroad.com", "steampowered.com",
            "store.steampowered.com", "epicgames.com", "gog.com",
            "humblebundle.com", "cdkeys.com", "g2a.com", "coolmod.com"
        ],
        "_general": [
            "socialclub.rockstargames.com", "rockstargames.com",
            "geoguessr.com", "playstation.com", "xbox.com", "nintendo.com",
            "steamdb.info", "howlongtobeat.com"
        ],
    },
    "Deportes": {
        "NBA": [
            "nba.com", "basketball-reference.com"
        ],
        "Fútbol": [
            "laliga.com", "fantasy.laliga.com", "onefootball.com",
            "transfermarkt", "sofascore.com"
        ],
        "_general": [
            "espn.com", "marca.com", "as.com", "mundodeportivo.com", "sport.es"
        ],
    },
    "Finanzas": {
        "Cripto": [
            "btcusd", "dexrp.org", "waltio.com", "tax.waltio.com",
            "delta.app", "web.delta.app", "ledger.com", "coingecko.com",
            "coinmarketcap.com", "etherscan.io", "solscan.io", "crypto",
            "bitcoin", "ethereum", "solana", "decentralized"
        ],
        "Bolsa": [
            "etoro.com", "etoroview.etoro.app", "fiscal.ai", "financial-hub.es",
            "berkshire", "morningstar.com", "seekingalpha.com", "finviz.com",
            "macrotrends.net", "koyfin.com", "ibkr", "degiro", "portfolio", "stock"
        ],
        "_general": [
            "tradingview.com", "es.tradingview.com", "marketcapof.com",
            "sec.gov", "banco", "finance", "invest", "charts"
        ],
    },
    "Herramientas": {
        "IA": [
            "chatgpt.com", "chat.openai.com", "platform.openai.com",
            "deepseek.com", "chat.deepseek.com", "claude.ai", "anthropic.com",
            "gemini.google.com", "aistudio.google.com", "antigravity.google.com",
            "arena.ai", "chat.z.ai", "ollama.com", "huggingface.co",
            "perplexity.ai", "grok", "copilot.microsoft.com"
        ],
        "_general": [
            "bing.com", "watermarkly.com", "online-sim.pro", "capcut.com",
            "canva.com", "figma.com", "notion.so", "obsidian.md", "trello.com",
            "ilovepdf.com", "regex101.com", "deepl.com", "translate.google",
            "bitwarden.com"
        ],
    },
    "Dev": {
        "Cloud": [
            "cloudflare.com", "dash.cloudflare.com", "workers.dev", "pages.dev",
            "aws.amazon.com", "console.aws.amazon.com", "azure.microsoft.com",
            "console.cloud.google.com", "vercel.com", "netlify.com",
            "railway.app", "render.com", "supabase.com", "docker.com"
        ],
        "Seguridad": [
            "infisical.com", "tryhackme.com", "hackthebox.com", "bitwarden.com"
        ],
        "_general": [
            "github.com", "gitlab.com", "bitbucket.org", "localhost",
            "127.0.0.1", "resend.com", "brevo.com", "stackoverflow.com",
            "developer.mozilla.org", "npmjs.com", "pypi.org"
        ],
    },
    "Correo": {
        "_general": [
            "mail.google.com", "accounts.google.com", "maps.google.com",
            "calendar.google.com", "drive.google.com", "docs.google.com",
            "outlook.live.com", "outlook.office.com", "proton.me"
        ],
    },
    "Música": {
        "_general": [
            "spotify.com", "open.spotify.com", "music.youtube.com",
            "music.amazon", "soundcloud.com", "bandcamp.com", "music.apple.com"
        ],
    },
    "Medios": {
        "_general": [
            "wsj.com", "investing.com", "cnbc.com", "bloomberg.com", "ft.com",
            "reuters.com", "marketwatch.com", "elconfidencial.com", "plex.tv",
            "netflix.com", "disneyplus.com", "primevideo.com",
            "rtve.es", "ccma.cat", "3cat.cat", "imdb.com"
        ],
    },
}

STOPWORDS_TITULO = {
    "para", "como", "con", "por", "las", "los", "del", "una", "uno", "este", "esta",
    "todo", "todos", "mas", "más", "hoy", "en", "el", "la", "de", "y", "a", "the",
    "and", "for", "with", "from", "your", "you", "free", "online", "best", "official",
    "home", "inicio", "dashboard", "app", "web", "site", "login", "account"
}


def cargar_o_crear_config(config_path: Path) -> dict:
    default_cfg = {
        "min_para_carpeta_auto": 3,
        "stale_days": 90,
        "mover_inactivos": False,
        "mover_rotos": False,
        "aprender_de_uso": True,
        "reddit_a_home": False,
        "excluir_substrings": EXCLUIR_POR_DEFECTO,
        "estructura": TAXONOMIA_BASE,
    }
    if not config_path.exists():
        config_path.write_text(json.dumps(default_cfg, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"  {C_CYAN}[CFG]{C_RESET} Creado archivo de configuración: {config_path.name}")
        return default_cfg

    cargado = json.loads(config_path.read_text(encoding="utf-8"))
    for k, v in default_cfg.items():
        cargado.setdefault(k, v)
    excl = set(cargado.get("excluir_substrings", []))
    for item in EXCLUIR_POR_DEFECTO:
        excl.add(item)
    cargado["excluir_substrings"] = sorted(excl)
    return cargado


def cargar_perfil_uso(uso_path: Path) -> dict:
    default_uso = {
        "visitas_por_url": {},
        "popularidad_carpetas": {},
        "keywords_aprendidas": {},
        "ultimo_last_used_visto": {},
    }
    if not uso_path.exists():
        return default_uso
    try:
        data = json.loads(uso_path.read_text(encoding="utf-8"))
        for k, v in default_uso.items():
            data.setdefault(k, v)
        return data
    except Exception:
        return default_uso


def guardar_perfil_uso(uso_path: Path, uso_data: dict):
    uso_path.write_text(json.dumps(uso_data, indent=2, ensure_ascii=False), encoding="utf-8")


def normalizar_enlace(enlace: dict, reddit_a_home: bool) -> dict:
    copia = dict(enlace)
    url = copia.get("url", "")
    if reddit_a_home and "reddit.com" in url.lower():
        copia["url"] = "https://www.reddit.com/"
        copia["name"] = "Reddit"
    return copia


def obtener_dominio_limpio(url: str) -> str:
    if url.startswith("javascript:"):
        return "Scripts"
    try:
        host = urlparse(url).netloc.lower()
        host = host[4:] if host.startswith("www.") else host
        partes = [p for p in host.split(".") if p]
        if len(partes) >= 3 and partes[-2] in ("co", "com", "org", "net", "gob", "edu", "ac"):
            return partes[-3]
        if len(partes) >= 2:
            return partes[-2]
        return host or "web"
    except Exception:
        return "web"


def dirs_user_data() -> list[Path]:
    sistema = platform.system()
    home = Path.home()
    if sistema == "Windows":
        bases = [os.environ.get("LOCALAPPDATA"), os.environ.get("APPDATA")]
        return [Path(b) / "BraveSoftware" / "Brave-Browser" / "User Data" for b in bases if b]
    if sistema == "Darwin":
        return [home / "Library/Application Support/BraveSoftware/Brave-Browser"]
    return [
        home / ".config/BraveSoftware/Brave-Browser",
        home / ".var/app/com.brave.Browser/config/BraveSoftware/Brave-Browser",
        home / "snap/brave/current/.config/BraveSoftware/Brave-Browser",
    ]


def obtener_ultimo_perfil_usado():
    for base in dirs_user_data():
        state_path = base / "Local State"
        if not state_path.exists():
            continue
        try:
            data = json.loads(state_path.read_text(encoding="utf-8"))
            ultimo = data.get("profile", {}).get("last_used")
            candidato = base / ultimo / "Bookmarks" if ultimo else None
            if candidato and candidato.exists():
                return candidato
        except Exception:
            pass
    return None


def buscar_archivos_bookmarks():
    return [
        f for base in dirs_user_data() if base.exists()
        for f in base.glob("*/Bookmarks") if f.is_file()
    ]


def encontrar_ejecutable_brave():
    sistema = platform.system()
    if sistema == "Windows":
        posibles = [
            Path(os.environ.get(var, "")) / r"BraveSoftware\Brave-Browser\Application\brave.exe"
            for var in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")
        ]
    elif sistema == "Darwin":
        posibles = [Path("/Applications/Brave Browser.app/Contents/MacOS/Brave Browser")]
    else:
        for nombre in ("brave-browser", "brave", "brave-browser-stable"):
            ruta = shutil.which(nombre)
            if ruta:
                return ruta
        return None
    return next((str(r) for r in posibles if r.exists()), None)


def _ejecutar(cmd: list[str]):
    try:
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        pass


def cerrar_brave():
    print(f"{C_YELLOW}Cerrando Brave...{C_RESET}")
    sistema = platform.system()
    if sistema == "Windows":
        _ejecutar(["taskkill", "/IM", "brave.exe"])
        time.sleep(3)
        _ejecutar(["taskkill", "/F", "/IM", "brave.exe"])
    else:
        nombres = ["Brave Browser"] if sistema == "Darwin" else ["brave", "brave-browser"]
        for n in nombres:
            _ejecutar(["pkill", "-x", n])
        time.sleep(3)
    time.sleep(1)


def abrir_brave(exe_path):
    if exe_path:
        print(f"{C_CYAN}Reiniciando Brave...{C_RESET}")
        subprocess.Popen([exe_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        print(f"{C_YELLOW}Abre Brave manualmente.{C_RESET}")


def extraer_enlaces(nodo, lista_enlaces):
    if nodo.get("type") == "url":
        lista_enlaces.append(nodo)
    elif "children" in nodo:
        for hijo in nodo["children"]:
            extraer_enlaces(hijo, lista_enlaces)


def max_id(nodo) -> int:
    try:
        actual = int(nodo.get("id", 0))
    except (TypeError, ValueError):
        actual = 0
    return max([actual] + [max_id(h) for h in nodo.get("children", [])])


def crear_carpeta(nombre, hijos, id_contador):
    ahora = str(ahora_webkit_us())
    return {
        "children": hijos,
        "date_added": ahora,
        "date_last_used": "0",
        "date_modified": ahora,
        "id": str(id_contador),
        "name": nombre,
        "type": "folder"
    }


def ahora_webkit_us() -> int:
    return int(time.time() * 1_000_000) + WEBKIT_EPOCH_OFFSET_US


def webkit_a_unix_us(valor_str: str) -> int:
    try:
        val = int(valor_str or "0")
    except ValueError:
        return 0
    if val <= 0:
        return 0
    if val > 10**16:
        unix_us = val - WEBKIT_EPOCH_OFFSET_US
        return unix_us if unix_us > 0 else 0
    return val


def obtener_referencia_actividad_us(enlaces: list, ruta_bookmarks: Path) -> int:
    max_us = 0
    for e in enlaces:
        for campo in ("date_last_used", "date_added"):
            us = webkit_a_unix_us(e.get(campo, "0"))
            if us > max_us:
                max_us = us

    for p in (ruta_bookmarks, ruta_bookmarks.parent.parent / "Local State"):
        if p.exists():
            try:
                mtime_us = int(p.stat().st_mtime * 1_000_000)
                if mtime_us > max_us:
                    max_us = mtime_us
            except Exception:
                pass

    if max_us <= 0:
        max_us = int(datetime.now(timezone.utc).timestamp() * 1_000_000)
    return max_us


def dias_sin_acceso_real(enlace, referencia_us: int) -> int | None:
    last_us = webkit_a_unix_us(enlace.get("date_last_used", "0"))
    if last_us <= 0:
        return None
    delta_seg = max(0, (referencia_us - last_us) // 1_000_000)
    return delta_seg // 86400


def puntuacion_uso(enlace, visitas_previas: dict) -> int:
    url = enlace.get("url", "")
    last_us = webkit_a_unix_us(enlace.get("date_last_used", "0"))
    added_us = webkit_a_unix_us(enlace.get("date_added", "0"))
    veces_visto = int(visitas_previas.get(url, 0))
    bonus_frecuencia = veces_visto * (10**13)
    return (10**18 if last_us > 0 else 0) + max(last_us, added_us) + bonus_frecuencia


def comprobar_url_activa(url: str, timeout: float = 4.0) -> tuple[bool, str]:
    if not url.startswith(("http://", "https://")):
        return True, "skip"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) BraveBookmarkCheck/1.0"}
    for metodo in ("HEAD", "GET"):
        try:
            req = Request(url, headers=headers, method=metodo)
            with urlopen(req, timeout=timeout) as resp:
                code = getattr(resp, "status", 200)
                if 200 <= code < 400:
                    return True, f"HTTP {code}"
                if code in (401, 403, 405, 429):
                    return True, f"HTTP {code} (bloqueo/auth)"
                return False, f"HTTP {code}"
        except HTTPError as e:
            if e.code in (401, 403, 405, 429):
                return True, f"HTTP {e.code} (bloqueo/auth)"
            if metodo == "HEAD" and e.code in (400, 404, 501):
                continue
            return False, f"HTTP {e.code}"
        except URLError as e:
            if metodo == "HEAD":
                continue
            return False, str(e.reason)[:35]
        except Exception as e:
            if metodo == "HEAD":
                continue
            return False, type(e).__name__
    return False, "sin respuesta"


def es_url_publica(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    if not host or host == "localhost" or host.endswith((".local", ".internal", ".lan")):
        return False
    try:
        return ipaddress.ip_address(host).is_global
    except ValueError:
        return "." in host


def verificar_urls_en_lote(enlaces: list, workers: int = 12, timeout: float = 4.0) -> dict:
    candidatas = [
        e.get("url", "") for e in enlaces
        if e.get("url", "").startswith(("http://", "https://")) and es_url_publica(e.get("url", ""))
    ]
    unicas = list(dict.fromkeys(candidatas))
    resultados = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futuros = {pool.submit(comprobar_url_activa, u, timeout): u for u in unicas}
        for fut in concurrent.futures.as_completed(futuros):
            url = futuros[fut]
            resultados[url] = fut.result()
    return resultados


def construir_estructura_efectiva(estructura_base: dict, uso_data: dict, aprender_uso: bool) -> dict:
    efectiva = {
        carpeta: {sub: list(kws) for sub, kws in grupos.items()}
        for carpeta, grupos in estructura_base.items()
    }
    if not aprender_uso:
        return efectiva

    aprendidas = uso_data.get("keywords_aprendidas", {})
    for carpeta, kws in aprendidas.items():
        if carpeta not in efectiva:
            efectiva[carpeta] = {"_general": []}
        destino = efectiva[carpeta].setdefault("_general", [])
        for kw in kws:
            if kw not in destino:
                destino.append(kw)
    return efectiva


def _coincide(kw: str, texto: str, host: str) -> bool:
    kw = kw.lower()
    if "." in kw and " " not in kw and "/" not in kw:
        return f".{kw}." in f".{host}."
    return kw in texto


def clasificar_con_estructura(enlace, estructura: dict):
    url = enlace.get("url", "")
    host = (urlparse(url).hostname or "").lower()
    texto = f"{enlace.get('name', '')} {url}".lower()

    for carpeta, grupos in estructura.items():
        for sub, keywords in grupos.items():
            if sub != "_general" and any(_coincide(kw, texto, host) for kw in keywords):
                return carpeta, sub

    for carpeta, grupos in estructura.items():
        if any(_coincide(kw, texto, host) for kw in grupos.get("_general", [])):
            return carpeta, None

    return None


def aprender_de_no_clasificados(sin_clasificar: list, min_items: int) -> tuple[dict, list]:
    por_dominio = defaultdict(list)
    for enlace in sin_clasificar:
        dom = obtener_dominio_limpio(enlace.get("url", ""))
        por_dominio[dom].append(enlace)

    carpetas_auto = defaultdict(list)
    restantes = []

    for dom, items in por_dominio.items():
        if len(items) >= min_items and dom not in ("web", "unknown"):
            carpetas_auto[dom.capitalize()].extend(items)
        else:
            restantes.extend(items)

    conteo_palabras = Counter()
    palabras_por_item = {}
    for item in restantes:
        palabras = {
            w for w in re.findall(r"[a-záéíóúñ]{4,}", item.get("name", "").lower())
            if w not in STOPWORDS_TITULO
        }
        palabras_por_item[id(item)] = palabras
        conteo_palabras.update(palabras)

    final_sueltos = []
    for item in restantes:
        candidatas = [w for w in palabras_por_item[id(item)] if conteo_palabras[w] >= min_items]
        if candidatas:
            mejor = max(candidatas, key=lambda w: conteo_palabras[w])
            carpetas_auto[mejor.capitalize()].append(item)
        else:
            final_sueltos.append(item)

    return dict(carpetas_auto), final_sueltos


def actualizar_aprendizaje_personal(asignaciones: list, uso_data: dict, referencia_us: int):
    """
    Detecta qué enlaces se abrieron desde la última ejecución (comparando date_last_used)
    y actualiza la popularidad real de enlaces y carpetas para mover las más usadas arriba.
    """
    visitas_prev = uso_data.setdefault("visitas_por_url", {})
    pop_carpetas = uso_data.setdefault("popularidad_carpetas", {})
    kw_aprendidas = uso_data.setdefault("keywords_aprendidas", {})
    ultimo_visto_map = uso_data.setdefault("ultimo_last_used_visto", {})

    dominios_por_carpeta = defaultdict(Counter)
    primera_ejecucion = not ultimo_visto_map

    for enlace, carpeta in asignaciones:
        url = enlace.get("url", "")
        last_us = webkit_a_unix_us(enlace.get("date_last_used", "0"))
        prev_last_us = int(ultimo_visto_map.get(url, 0) or 0)

        abierto_recientemente = last_us > 0 and (
            last_us > prev_last_us or ((referencia_us - last_us) // 1_000_000) <= (14 * 86400)
        )

        if last_us > prev_last_us and not primera_ejecucion:
            ultimo_visto_map[url] = last_us
            visitas_prev[url] = int(visitas_prev.get(url, 0)) + 1
            pop_carpetas[carpeta] = int(pop_carpetas.get(carpeta, 0)) + 2
        elif abierto_recientemente:
            if last_us > prev_last_us:
                ultimo_visto_map[url] = last_us
            visitas_prev[url] = max(int(visitas_prev.get(url, 0)), 1)
            pop_carpetas[carpeta] = int(pop_carpetas.get(carpeta, 0)) + 1

        if abierto_recientemente:
            dom = obtener_dominio_limpio(url)
            if dom and dom not in ("web", "unknown", "Scripts"):
                dominios_por_carpeta[carpeta][dom] += 1

    for carpeta, counter_dom in dominios_por_carpeta.items():
        lista = kw_aprendidas.setdefault(carpeta, [])
        for dom, cant in counter_dom.items():
            if cant >= 2 and dom not in lista:
                lista.append(dom)


def procesar_perfil(ruta_bookmarks: Path, cfg: dict, uso_data: dict, args):
    print(f"\n{C_BOLD}Perfil:{C_RESET} {ruta_bookmarks.parent.name}")

    with open(ruta_bookmarks, "r", encoding="utf-8") as f:
        data = json.load(f)

    roots = data.get("roots", {})
    claves = ["bookmark_bar"] if args.scope == "bar" else [k for k, v in roots.items() if isinstance(v, dict)]
    todos_enlaces = []
    for k in claves:
        if isinstance(roots.get(k), dict):
            extraer_enlaces(roots[k], todos_enlaces)
    id_seq = max(max_id(r) for r in roots.values() if isinstance(r, dict)) + 1

    excluidos_sub = cfg.get("excluir_substrings", [])
    reddit_a_home = bool(cfg.get("reddit_a_home", False))
    urls_vistas = set()
    enlaces_unicos = []
    excluidos = 0
    conservados = []

    for enlace in todos_enlaces:
        url = enlace.get("url", "")
        nombre = enlace.get("name", "")
        if not url:
            continue
        texto_check = f"{nombre} {url}".lower()
        if url.startswith(("chrome://", "brave://")) or any(ex.lower() in texto_check for ex in excluidos_sub):
            excluidos += 1
            conservados.append(enlace)  # nunca se borran: quedan al final de la barra
            continue

        normalizado = normalizar_enlace(enlace, reddit_a_home)
        u_norm = normalizado.get("url", "")
        if u_norm not in urls_vistas:
            urls_vistas.add(u_norm)
            enlaces_unicos.append(normalizado)

    duplicados = len(todos_enlaces) - len(enlaces_unicos) - excluidos

    rotos = []
    if args.check_urls:
        print(f"  {C_CYAN}[CHECK]{C_RESET} Comprobando {len(enlaces_unicos)} URLs...")
        estado_urls = verificar_urls_en_lote(enlaces_unicos, timeout=args.timeout)
        for enlace in enlaces_unicos:
            u = enlace.get("url", "")
            activa, motivo = estado_urls.get(u, (True, "ok"))
            if not activa:
                rotos.append((enlace, motivo))

    referencia_us = obtener_referencia_actividad_us(enlaces_unicos, ruta_bookmarks)
    stale_days = args.stale_days if args.stale_days is not None else int(cfg.get("stale_days", 90))
    mover_inactivos = args.move_stale or bool(cfg.get("mover_inactivos", False))
    mover_rotos = args.move_broken or bool(cfg.get("mover_rotos", False))
    aprender_uso = bool(cfg.get("aprender_de_uso", True))

    inactivos = []
    for enlace in enlaces_unicos:
        dias = dias_sin_acceso_real(enlace, referencia_us)
        if dias is not None and dias >= stale_days:
            inactivos.append((enlace, dias))

    urls_rotas = {e.get("url", "") for e, _ in rotos} if mover_rotos else set()
    urls_inactivas = {e.get("url", "") for e, _ in inactivos} if mover_inactivos else set()

    estructura_base = cfg.get("estructura", TAXONOMIA_BASE)
    estructura = construir_estructura_efectiva(estructura_base, uso_data, aprender_uso)
    min_auto = int(cfg.get("min_para_carpeta_auto", 3))

    estructura_datos = defaultdict(lambda: defaultdict(list))
    sin_clasificar = []
    asignaciones_activas = []

    for enlace in enlaces_unicos:
        url = enlace.get("url", "")
        if url.startswith("javascript:"):
            estructura_datos["Scripts"][None].append(enlace)
            continue
        if url in urls_rotas:
            estructura_datos["Rotos"][None].append(enlace)
            continue
        if url in urls_inactivas:
            estructura_datos["Inactivos"][None].append(enlace)
            continue

        match = clasificar_con_estructura(enlace, estructura)
        if match:
            carpeta, sub = match
            estructura_datos[carpeta][sub].append(enlace)
            asignaciones_activas.append((enlace, carpeta))
        else:
            sin_clasificar.append(enlace)

    carpetas_auto, otros_finales = aprender_de_no_clasificados(sin_clasificar, min_auto)
    for cat_auto, items_auto in carpetas_auto.items():
        estructura_datos[cat_auto][None].extend(items_auto)
        for it in items_auto:
            asignaciones_activas.append((it, cat_auto))

    if otros_finales:
        estructura_datos["Otros"][None] = otros_finales

    if aprender_uso and not args.dry_run:
        actualizar_aprendizaje_personal(asignaciones_activas, uso_data, referencia_us)

    pop_carpetas = uso_data.get("popularidad_carpetas", {})
    visitas_prev = uso_data.get("visitas_por_url", {})

    def puntuacion_carpeta(c) -> int:
        pop_hist = int(pop_carpetas.get(c, 0))
        items_c = [x for lista in estructura_datos[c].values() for x in lista]
        max_last = max((webkit_a_unix_us(x.get("date_last_used", "0")) for x in items_c), default=0)
        recencia_bonus = 1 if max_last > 0 and ((referencia_us - max_last) // 1_000_000) <= (14 * 86400) else 0
        visitas_c = sum(int(visitas_prev.get(x.get("url", ""), 0)) for x in items_c)
        return pop_hist * 10 + visitas_c * 3 + recencia_bonus * 5

    def clave_orden_carpeta(c):
        vol = sum(len(v) for v in estructura_datos[c].values())
        return (puntuacion_carpeta(c), vol)

    candidatas_principales = [c for c in estructura_datos.keys() if c not in ("Otros", "Inactivos", "Rotos")]
    orden_principales = sorted(candidatas_principales, key=clave_orden_carpeta, reverse=True)
    for especial in ("Otros", "Inactivos", "Rotos"):
        if especial in estructura_datos:
            orden_principales.append(especial)

    carpetas_finales = []
    total = max(len(enlaces_unicos), 1)

    print(f"\n  {C_CYAN}{'CARPETA / SUBCARPETA':<28} | {'ITEMS':<6} | {'USO':<4} | DISTRIBUCIÓN{C_RESET}")
    print("  " + "-" * 65)

    for carpeta in orden_principales:
        grupos = estructura_datos[carpeta]
        total_carpeta = sum(len(v) for v in grupos.values())
        if total_carpeta == 0:
            continue

        hijos_carpeta = []
        subs = sorted(
            [s for s in grupos.keys() if s is not None],
            key=lambda s: (
                sum(puntuacion_uso(x, visitas_prev) for x in grupos[s]),
                len(grupos[s])
            ),
            reverse=True
        )
        for sub in subs:
            items_sub = sorted(grupos[sub], key=lambda x: puntuacion_uso(x, visitas_prev), reverse=True)
            hijos_carpeta.append(crear_carpeta(sub, items_sub, id_seq))
            id_seq += 1

        items_directos = sorted(grupos.get(None, []), key=lambda x: puntuacion_uso(x, visitas_prev), reverse=True)
        hijos_carpeta.extend(items_directos)

        carpetas_finales.append(crear_carpeta(carpeta, hijos_carpeta, id_seq))
        id_seq += 1

        barra = "█" * max(1, int((total_carpeta / total) * 18))
        etiqueta = " [auto]" if carpeta in carpetas_auto else ""
        pts_c = puntuacion_carpeta(carpeta)
        print(f"  {C_BOLD}{carpeta + etiqueta:<28}{C_RESET} | {total_carpeta:<6} | {pts_c:<4} | {C_GREEN}{barra}{C_RESET}")
        for sub in subs:
            print(f"    {C_DIM}└─ {sub:<23}{C_RESET} | {len(grupos[sub]):<6} |")

    print("  " + "-" * 65)
    print(
        f"  Únicos: {C_BOLD}{len(enlaces_unicos)}{C_RESET} | "
        f"Excluidos: {C_YELLOW}{excluidos}{C_RESET} | "
        f"Duplicados: {C_YELLOW}{duplicados}{C_RESET} | "
        f"Sin uso (>={stale_days}d): {C_YELLOW}{len(inactivos)}{C_RESET}"
    )

    if args.check_urls:
        print(f"  URLs rotas/caídas detectadas: {C_RED}{len(rotos)}{C_RESET}")
        for item, motivo in rotos[:15]:
            print(f"    {C_RED}✗ {item.get('name', 'Sin título')[:45]} ({motivo}) -> {item.get('url', '')}{C_RESET}")

    if inactivos and args.show_stale:
        print(f"\n  {C_DIM}Marcadores con >= {stale_days} días desde su último uso respecto a la actividad de Brave:{C_RESET}")
        for item, dias in inactivos[:15]:
            print(f"    {C_DIM}- {item.get('name', 'Sin título')[:45]} [{dias} días]{C_RESET}")

    if otros_finales:
        print(f"\n  {C_DIM}Sin agrupar en 'Otros':{C_RESET}")
        for item in otros_finales:
            print(f"    {C_DIM}- {item.get('name', 'Sin título')} ({item.get('url', '')}){C_RESET}")

    if args.dry_run:
        print(f"\n  {C_YELLOW}[DRY-RUN] No se modificó el archivo de Brave ni el historial de uso.{C_RESET}")
        return

    backup_path = ruta_bookmarks.with_name(f"Bookmarks_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    shutil.copy2(ruta_bookmarks, backup_path)
    print(f"  {C_GREEN}[OK]{C_RESET} Backup: {backup_path.name}")

    roots["bookmark_bar"]["children"] = carpetas_finales + conservados
    if args.scope == "all":
        for k in ("other", "synced"):
            if isinstance(roots.get(k), dict):
                roots[k]["children"] = []  # ya consolidados en la barra
    data.pop("checksum", None)

    tmp = ruta_bookmarks.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=3, ensure_ascii=False)
    os.replace(tmp, ruta_bookmarks)


def main():
    parser = argparse.ArgumentParser(description="Organizador local y open-source de marcadores de Brave.")
    parser.add_argument("--dry-run", action="store_true", help="Simula la organización sin modificar Brave.")
    parser.add_argument("--no-restart", action="store_true", help="No reabre Brave automáticamente tras ordenar.")
    parser.add_argument("--config", type=str, default="reglas.json", help="Ruta al archivo JSON de reglas.")
    parser.add_argument("--usage-file", type=str, default="perfil_uso.json", help="Ruta al archivo de aprendizaje de uso.")
    parser.add_argument("--check-urls", action="store_true", help="Comprueba si las URLs responden vía HTTP.")
    parser.add_argument("--timeout", type=float, default=4.0, help="Tiempo máximo de espera por URL en segundos.")
    parser.add_argument("--stale-days", type=int, default=None, help="Días desde último uso para marcar inactivo.")
    parser.add_argument("--show-stale", action="store_true", help="Muestra listado de marcadores inactivos.")
    parser.add_argument("--move-stale", action="store_true", help="Mueve marcadores inactivos a 'Inactivos'.")
    parser.add_argument("--move-broken", action="store_true", help="Mueve URLs rotas a 'Rotos'.")
    parser.add_argument("--scope", choices=["bar", "all"], default="bar",
                        help="bar: solo la barra de marcadores (por defecto). all: barra + Otros + Móvil, consolidados en la barra.")
    parser.add_argument("--profile", type=str, default=None, help="Nombre de carpeta del perfil (Default, 'Profile 1'...).")
    parser.add_argument("--yes", "-y", action="store_true", help="No pedir confirmación antes de cerrar Brave.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args()

    if os.name == "nt":
        os.system("")
    print(f"{C_BOLD}{C_CYAN}=== BRAVE BOOKMARK ORGANIZER (PRO) ==={C_RESET}")

    base_dir = Path(__file__).resolve().parent
    cfg_path = Path(args.config) if Path(args.config).is_absolute() else base_dir / args.config
    uso_path = Path(args.usage_file) if Path(args.usage_file).is_absolute() else base_dir / args.usage_file

    cfg = cargar_o_crear_config(cfg_path)
    uso_data = cargar_perfil_uso(uso_path)

    if args.profile:
        ruta_objetivo = next(
            (b / args.profile / "Bookmarks" for b in dirs_user_data() if (b / args.profile / "Bookmarks").exists()), None
        )
        if not ruta_objetivo:
            print(f"{C_RED}[ERROR] No existe el perfil '{args.profile}'.{C_RESET}")
            return
    else:
        ruta_objetivo = obtener_ultimo_perfil_usado()
    if ruta_objetivo:
        print(f"{C_GREEN}[AUTO]{C_RESET} Último perfil: {C_BOLD}{ruta_objetivo.parent.name}{C_RESET}")
    else:
        archivos = buscar_archivos_bookmarks()
        if not archivos:
            print(f"{C_RED}[ERROR] No se encontró 'Bookmarks'.{C_RESET}")
            return
        ruta_objetivo = max(archivos, key=lambda p: p.stat().st_mtime)
        print(f"{C_YELLOW}[AUTO]{C_RESET} Perfil por fecha: {C_BOLD}{ruta_objetivo.parent.name}{C_RESET}")

    exe_brave = encontrar_ejecutable_brave()
    if not args.dry_run:
        if not args.yes:
            r = input("Se cerrará Brave para poder escribir los marcadores. ¿Continuar? [s/N] ")
            if r.strip().lower() not in ("s", "si", "sí", "y", "yes"):
                print("Cancelado.")
                return
        cerrar_brave()
    procesar_perfil(ruta_objetivo, cfg, uso_data, args)
    if not args.dry_run:
        guardar_perfil_uso(uso_path, uso_data)
        if not args.no_restart:
            abrir_brave(exe_brave)
    print(f"\n{C_GREEN}{C_BOLD}¡Proceso completado!{C_RESET}\n")


if __name__ == "__main__":
    main()