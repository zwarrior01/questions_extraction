/* ==========================================================================
   Physics figure tools added after the book packs (QXFigures pack): tools made in figures-lab.js, checked with
   experiments/figkit and reviewed, then moved here by `figkit.py promote <tool>`. The app loads this file.
   Load after figures.js and figures-phys.js. Every tool draws with the shared kit (QXFigures.draw).

   Tools (each line: name, what it draws, where it came from):
   ========================================================================== */
(function (root) {
    'use strict';
    const F = root.QXFigures || (typeof module !== 'undefined' && typeof require === 'function' ? require('./figures.js') : null);
    if (!F || !F.draw) throw new Error('figures-phys-ext.js needs figures.js and figures-phys.js loaded first');
    const D = F.draw;   // eslint-disable-line no-unused-vars

    /* @@TOOLS@@  (promoted tools are added above this line) */

    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
