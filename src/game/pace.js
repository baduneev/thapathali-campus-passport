    // Turning the view counts as moving. A short hold avoids switching sharpness between two mouse events.
    if (busy || yaw !== facing[0] || pitch !== facing[1]) movedAt = now;
    facing = [yaw, pitch]; busy = busy || now - movedAt < 160; turn++;
    // The view from above draws everything, so it has its own setting and does not soften the walk that follows.
    const above = flight || overview;
    const chip = readClock();      // graphics time of a recent frame in ms, or 0 when the browser does not tell
    // Keep the selected look and lighting through slow frames. Only the player changes modes.
    // Moving frames give up a little resolution when this computer needs it. Standing still is always at full quality.
    if (!benchmark && last && gap < 2000 && !above) {
      average += (gap - average) * .1;
      slow = gap > 21 ? slow + (gap > 60 ? 2.5 : 1) : Math.max(0, slow - .34); quick = gap < 18 ? quick + 1 : 0;
      // Phones saving power draw 30 frames a second however little there is to draw. If fewer pixels bring nothing, give the sharpness back.
      if (trial > 0 && --trial === 0) {
        if (average > trialGap * 1.15) motion = LOWEST;             // it did help, so keep the lower setting
        else capped = average;
      }
      if (capped) { if (Math.abs(average - capped) > capped * .15) capped = 0; else slow = 0; }
      if (trial) slow = 0;
      if (slow > 4 && chip && chip < 9) slow = 0;                   // the processor is the slow part, so fewer pixels would not help
      if (slow > 4 && motion > LOWEST) {
        motion = Math.max(LOWEST, motion * (chip ? clamp(Math.sqrt(11 / chip), .7, .94) : gap > 60 ? .75 : .9)); slow = 0; patience = Math.min(3000, patience * 1.5);
        if (motion === LOWEST) settle = 45;
      }
      if (!chip && settle > 0 && --settle === 0 && average > 28 && average < 38) { trialGap = average; trial = 60; motion = 1; }
      if (slow > 40 && samples > 2) { samples = 2; roomW = 0; slow = 0; }
      if (quick > patience && motion < 1) { motion = Math.min(1, motion * 1.08); quick = 0; }
    }
    quality = sharpness = busy && !benchmark ? (above ? Math.min(motion, .72) : motion) : 1;
    // While standing, trees and clouds move at half the screen rate, or less when a full-quality frame is heavy.
    // An idle graphics chip slows its own clock, so readings up to about 22 ms are normal here.
    if (!busy && chip) resting = clamp(Math.ceil(chip / 11), touch ? 3 : 2, 6);
