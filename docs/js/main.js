(() => {
  const $ = id => document.getElementById(id);
  const editor = $('editor'), status = $('status'), toast = $('toast');
  let defaults = { min_para_carpeta_auto: 3, stale_days: 90, estructura: {} };
  let timer;

  const say = msg => {
    toast.textContent = msg; toast.classList.add('show');
    clearTimeout(timer); timer = setTimeout(() => toast.classList.remove('show'), 1800);
  };
  const validate = () => {
    try {
      const o = JSON.parse(editor.value);
      if (typeof o.estructura !== 'object' || o.estructura === null) throw new Error('Falta «estructura»');
      status.textContent = 'JSON válido'; status.className = 'status ok'; return o;
    } catch (e) {
      status.textContent = 'JSON no válido: ' + e.message; status.className = 'status err'; return null;
    }
  };
  const reset = () => {
    localStorage.removeItem('sort_rules');
    editor.value = JSON.stringify(defaults, null, 2);
    validate();
  };
  const applyRules = () => {
    const o = validate();
    if (!o) return say('Corrige el JSON primero');
    localStorage.setItem('sort_rules', JSON.stringify(o, null, 2));
    say('Reglas aplicadas y guardadas');
  };

  const addRule = () => {
    const cat = $('catInput').value.trim();
    const sub = $('subInput').value.trim() || '_general';
    const kws = $('kwInput').value.split(',').map(s => s.trim()).filter(Boolean);
    if (!cat || !kws.length) return say('Indica carpeta y al menos un dominio');
    const o = validate();
    if (!o) return say('Corrige el JSON primero');
    const grupo = (o.estructura[cat] ??= { _general: [] });
    const lista = (grupo[sub] ??= []);
    kws.forEach(k => { if (!lista.includes(k)) lista.push(k); });
    editor.value = JSON.stringify(o, null, 2); validate();
    say('Regla añadida a «' + cat + '»');
  };

  const copy = async text => {
    try { await navigator.clipboard.writeText(text); say('Copiado'); }
    catch { say('No se pudo copiar'); }
  };

  $('addRuleBtn').onclick = addRule;
  $('resetRulesBtn').onclick = reset;
  $('applyRulesBtn').onclick = applyRules;
  $('copyRulesBtn').onclick = () => validate() && copy(editor.value);
  $('downloadRulesBtn').onclick = () => {
    if (!validate()) return say('Corrige el JSON primero');
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([editor.value], { type: 'application/json' }));
    a.download = 'reglas.json'; a.click(); URL.revokeObjectURL(a.href);
  };
  editor.addEventListener('input', validate);
  document.querySelectorAll('.cmd').forEach(c =>
    c.querySelector('.copy').onclick = () => copy(c.querySelector('code').textContent));

  // Misma configuración por defecto que el script (docs/presets/default.json)
  fetch('presets/default.json').then(r => r.json()).then(j => { defaults = j; }).catch(() => {}).finally(() => {
    const saved = localStorage.getItem('sort_rules');
    if (saved) { editor.value = saved; validate(); } else { reset(); }
  });
})();
