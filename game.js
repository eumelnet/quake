// GPL-2.0 · WebQuake browser launcher and in-memory PAK adapter.
(() => {
  const boot = window.onload;
  window.onload = null;
  const form = document.querySelector('#progress form');
  const status = form.querySelector('output');
  const button = form.querySelector('button');
  const manual = document.querySelector('#manual');
  const picker = manual.querySelector('input');
  const level = document.querySelector('#level');
  const skill = document.querySelector('#skill');
  const names = ['pak0.pak', 'pak1.pak'];
  const assets = new Map();
  let remote = false;

  // Load each archive once instead of synchronously fetching every individual
  // texture and sound. Later PAKs override earlier ones, as in Quake.
  function indexPak(buffer, name) {
    const view = new DataView(buffer);
    if (buffer.byteLength < 12 || view.getUint32(0, true) !== 0x4b434150) throw Error(`${name}: kein PAK-Archiv`);
    const offset = view.getUint32(4, true);
    const length = view.getUint32(8, true);
    if (!length || length % 64 || offset + length > buffer.byteLength) throw Error(`${name}: ungültiges Verzeichnis`);
    if (length !== 339 * 64 || CRC.Block(new Uint8Array(buffer, offset, length)) !== 32981) COM.modified = true;
    const entries = [];
    for (let i = offset; i < offset + length; i += 64) {
      const filename = Q.memstr(new Uint8Array(buffer, i, 56)).toLowerCase();
      const start = view.getUint32(i + 56, true);
      const size = view.getUint32(i + 60, true);
      if (start + size > buffer.byteLength) throw Error(`${name}: ${filename} unvollständig`);
      assets.set(filename, () => buffer.slice(start, start + size));
      entries.push({name: filename, filepos: start, filelen: size});
    }
    return entries;
  }

  async function load() {
    const selected = new Map(Array.from(picker.files, f => [f.name.toLowerCase(), f]));
    const buffers = await Promise.all(names.map(async name => {
      const file = remote ? await fetch('id1/' + name) : selected.get(name);
      if (!file || file.ok === false) throw Error(`${name} fehlt`);
      return file.arrayBuffer();
    }));
    assets.clear();
    const packs = new Map(names.map((name, i) => ['id1/' + name, indexPak(buffers[i], name)]));
    for (const file of ['gfx/pop.lmp', 'progs.dat', 'maps/start.bsp', `maps/${level.value}.bsp`]) {
      if (!assets.has(file)) throw Error(`Vollversion benötigt: ${file} fehlt`);
    }
    COM.LoadPackFile = path => packs.get(path);
    COM.LoadFile = path => {
      const key = path.toLowerCase();
      const saved = localStorage.getItem('Quake.id1/' + key);
      return saved !== null ? Q.strmem(saved) : assets.get(key)?.();
    };
  }

  level.onchange = () => { skill.hidden = level.value === 'start'; };
  level.onchange();
  function chooseLocal() {
    remote = false;
    manual.hidden = false;
    button.disabled = picker.files.length < 2;
  }
  picker.onchange = chooseLocal;
  Promise.all(names.map(name => fetch('id1/' + name, {method: 'HEAD'})))
    .then(results => {
      if (!results.every(r => r.ok)) throw Error();
      remote = true;
      button.disabled = false;
      status.textContent = 'Vollversion · beide PAK-Dateien gefunden';
    }).catch(() => {
      chooseLocal();
      status.textContent = 'Deine Dateien bleiben im Browser.';
    });

  form.onsubmit = async event => {
    event.preventDefault();
    button.disabled = true;
    status.textContent = 'Spieldaten werden geladen …';
    if (document.querySelector('#full').checked && document.fullscreenEnabled) {
      document.documentElement.requestFullscreen().catch(console.warn);
    }
    try {
      await load();
    } catch (err) {
      chooseLocal();
      status.textContent = err.message;
      return;
    }
    const initArgs = COM.InitArgv;
    COM.InitArgv = argv => initArgs([argv[0], '-nocdaudio', '+skill', skill.value, '+map', level.value]);
    document.body.style.cursor = 'none';
    boot();
    Cmd.text += 'bind w +forward\nbind s +back\nbind a +moveleft\nbind d +moveright\nbind SPACE +jump\nbind MOUSE1 +attack\nbind F2 menu_save\nbind F3 menu_load\nbind F4 toggleconsole\n+mlook\n';
  };
})();
