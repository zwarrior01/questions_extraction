"""
Builds on / Leads to links for Chemistry 11 Ch 2, Structure of Atom (Claude, Oct 7 2026), from connections the book
itself makes. Same format and writer as chem11_ch1/links.py.

    python experiments/notes_gen/claude_notes/chem11_ch2/links.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "chem11_ch1"))
import links as ch1  # noqa: E402

D = os.path.join(ch1.ROOT, "frontend", "notes", "data", "chapters", "3a660f57-ab88-4917-b776-29da4183b39c")

EDGES = [
    (("2.1", "discovery-of-electron"), ("2.2", "thomson-model-of-atom"),
     "Thomson placed these electrons inside a positive sphere: the first atomic model.",
     "Cathode rays showed that every atom contains electrons."),
    (("2.1", "charge-on-the-electron"), ("2.2", "atomic-number-and-mass-number"),
     "A proton's charge equals an electron's in size, so Z protons balance Z electrons in a neutral atom.",
     "Electron charge: $-1.602\\times10^{-19}\\ \\mathrm{C}$; the proton carries the same charge, positive."),
    (("2.1", "discovery-of-protons-and-neutrons"), ("2.2", "atomic-number-and-mass-number"),
     "Protons and neutrons are the nucleons that Z and A count.",
     "Protons (from canal rays) and neutrons (Chadwick, 1932)."),
    (("2.2", "thomson-model-of-atom"), ("2.2", "rutherford-s-nuclear-model-of-atom"),
     "α-scattering tested this uniform atom and disproved it.",
     "Thomson's uniform atom predicted only small deflections of α-particles."),
    (("2.2", "drawbacks-of-rutherford-model"), ("2.4", "bohr-s-model-for-hydrogen-atom"),
     "Bohr's stationary states answer the stability problem: no radiation in an allowed orbit.",
     "Rutherford's orbiting electron should radiate energy and spiral into the nucleus."),
    (("2.2", "drawbacks-of-rutherford-model"), ("2.6", "electronic-configuration-of-atoms"),
     "How electrons are distributed, which Rutherford's model could not say, is given by electronic configuration.",
     "Rutherford's model said nothing about how electrons are arranged or their energies."),
    (("2.3", "particle-nature-of-electromagnetic-radia"), ("2.4", "bohr-s-model-for-hydrogen-atom"),
     "Bohr applied Planck's quantisation of energy to the electron in hydrogen.",
     "Planck: energy is emitted or absorbed only in quanta, $E=h\\nu$."),
    (("2.3", "line-spectrum-of-hydrogen"), ("2.4", "explanation-of-line-spectrum-of-hydrogen"),
     "Bohr's model explains these lines and derives the Rydberg equation.",
     "The hydrogen series and the Rydberg equation, found from experiment."),
    (("2.3", "dual-behaviour-of-electromagnetic-radiat"), ("2.5", "dual-behaviour-of-matter"),
     "de Broglie turned the idea round: matter, too, has wave and particle character.",
     "Radiation behaves both as a wave and as a stream of photons."),
    (("2.4", "bohr-s-model-for-hydrogen-atom"), ("2.6", "orbitals-and-quantum-numbers"),
     "Bohr's numbering of stationary states, $n$, returns as the principal quantum number.",
     "Bohr numbered the stationary states $n=1,2,3,\\ldots$"),
    (("2.4", "limitations-of-bohr-s-model"), ("2.5", "dual-behaviour-of-matter"),
     "These failures led to two new ideas: dual behaviour of matter and the uncertainty principle.",
     "Bohr's model could not explain multi-electron spectra, fine structure or bonding."),
    (("2.4", "limitations-of-bohr-s-model"), ("2.6", "orbitals-and-quantum-numbers"),
     "The doublets Bohr could not explain led to the fourth, spin quantum number.",
     "Bohr's model could not explain doublets in spectral lines."),
    (("2.5", "dual-behaviour-of-matter"), ("2.6", "hydrogen-atom-and-schrodinger-equation"),
     "Schrödinger's equation builds de Broglie's wave behaviour into the atom.",
     "de Broglie: every moving particle has a wavelength, $\\lambda=h/mv$."),
    (("2.5", "heisenberg-s-uncertainty-principle"), ("2.6", "hydrogen-atom-and-schrodinger-equation"),
     "With no definite path, the quantum mechanical model describes electrons by probability.",
     "An electron has no definite trajectory; only probabilities can be stated."),
    (("2.6", "orbitals-and-quantum-numbers"), ("2.6", "pauli-exclusion-principle"),
     "Four quantum numbers per electron: Pauli says no two electrons share all four.",
     "Each electron is described by $n$, $l$, $m_l$ and $m_s$."),
]

if __name__ == "__main__":
    ch1.apply_edges(D, EDGES)
