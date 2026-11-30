document.addEventListener('DOMContentLoaded', function() {
  const editor = document.getElementById('editor');
  const catInput = document.getElementById('catInput');
  const subInput = document.getElementById('subInput');
  const kwInput = document.getElementById('kwInput');

  const DEFAULT_RULES = {
    min_para_carpeta_auto: 3,
    stale_days: 90,
    mover_inactivos: false,
    mover_rotos: false,
    aprender_de_uso: true,
    reddit_a_home: true,
    excluir_substrings: ["isardvdi", "gestioeducativa.gencat.cat", "empresaiformacio.org", "sbid"],
    estructura: {
      Redes: {
        Twitch: ["twitch.tv", "nightbot.tv", "streamlabs.com", "kick.com"],
        Discord: ["discord.com", "discord.gg", "mee6.xyz"],
        Herramientas: ["ssstwitter.com"],
        _general: ["youtube.com", "x.com", "twitter.com", "reddit.com", "mixcloud.com"]
      },
      Motor: {
        Setups: ["setup", "iraceplan.com", "tracktitan.io", "briankoponen.com", "ultimatesetuphub.com", "simracingsetup.com", "f1setup.it", "f1laps.com"],
        F1: ["formula1.com", "f1", "burnoutf1.com", "soymotor.com", "flipax.es", "tiroalpalo.me", "tfeed.net", "tokyvideo.com", "racenet.com"],
        iRacing: ["iracing.com", "iracing.es", "garage61.net", "worldsimseries.com", "pitskill.io"],
        Assetto: ["assetto", "assettoworld.com", "assettorallygrb.wixsite.com"],
        _general: ["simagic.com", "asetek.com", "moza", "fanatec.com"]
      },
      Gaming: {
        "EA FC": ["futbin.com", "easysbc.io", "paletools", "ea.com", "fifa"],
        "NBA 2K": ["2kdb.net", "lockercodes.io"],
        Mods: ["promods.net", "truckersmp.com", "krashnz.com", "modsfire.com", "steamunlocked.net"],
        Tiendas: ["eneba.com", "instant-gaming.com", "pccomponentes.com", "lifeinformatica.com", "gumroad.com", "steampowered.com"],
        _general: ["rockstargames.com", "geoguessr.com"]
      },
      Deportes: {
        Directos: ["fctv33.homes", "pirlotves.net", "pirlotv.fr", "rojadirectvonline.pl", "fbstream.me", "nbastreams.app", "streambible.org"],
        NBA: ["nba.com", "basketball-reference.com"],
        Fútbol: ["laliga.com", "onefootball.com"],
        _general: []
      },
      Finanzas: {
        Cripto: ["btcusd", "dexrp.org", "waltio.com", "delta.app", "ledger.com", "crypto", "bitcoin"],
        Bolsa: ["etoro.com", "etoroview.etoro.app", "fiscal.ai", "financial-hub.es", "berkshire", "portfolio"],
        _general: ["tradingview.com", "marketcapof.com"]
      },
      Herramientas: {
        IA: ["chatgpt.com", "deepseek.com", "claude.ai", "openai.com", "gemini.google.com", "aistudio.google.com", "antigravity.google.com", "arena.ai", "chat.z.ai", "ollama.com", "bypassai.ai", "getmerlin.in"],
        _general: ["bing.com", "watermarkly.com", "online-sim.pro", "capcut.com"]
      },
      Dev: {
        Cloud: ["cloudflare.com", "dash.cloudflare.com", "workers.dev", "pages.dev", "aws.amazon.com", "azure.microsoft.com", "vercel.com", "netlify.com"],
        Seguridad: ["infisical.com", "tryhackme.com"],
        _general: ["github.com", "resend.com", "localhost"]
      },
      Correo: { _general: ["mail.google.com", "accounts.google.com", "maps.google.com"] },
      Música: { _general: ["spotify.com", "open.spotify.com", "music.youtube.com", "music.amazon"] },
      Medios: { _general: ["wsj.com", "investing.com", "cnbc.com", "elconfidencial.com", "plex.tv", "nsfwyoutube.com"] }
      }
    };

  function resetRules() {
    editor.value = JSON.stringify(DEFAULT_RULES, null, 2);
  }

  resetRules();

  function addRule() {
    const cat = catInput.value.trim();
    const sub = subInput.value.trim() || "_general";
    const kws = kwInput.value.split(",").map(s => s.trim()).filter(Boolean);
    if (!cat || !kws.length) return;
    const obj = JSON.parse(editor.value);
    obj.estructura[cat] = obj.estructura[cat] || { _general: [] };
    obj.estructura[cat][sub] = obj.estructura[cat][sub] || [];
    for (const kw of kws) { if (!obj.estructura[cat][sub].includes(kw)) obj.estructura[cat][sub].push(kw); }
    editor.value = JSON.stringify(obj, null, 2);
  }

  function downloadRules() {
    const blob = new Blob([editor.value], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "reglas.json";
    a.click();
  }

  function copyRules() {
    navigator.clipboard.writeText(editor.value);
  }

  document.getElementById('addRuleBtn').addEventListener('click', addRule);
  document.getElementById('downloadRulesBtn').addEventListener('click', downloadRules);
  document.getElementById('copyRulesBtn').addEventListener('click', copyRules);
  document.getElementById('resetRulesBtn').addEventListener('click', resetRules);
});
