    const real = realistic && rich;
    const aim = p => {
      gl.useProgram(p.program);
      gl.uniform3fv(p.at('rightAxis'), right); gl.uniform3fv(p.at('upAxis'), up); gl.uniform3fv(p.at('ahead'), ahead); gl.uniform2fv(p.at('focal'), focal);
      if (real && p !== depthOnly) gl.uniform1f(p.at('clockS'), clockS);
    };
    const paintSky = p => { aim(p); gl.bindVertexArray(empty); gl.depthMask(false); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.depthMask(true); };
    if (real) {
      const seen = inView(right, up, ahead, focal);
      // Depth alone comes first, a hair further away, so each solid pixel is shaded once. The sky fills what is left.
      aim(depthOnly); gl.uniform3fv(depthOnly.at('eye'), shot.eye); gl.bindVertexArray(mesh);
      gl.colorMask(false, false, false, false); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 1);
      drawRuns(seen[0]);
      gl.disable(gl.POLYGON_OFFSET_FILL); gl.colorMask(true, true, true, true);
      [rich.solid, rich.scene].forEach((p, leafy) => { aim(p); gl.uniform3fv(p.at('eye'), shot.eye); gl.bindVertexArray(mesh); drawRuns(seen[leafy]); });
      paintSky(rich.back);
    } else {
      paintSky(back); aim(scene); gl.uniform3fv(scene.at('eye'), shot.eye);
      gl.uniform1i(scene.at('evidence'), 0); gl.uniform1i(scene.at('shadow'), 0);
      gl.bindVertexArray(mesh); gl.drawElements(gl.TRIANGLES, packed.normalIndices, gl.UNSIGNED_INT, 0);
    }
