// Where the visitor stood when the graphics stopped, kept for one reload in this tab.
const RETURN = 'thapathali-return', LOST = 'thapathali-lost';
const resumed = (() => {
  try {
    const s = JSON.parse(sessionStorage.getItem(RETURN)); sessionStorage.removeItem(RETURN);
    return s && [...s.at, s.yaw, s.pitch].every(Number.isFinite) && walker.clear(s.at, Infinity) > -.05 ? s : null;
  } catch { return null; }
})();
function comeBack() {
  try {
    if (benchmark || Date.now() - Number(sessionStorage.getItem(LOST)) < 20000) return false;      // stopped twice in a row, so explain instead
    sessionStorage.setItem(LOST, Date.now());
    if (!document.body.classList.contains('title')) sessionStorage.setItem(RETURN, JSON.stringify({at, yaw, pitch, light: lighting.value, playing: game.playing}));
  } catch { return false; }
  alive = false;
  if (document.hidden) document.addEventListener('visibilitychange', () => location.reload(), {once: true}); else location.reload();
  return true;
}
