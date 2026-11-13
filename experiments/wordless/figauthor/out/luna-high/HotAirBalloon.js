class HotAirBalloon extends FigBase {
  constructor(host, P) { super(host, P, 640, 440); }

  draw(s) {
    this.begin();
    if (!s.show) return this.end();

    const cx = 270, cy = 145, R = 112;
    const neckL = 258, neckR = 282, neckTop = 235, neckBot = 285;
    const basketL = 225, basketR = 315, basketTop = 322, basketBot = 370;

    // Dense cooler air outside the balloon.
    for (let ix = 0; ix < 15; ix++) {
      for (let iy = 0; iy < 9; iy++) {
        const x = 42 + ix * 39;
        const y = 42 + iy * 31;
        const dx = x - cx, dy = y - cy;
        const outsideBalloon = Math.hypot(dx, dy) > R + 17;
        const clearBelow = !(x > 205 && x < 335 && y > 250);
        if (outsideBalloon && clearBelow) {
          const rr = 1.5 + ((ix * 3 + iy * 5) % 3) * 0.35;
          sv("circle", {
            cx: x, cy: y, r: rr,
            class: this.cls("rho_out"),
            fill: this.on(s, "rho_out") ? "var(--c)" : MUTE,
            opacity: this.on(s, "rho_out") ? .9 : .58
          }, this.g);
        }
      }
    }

    // Balloon envelope and short neck.
    sv("circle", {
      cx, cy, r: R,
      fill: "#222832",
      stroke: WALL,
      "stroke-width": 4
    }, this.g);

    sv("rect", {
      x: neckL, y: neckTop, width: neckR - neckL, height: neckBot - neckTop,
      fill: "#222832"
    }, this.g);

    sv("path", {
      d: `M${neckL},${neckTop} L${neckL},${neckBot} L${neckR},${neckBot} L${neckR},${neckTop}`,
      fill: "none",
      stroke: WALL,
      "stroke-width": 4
    }, this.g);

    // Sparse hot-air particles inside.
    const inner = [
      [224, 91], [266, 69], [316, 91], [190, 139],
      [245, 132], [294, 121], [350, 143], [215, 181],
      [273, 173], [326, 191], [250, 219], [302, 226]
    ];
    for (let i = 0; i < inner.length; i++) {
      const [x, y] = inner[i];
      sv("circle", {
        cx: x, cy: y, r: 2.7,
        class: this.cls("rho_in"),
        fill: this.on(s, "rho_in") ? "var(--c)" : MUTE,
        opacity: this.on(s, "rho_in") ? .95 : .72
      }, this.g);
    }

    // Suspension ropes and basket.
    this.walls([[neckL + 2, neckBot], [238, basketTop]], 3);
    this.walls([[neckR - 2, neckBot], [302, basketTop]], 3);

    sv("rect", {
      x: basketL, y: basketTop, width: basketR - basketL, height: basketBot - basketTop,
      rx: 5, fill: "#515762", stroke: WALL, "stroke-width": 3
    }, this.g);
    sv("line", {
      x1: basketL + 8, y1: basketTop + 10,
      x2: basketR - 8, y2: basketTop + 10,
      stroke: "#858b94", "stroke-width": 2
    }, this.g);

    // Inside temperature indicator: rising heat waves.
    if (this.on(s, "T_in")) {
      for (const x of [248, 270, 292]) {
        sv("path", {
          d: `M${x},205 q-8,-8 0,-16 q8,-8 0,-16`,
          fill: "none",
          stroke: "var(--c)",
          "stroke-width": 3,
          "stroke-linecap": "round",
          class: this.cls("T_in")
        }, this.g);
      }
    }

    // Outside temperature indicator: cool-air stream marks.
    if (this.on(s, "T_out")) {
      for (const y of [92, 113, 134]) {
        sv("path", {
          d: `M438,${y} q10,-7 20,0 q10,7 20,0`,
          fill: "none",
          stroke: "var(--c)",
          "stroke-width": 2.5,
          "stroke-linecap": "round",
          class: this.cls("T_out")
        }, this.g);
      }
    }

    // Radius from the centre of the balloon.
    if (this.on(s, "r")) {
      sv("circle", { cx, cy, r: 4, fill: "var(--c)", class: this.cls("r") }, this.g);
      this.dim(cx, cy, cx + R, cy, this.cls("r"));
    }

    // Atmospheric pressure acting inward from the surrounding air.
    if (this.on(s, "P_atm")) {
      this.arrow(118, 145, 148, 145, this.cls("P_atm"), 3, 9);
      this.arrow(422, 145, 392, 145, this.cls("P_atm"), 3, 9);
      this.arrow(270, 16, 270, 35, this.cls("P_atm"), 3, 8);
      this.arrow(159, 230, 181, 216, this.cls("P_atm"), 3, 8);
    }

    // Short tangential arrows showing membrane tension.
    if (this.on(s, "tension")) {
      const angles = [-2.45, -0.72, 0.72, 2.42];
      for (const a of angles) {
        const px = cx + (R - 4) * Math.cos(a);
        const py = cy + (R - 4) * Math.sin(a);
        const tx = -Math.sin(a) * 22;
        const ty = Math.cos(a) * 22;
        this.arrow(px - tx * .35, py - ty * .35, px + tx * .65, py + ty * .65,
          this.cls("tension"), 3, 8);
      }
    }

    // Upward lift / load capacity from the basket region.
    if (this.on(s, "m_lift")) {
      this.arrow(395, 358, 395, 264, this.cls("m_lift"), 6, 15);
    }

    // Exactly one label for every slot.
    this.lab(s, "r", 338, 158, -50, -50);
    this.lab(s, "T_in", 270, 108, -50, -50);
    this.lab(s, "T_out", 500, 96, 0, -50);
    this.lab(s, "P_atm", 500, 226, 0, -50);
    this.lab(s, "tension", 414, 61, 0, -50);
    this.lab(s, "rho_in", 270, 210, -50, -50);
    this.lab(s, "rho_out", 500, 174, 0, -50);
    this.lab(s, "m_lift", 410, 310, 0, -50);

    this.end();
  }
}