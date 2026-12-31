// ---- Campus Passport: find ten places, answer from what you see, collect the stamps. ----
const STOPS = [
  {id: 'gate', place: 'Main gate', name: 'Main gate', clue: 'Every visit starts here, at the big doors on the street.',
    ask: 'What colour are the big doors?', options: ['Green', 'Blue', 'Brown'], fact: 'Walkers use the small opening to the right of the doors.', icon: 'M4 21V7l8-4 8 4v14M4 21h16M12 3v18M8 10v7M16 10v7'},
  {id: 'emblem', at: [806, 733], anchor: [842, 40, 672], name: 'Campus emblem', clue: 'Just inside the gate, a star stands on steps beside the garden.',
    ask: 'What stands at the centre of the emblem?', options: ['A star', 'A bell', 'A book'], fact: 'It faces the gate, so it is the first landmark you meet inside.', icon: 'M12 3l2.6 5.600 6.100.7-4.500 4.200 1.200 6L12 16.500 6.600 19.500l1.200-6L3.300 9.300l6.100-.7z'},
  {id: 'relief', place: 'Gold statue and pool', name: 'Gold statue and pool', clue: 'Something golden sits above still water, beside the workshop.',
    ask: 'How many arms does the golden figure have?', options: ['Two', 'Four', 'Six'], right: 1, fact: 'The figure sits in an arched panel above a small planted pool.', icon: 'M3 17c2-2 4-2 6 0s4 2 6 0 4-2 6 0M3 21c2-2 4-2 6 0s4 2 6 0 4-2 6 0M7 14V8a5 5 0 0 1 10 0v6'},
  {id: 'mural', place: 'Painted wall · study area', name: 'Painted study wall', clue: 'Past F Block, students read beside a wall full of pictures.',
    ask: 'Which animal is painted on the wall?', options: ['A tiger', 'A peacock', 'An elephant'], right: 2, fact: 'The model shows a simplified redrawing of the real painting.', icon: 'M4 4h16v12H4zM4 13l5-5 4 4 3-2 4 4M9 20h6M12 16v4'},
  {id: 'canteen', place: 'Canteen · entrance 1', name: 'Canteen', clue: 'Follow your appetite to the hall with open sides.',
    ask: 'What covers the open sides of the hall?', options: ['Glass', 'Metal net', 'Curtains'], right: 1, fact: 'Two gates lead in. The tables are visible through the net.', icon: 'M5 9h11v6a4 4 0 0 1-4 4H9a4 4 0 0 1-4-4zM16 10h2a2.500 2.500 0 0 1 0 5h-2M8 3v3M12 3v3'},
  {id: 'temple', place: 'Saraswati Temple', name: 'Saraswati Temple', clue: 'Behind the blue gates sits the goddess of learning.',
    ask: 'What is Saraswati holding across her lap?', options: ['A veena', 'A drum', 'A flute'], fact: 'Students honour Saraswati as the goddess of knowledge, music and the arts.', icon: 'M12 3v3M6 11l6-5 6 5M5 11h14M7 11v9M17 11v9M4 20h16M10 20v-5h4v5'},
  {id: 'tennis', place: 'Table tennis', name: 'Table tennis', clue: 'Listen for a small ball bouncing under a roof near B Block.',
    ask: 'How many tables are there?', options: ['One', 'Two', 'Three'], right: 1, fact: 'The tables have their own roof, so games go on in the rain.', icon: 'M14.500 14.500a6 6 0 1 1 2-2zM12 15l5 5M19 5.500a1.500 1.500 0 1 0 .01 0'},
  {id: 'maker', place: 'Materials lab · entrance 1, Makerspace sign', name: 'Makerspace', clue: 'Look for a sign that tells you things get built here.',
    ask: 'What colour are the letters on the sign?', options: ['Red', 'White', 'Yellow'], right: 2, fact: 'The same door also leads to the Materials lab.', icon: 'M14 6a4 4 0 0 1 5-1l-3 3 1 2 2 .5 3-3a4 4 0 0 1-6 5L8 20.500a2 2 0 0 1-3-3L13 10a4 4 0 0 1 1-4z'},
  {id: 'stairs', place: 'Library · back stairs', name: 'Behind the Library', clue: 'Walk around the back of the Library to the stairs.',
    ask: 'What colour is the wall beside the stairs?', options: ['Yellow', 'Blue', 'Red'], right: 2, fact: 'You can climb the wide stairs to the first-floor doors. A spiral stair goes on to the roof.', icon: 'M4 20h4v-4h4v-4h4V8h4M4 20V4'},
  {id: 'court', place: 'Basketball court', name: 'Basketball court', clue: 'Finish on the open court between H Block and the Library.',
    ask: 'How many hoops can you count?', options: ['One', 'Two', 'Four'], right: 1, fact: 'The badminton court is close by, next to H Block.', icon: 'M12 3a9 9 0 1 0 .01 0M3 12h18M12 3v18M5.600 5.600c4 4 4 9 0 12.800M18.400 5.600c-4 4-4 9 0 12.800'},
].map(s => { const p = world.places.find(p => p.name === s.place); return {right: 0, ...p, ...s, title: s.name}; });
let sharpness = 1;      // share of the full resolution used by the last frame
const REACH = 34, SAVE = 'thapathali-passport';
const picture = s => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${s.icon}"/></svg>`;
const game = (() => {
  let done = new Set(), seconds = 0, playing = false, here = null, tried = false, away = new Set(), spoke = 0, finished = false, stood = at;
  try { const s = JSON.parse(localStorage.getItem(SAVE)); done = new Set(s.done.filter(id => STOPS.some(p => p.id === id))); seconds = Number(s.seconds) || 0; finished = done.size === STOPS.length; } catch {}
  const save = () => { try { localStorage.setItem(SAVE, JSON.stringify({done: [...done], seconds: Math.round(seconds)})); } catch {} };
  const clock = () => { const s = Math.round(seconds); return `${Math.floor(s / 60)} min ${s % 60} s`; };
  const left = () => STOPS.filter(s => !done.has(s.id));
  const marks = STOPS.map(s => { const m = document.createElement('div'); m.className = 'mark'; m.innerHTML = picture(s); m.style.visibility = 'hidden'; $('names').append(m); return m; });

  function next() { const s = left()[0] || null; setTarget(s); return s; }
  function count() {
    $('stamps').textContent = `${done.size}/${STOPS.length}`;
    $('passport').setAttribute('aria-label', `Passport, ${done.size} of ${STOPS.length} stamps`);
    marks.forEach((m, i) => m.classList.toggle('got', done.has(STOPS[i].id)));
  }
  function chime() {
    try {
      const a = chime.audio ??= new AudioContext(), t = a.currentTime;
      [523.250, 659.250, 783.990].forEach((f, i) => {
        const o = a.createOscillator(), g = a.createGain(); o.type = 'triangle'; o.frequency.value = f;
        g.gain.setValueAtTime(0, t + i * .09); g.gain.linearRampToValueAtTime(.12, t + i * .09 + .02); g.gain.exponentialRampToValueAtTime(.001, t + i * .09 + .7);
        o.connect(g).connect(a.destination); o.start(t + i * .09); o.stop(t + i * .09 + .75);
      });
    } catch {}
  }
  function show(stop) {
    here = stop; tried = false;
    $('quest').hidden = !stop; document.body.classList.toggle('asking', !!stop);
    if (!stop) return;
    $('questName').textContent = stop.name; $('questText').textContent = stop.ask; $('questNote').textContent = 'Look around, then choose.';
    $('answers').replaceChildren(...stop.options.map((o, i) => {
      const b = document.createElement('button'), k = document.createElement('kbd');
      k.textContent = i + 1; b.append(k, o); b.onclick = () => answer(i); return b;
    }));
  }
  function answer(i) {
    if (!here || overview || !here.options[i] || done.has(here.id)) return;
    const b = $('answers').children[i];
    if (i !== here.right) { b.disabled = true; tried = true; $('questNote').textContent = 'Not that one. Take another look around.'; view.focus(); return; }
    const stop = here; done.add(stop.id); finished = done.size === STOPS.length; save(); count(); chime();
    const following = next();
    $('questText').textContent = stop.fact;
    $('questNote').textContent = following ? `Next: ${following.clue}` : '';
    const ok = document.createElement('button'); ok.className = 'go'; ok.textContent = following ? 'Keep walking' : 'See your passport';
    ok.onclick = () => { show(null); view.focus(); if (!following) openBook(); wake(); };
    $('answers').replaceChildren(ok);
    const s = $('stamped'); s.innerHTML = picture(stop); s.classList.remove('hit'); void s.offsetWidth; s.classList.add('hit');
    view.focus(); wake();
  }
  function openBook() {
    if (dialogOpen()) return;
    release();
    const all = done.size === STOPS.length;
    $('bookTitle').textContent = all ? 'Passport complete' : 'Campus passport';
    $('bookNote').textContent = all ? `You found all ten places in ${clock()} of walking. The campus stays open, so keep exploring.`
      : done.size ? `${done.size} of ${STOPS.length} stamps so far. Pick any place to get directions.` : 'Find each place and answer its question to earn the stamp. Pick any place to get directions.';
    $('pages').replaceChildren(...STOPS.map(s => {
      const li = document.createElement('li'), b = document.createElement('button'), got = done.has(s.id);
      b.className = got ? 'stamp got' : 'stamp'; b.innerHTML = `<i>${picture(s)}</i>`;
      const n = document.createElement('b'), c = document.createElement('small'); n.textContent = s.name; c.textContent = got ? 'Stamped' : s.clue; b.append(n, c);
      // Choosing a stamp also starts the passport for someone who was only exploring.
      b.onclick = () => { playing = true; setTarget(s); $('book').close(); }; li.append(b); return li;
    }));
    $('again').hidden = !done.size; $('again').textContent = 'Start again';
    $('book').showModal(); $('bookClose').focus();
  }
  $('passport').onclick = openBook;
  $('bookClose').onclick = () => $('book').close();
  $('book').onclick = e => { if (e.target === $('book')) $('book').close(); };
  $('again').onclick = () => {
    if ($('again').textContent === 'Start again') { $('again').textContent = 'Clear all stamps?'; return; }
    done.clear(); seconds = 0; finished = false; away.clear(); save(); count(); show(null); $('book').close(); start(true);
  };
  function start(quest) {
    playing = quest; away.clear(); show(null); velocity = [0, 0];
    at = [...world.spawn]; yaw = 0; pitch = world.places[0].pitch; high = world.eye + walker.floor(at);
    if (quest) next(); else setTarget(null);
    setOverview(false, 3200); view.focus(); wake();
  }
  // The welcome screen sits over the live campus, seen from above.
  $('play').onclick = () => { $('welcome').returnValue = 'play'; $('welcome').close(); };
  $('roam').onclick = () => { $('welcome').returnValue = 'roam'; $('welcome').close(); };
  $('welcome').onclose = () => {
    document.body.classList.remove('title');
    start($('welcome').returnValue !== 'roam');
  };
  for (const d of ['book']) $(d).onclose = () => { view.focus(); wake(); };
  addEventListener('keydown', e => {
    if (dialogOpen() || !alive || benchmark || e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.code === 'KeyP') { openBook(); e.preventDefault(); }
    else if (here && !overview && !e.repeat && /^(Digit|Numpad)[1-3]$/.test(e.code)) { const n = Number(e.code.slice(-1)) - 1; if (done.has(here.id)) $('answers').firstElementChild.click(); else answer(n); }
  });
  addEventListener('pagehide', save);
  return {
    get playing() { return playing; }, get done() { return done; }, answer, openBook,
    progress(part) { $('loading').firstElementChild.style.width = Math.round(part * 100) + '%'; $('loadText').textContent = part < 1 ? `Loading the campus, ${Math.round(part * 100)}%` : 'Preparing the view'; },
    ready(skip) {
      count();
      if (skip) { document.body.classList.remove('title'); $('welcome').onclose = null; if ($('welcome').open) $('welcome').close(); playing = resumed ? resumed.playing : !benchmark; if (resumed && playing) next(); return; }
      $('loading').hidden = $('loadText').hidden = true;
      $('play').hidden = $('roam').hidden = false;
      if (done.size && done.size < STOPS.length) $('play').textContent = `Continue, ${done.size} of ${STOPS.length} stamps`;
      if (done.size === STOPS.length) $('play').textContent = 'Walk again';
      $('play').focus();
    },
    failed() { document.body.classList.remove('title'); $('welcome').onclose = null; $('welcome').close(); $('quest').hidden = true; $('passport').disabled = true; },
    tick(dt) {
      if ($('quest').hidden !== (!here || overview)) $('quest').hidden = !here || overview;      // questions wait while the campus is seen from above
      const walked = at[0] !== stood[0] || at[1] !== stood[1]; stood = at;
      if (overview || flight || benchmark || dialogOpen()) return;
      if (playing && !finished && walked) seconds += Math.min(dt, .1);
      if (here && Math.hypot(here.at[0] - at[0], here.at[1] - at[1]) > REACH * 1.500) show(null);
      if (here || !playing) return;
      const found = STOPS.find(s => !done.has(s.id) && Math.hypot(s.at[0] - at[0], s.at[1] - at[1]) < REACH);
      if (found) show(found);
    },
    // Icons float over the places still to find.
    mark(project) {
      STOPS.forEach((s, i) => {
        const [x, y, z, far] = project([s.anchor[0], s.anchor[1] + 14, s.anchor[2]]), m = marks[i];
        const ok = playing && !dialogOpen() && !done.has(s.id) && z > 2 && (overview || s === target || far < 260) && x > 20 && x < innerWidth - 20 && y > 60 && y < innerHeight - 40;
        m.style.visibility = ok ? 'visible' : 'hidden';
        m.classList.toggle('aim', s === target);
        if (ok) m.style.transform = `translate(${x}px,${y}px) translate(-50%,-150%)`;
      });
    },
  };
})();
