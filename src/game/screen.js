  // Draw into a buffer that is allocated once. Its used area can change every frame, so sharpness changes never stall.
  const frameBuffer = gl.createFramebuffer(), flatBuffer = gl.createFramebuffer(), store = [gl.createRenderbuffer(), gl.createRenderbuffer(), gl.createRenderbuffer()];
  let samples = Math.min(4, gl.getParameter(gl.MAX_SAMPLES));
  let roomW = 0, roomH = 0;
  function openFrame(W, H, w, h) {
    if (W !== roomW || H !== roomH) {
      roomW = W; roomH = H;
      const attach = (buffer, at, rb, format, n) => {
        gl.bindFramebuffer(gl.FRAMEBUFFER, buffer); gl.bindRenderbuffer(gl.RENDERBUFFER, rb);
        gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, format, W, H); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, at, gl.RENDERBUFFER, rb);
      };
      attach(frameBuffer, gl.COLOR_ATTACHMENT0, store[0], gl.RGBA8, samples);
      attach(frameBuffer, gl.DEPTH_STENCIL_ATTACHMENT, store[1], gl.DEPTH24_STENCIL8, samples);
      attach(flatBuffer, gl.COLOR_ATTACHMENT0, store[2], gl.RGBA8, 0);
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, frameBuffer);
    gl.viewport(0, 0, w, h); gl.clear(gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT);
  }
  function closeFrame(W, H, w, h) {
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, frameBuffer); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, flatBuffer);
    gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.COLOR_BUFFER_BIT, gl.NEAREST);
    gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER, [gl.COLOR_ATTACHMENT0, gl.DEPTH_STENCIL_ATTACHMENT]);
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, flatBuffer); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, null);
    gl.blitFramebuffer(0, 0, w, h, 0, 0, W, H, gl.COLOR_BUFFER_BIT, w === W ? gl.NEAREST : gl.LINEAR);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }
  // The graphics chip's own clock, where the browser offers it. One reading at a time.
  const clock = gl.getExtension('EXT_disjoint_timer_query_webgl2');
  let reading = null, asked = false, chipTime = 0;
  function startClock() { if (clock && !reading) { reading = gl.createQuery(); gl.beginQuery(clock.TIME_ELAPSED_EXT, reading); asked = true; } }
  function stopClock() { if (asked) { gl.endQuery(clock.TIME_ELAPSED_EXT); asked = false; } }
  function readClock() {
    if (reading && gl.getQueryParameter(reading, gl.QUERY_RESULT_AVAILABLE)) {
      if (!gl.getParameter(clock.GPU_DISJOINT_EXT)) chipTime = gl.getQueryParameter(reading, gl.QUERY_RESULT) / 1e6;
      gl.deleteQuery(reading); reading = null;
    }
    return chipTime;
  }
