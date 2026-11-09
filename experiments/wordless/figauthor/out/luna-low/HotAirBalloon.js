class HotAirBalloon extends FigBase {
  constructor(host, P) { super(host, P, 640, 440); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();

    const cx = 300, cy = 150, R = 128;
    const neckY = cy + R - 2;
    const basketX = 300, basketY = 365;

    // Cooler outside air: dense, deterministic particles around the balloon.
    const outside = [
      [38,72],[76,118],[44,182],[82,242],[34,315],[102,350],
      [148,48],[194,78],[242,38],[356,42],[408,76],[462,48],
      [530,86],[590,58],[564,142],[610,190],[558,235],[604,286],
      [520,318],[462,350],[408,300],[194,328],[136,286],[76,270],
      [18,225],[118,170],[470,172],[548,190],[70,382],[170,400],
      [420,402],[522,390],[600,350]
    ];
    for (let i = 0; i < outside.length; i++) {
      const [x, y] = outside[i];
      const c = this.on(s, "rho_out") ? this.cls("rho_out") : "";
      sv("circle", { cx: x, cy: y, r: 3.2, fill: this.on(s, "rho_out") ? "var(--c)" : MUTE, class: c, opacity: .8 }, this.g);
    }

    // Balloon envelope and hot air.
    sv("circle", { cx, cy, r: R, fill: "#4d5968", opacity: .18 }, this.g);
    sv("path", {
      d: `M${cx - 21},${neckY - 2} L${cx - 17},${neckY + 30} Q${cx},${neckY + 38} ${cx + 17},${neckY + 30} L${cx + 21},${neckY - 2}`,
      fill: "#4d5968", opacity: .25, stroke: WALL, "stroke-width": 3
    }, this.g);
    sv("circle", { cx, cy, r: R, fill: "none", stroke: WALL, "stroke-width": 4 }, this.g);

    // Sparse hot-air particles.
    const inside = [
      [255,91],[288,69],[330,81],[365,105],[231,135],[272,122],
      [315,112],[350,140],[387,132],[248,178],[290,164],[335,181],
      [370,190],[269,218],[313,232],[351,215],[302,263],[342,255]
    ];
    for (let i = 0; i < inside.length; i++) {
      const [x, y] = inside[i];
      const c = this.on(s, "rho_in") ? this.cls("rho_in") : "";
      sv("circle", { cx: x, cy: y, r: 3.2, fill: this.on(s, "rho_in") ? "var(--c)" : WATERE, class: c, opacity: .9 }, this.g);
    }

    // Small temperature markers, each tied to its quantity.
    sv("circle", {
      cx: 300, cy: 150, r: 7,
      fill: this.on(s, "T_in") ? "var(--c)" : "#e07a45",
      class: this.cls("T_in")
    }, this.g);
    sv("circle", {
      cx: 505, cy: 145, r: 7,
      fill: this.on(s, "T_out") ? "var(--c)" : WATERE,
      class: this.cls("T_out")
    }, this.g);

    // Radius dimension from the centre.
    if (this.on(s, "r")) this.dim(cx, cy, cx + R, cy, this.cls("r"));

    // Membrane tension arrows along the envelope.
    if (this.on(s, "tension")) {
      for (const a of [-2.45, -1.65, -.75, .15, .9, 2.35]) {
        const x1 = cx + R * Math.cos(a), y1 = cy + R * Math.sin(a);
        const x2 = cx + (R - 24) * Math.cos(a), y2 = cy + (R - 24) * Math.sin(a);
        this.arrow(x1, y1, x2, y2, this.cls("tension"), 3, 8);
      }
    }

    // Atmospheric pressure arrow in the outside air.
    if (this.on(s, "P_atm")) this.arrow(570, 235, 570, 170, this.cls("P_atm"), 4, 11);

    // Ropes and basket.
    sv("line", { x1: 260, y1: neckY + 28, x2: 250, y2: 330, stroke: WALL, "stroke-width": 3 }, this.g);
    sv("line", { x1: 340, y1: neckY + 28, x2: 350, y2: 330, stroke: WALL, "stroke-width": 3 }, this.g);
    sv("rect", { x: 245, y: 330, width: 110, height: 58, rx: 5, fill: "#8d633d", stroke: WALL, "stroke-width": 3 }, this.g);
    sv("line", { x1: 245, y1: 346, x2: 355, y2: 346, stroke: "#d1a36b", "stroke-width": 3 }, this.g);

    // Lift arrow, originating at the basket.
    if (this.on(s, "m_lift")) this.arrow(300, 325, 300, 270, this.cls("m_lift"), 6, 14);

    // Exactly one label for every slot.
    this.lab(s, "r", cx + R / 2, cy - 18);
    this.lab(s, "T_in", 300, 145, -50, -50);
    this.lab(s, "T_out", 515, 145, 0, -50);
    this.lab(s, "P_atm", 578, 202, 0, -50);
    this.lab(s, "tension", 405, 66, 0, -50);
    this.lab(s, "rho_in", 300, 286, -50, 0);
    this.lab(s, "rho_out", 82, 242, 0, -50);
    this.lab(s, "m_lift", 315, 272, 0, -50);

    this.end();
  }
}