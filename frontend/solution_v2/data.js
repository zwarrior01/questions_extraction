/* Generated locally by experiments/solution_v2/tools/build.py. */
window.SOLUTION_V2 = {
  "schema": "qx-scene",
  "version": 1,
  "lessons": [
    {
      "id": "MIPL_Q001R",
      "title": "The angle between two vectors",
      "family": "Numerical",
      "diagram": "vectors",
      "question": {
        "number": "4.1",
        "section": "MCQ I",
        "type": "mcq",
        "text": "The angle between $\\mathbf{A}=\\hat{i}+\\hat{j}$ and $\\mathbf{B}=\\hat{i}-\\hat{j}$ is",
        "options": [
          "$45°$",
          "$90°$",
          "$-45°$",
          "$180°$"
        ],
        "options_in_figure": false,
        "has_figure": false,
        "figure_label": null,
        "figure_note": null,
        "unsure": false,
        "unsure_reason": null,
        "page": 1,
        "tokens": 9629
      },
      "quantities": [
        {
          "id": "A",
          "label": "A",
          "color": "#2F5BB7",
          "home": 2
        },
        {
          "id": "B",
          "label": "B",
          "color": "#9B5D12",
          "home": 2
        },
        {
          "id": "theta",
          "label": "θ",
          "color": "#7546B8",
          "home": 2
        }
      ],
      "answer": "90° · option (b)",
      "note": "",
      "scenes": [
        {
          "title": "Given",
          "lines": [
            "{A|A = î + ĵ = (1, 1)}",
            "{B|B = î − ĵ = (1, −1)}"
          ],
          "focus": [
            "A",
            "B"
          ],
          "math": null,
          "phase": "Given",
          "id": "MIPL_Q001R:s0"
        },
        {
          "title": "Find",
          "lines": [
            "{theta|Angle between A and B = ?}"
          ],
          "focus": [
            "theta"
          ],
          "math": null,
          "phase": "Find",
          "id": "MIPL_Q001R:s1"
        },
        {
          "title": "Plan: which formulas connect",
          "lines": [],
          "focus": [
            "A",
            "B",
            "theta"
          ],
          "math": {
            "tool": "formula_chain",
            "params": {
              "lhs": "cos θ",
              "num": [
                "AB"
              ],
              "den": [
                "A",
                "B"
              ],
              "slots": [
                {
                  "key": "AB",
                  "label": "A·B",
                  "formula": "A·B = A_x B_x + A_y B_y",
                  "color": "#12717E"
                },
                {
                  "key": "A",
                  "label": "|A|",
                  "formula": "|A| = √(A_x^2 + A_y^2)",
                  "color": "#2F5BB7"
                },
                {
                  "key": "B",
                  "label": "|B|",
                  "formula": "|B| = √(B_x^2 + B_y^2)",
                  "color": "#9B5D12"
                }
              ]
            }
          },
          "phase": "Formula",
          "id": "MIPL_Q001R:s2"
        },
        {
          "title": "① Find A·B",
          "lines": [
            "A · B = AₓBₓ + AᵧBᵧ"
          ],
          "focus": [
            "A",
            "B"
          ],
          "math": {
            "tool": "formula_sub",
            "params": {
              "lhs": "A·B",
              "tokens": [
                "A_x",
                "×",
                "B_x",
                "+",
                "A_y",
                "×",
                "B_y"
              ],
              "vars": [
                {
                  "sym": "A_x",
                  "val": "1",
                  "c": 0
                },
                {
                  "sym": "B_x",
                  "val": "1",
                  "c": 1
                },
                {
                  "sym": "A_y",
                  "val": "1",
                  "c": 2
                },
                {
                  "sym": "B_y",
                  "val": "-1",
                  "c": 3
                }
              ]
            },
            "bindings": {
              "0": "A",
              "1": "B",
              "2": "A",
              "3": "B"
            }
          },
          "phase": "Formula → values",
          "id": "MIPL_Q001R:s3"
        },
        {
          "title": "① A·B is zero",
          "lines": [],
          "focus": [
            "A",
            "B"
          ],
          "math": {
            "tool": "calc_lines",
            "params": {
              "lhs": "A·B",
              "lines": [
                "1×1+1×(-1)",
                "1+(-1)",
                "0"
              ],
              "unit": ""
            }
          },
          "phase": "Calculate",
          "id": "MIPL_Q001R:s4"
        },
        {
          "title": "② Find |A|",
          "lines": [],
          "focus": [
            "A"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "|A|=\\sqrt{A_x^{2}+A_y^{2}}"
                },
                {
                  "eq": "|A|=\\sqrt{1^{2}+1^{2}}",
                  "op": "put in values"
                },
                {
                  "eq": "|A|=\\sqrt{2}",
                  "op": "simplify"
                }
              ]
            }
          },
          "phase": "Formula → values",
          "id": "MIPL_Q001R:s5"
        },
        {
          "title": "③ Find |B|",
          "lines": [],
          "focus": [
            "B"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "|B|=\\sqrt{B_x^{2}+B_y^{2}}"
                },
                {
                  "eq": "|B|=\\sqrt{1^{2}+(-1)^{2}}",
                  "op": "put in values"
                },
                {
                  "eq": "|B|=\\sqrt{2}",
                  "op": "simplify"
                }
              ]
            }
          },
          "phase": "Formula → values",
          "id": "MIPL_Q001R:s6"
        },
        {
          "title": "Put them into cos θ",
          "lines": [],
          "focus": [
            "A",
            "B",
            "theta"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "\\cos\\theta=\\frac{A\\cdot B}{|A||B|}"
                },
                {
                  "eq": "\\cos\\theta=\\frac{0}{\\sqrt{2}\\,\\sqrt{2}}",
                  "op": "put in values"
                },
                {
                  "eq": "\\cos\\theta=\\frac{0}{2}=0",
                  "op": "simplify"
                }
              ]
            }
          },
          "phase": "Calculate",
          "id": "MIPL_Q001R:s7"
        },
        {
          "title": "Read the angle",
          "lines": [
            "cos θ = 0"
          ],
          "focus": [
            "theta"
          ],
          "math": {
            "tool": "trig_value",
            "params": {
              "fn": "acos",
              "value": "0"
            }
          },
          "phase": "Read angle",
          "id": "MIPL_Q001R:s8"
        },
        {
          "title": "Answer",
          "lines": [
            "{theta|θ = 90°}",
            "A zero dot product means perpendicular vectors."
          ],
          "focus": [
            "theta"
          ],
          "math": null,
          "phase": "Answer",
          "reveal": true,
          "id": "MIPL_Q001R:s9"
        }
      ]
    },
    {
      "id": "MIPL_Q002R",
      "title": "What makes a quantity scalar?",
      "family": "Conceptual",
      "diagram": "scalar",
      "question": {
        "number": "4.2",
        "section": "MCQ I",
        "type": "mcq",
        "text": "Which one of the following statements is true?",
        "options": [
          "A scalar quantity is the one that is conserved in a process.",
          "A scalar quantity is the one that can never take negative values.",
          "A scalar quantity is the one that does not vary from one point\nto another in space.",
          "A scalar quantity has the same value for observers with\ndifferent orientations of the axes."
        ],
        "options_in_figure": false,
        "has_figure": false,
        "figure_label": null,
        "figure_note": null,
        "unsure": false,
        "unsure_reason": null,
        "page": 1,
        "tokens": 9629
      },
      "quantities": [
        {
          "id": "scalar",
          "label": "scalar value",
          "color": "#2F5BB7",
          "home": 2
        },
        {
          "id": "axes",
          "label": "axes",
          "color": "#9B5D12",
          "home": 5
        }
      ],
      "answer": "Only (d): unchanged by rotation of axes",
      "note": "",
      "scenes": [
        {
          "title": "Given",
          "lines": [
            "{scalar|Observe the same physical quantity}",
            "{axes|Observers rotate their axes}"
          ],
          "focus": [
            "scalar",
            "axes"
          ],
          "math": null,
          "phase": "Given",
          "id": "MIPL_Q002R:s0"
        },
        {
          "title": "Find",
          "lines": [
            "Which statement must be true?"
          ],
          "focus": [
            "axes"
          ],
          "math": null,
          "phase": "Find",
          "id": "MIPL_Q002R:s1"
        },
        {
          "title": "Conserved?",
          "lines": [
            "Temperature rises when heated.",
            "Scalar does not mean conserved."
          ],
          "focus": [
            "scalar"
          ],
          "math": null,
          "phase": "Claim (a)",
          "claim": {
            "label": "A scalar is conserved",
            "verdict": false
          },
          "pose": 0,
          "id": "MIPL_Q002R:s2"
        },
        {
          "title": "Always positive?",
          "lines": [
            "Charge can be negative.",
            "Its sign does not make it a vector."
          ],
          "focus": [
            "scalar"
          ],
          "math": null,
          "phase": "Claim (b)",
          "claim": {
            "label": "A scalar cannot be negative",
            "verdict": false
          },
          "pose": 1,
          "id": "MIPL_Q002R:s3"
        },
        {
          "title": "Uniform everywhere?",
          "lines": [
            "Two nearby points can have different temperatures."
          ],
          "focus": [
            "scalar"
          ],
          "math": null,
          "phase": "Claim (c)",
          "claim": {
            "label": "A scalar is uniform in space",
            "verdict": false
          },
          "pose": 2,
          "id": "MIPL_Q002R:s4"
        },
        {
          "title": "Rotate only the axes",
          "lines": [
            "{scalar|The measured value stays the same}",
            "{axes|Coordinate directions change}"
          ],
          "focus": [
            "axes",
            "scalar"
          ],
          "math": null,
          "phase": "Claim (d)",
          "claim": {
            "label": "A scalar is invariant under axis rotation",
            "verdict": true
          },
          "pose": 3,
          "id": "MIPL_Q002R:s5"
        },
        {
          "title": "Answer",
          "lines": [
            "(d) is correct.",
            "Rotation invariance is the defining test here."
          ],
          "focus": [
            "axes",
            "scalar"
          ],
          "math": null,
          "phase": "Answer",
          "id": "MIPL_Q002R:s6"
        }
      ]
    },
    {
      "id": "MIPL_Q005R",
      "title": "Same speed. A different launch angle.",
      "family": "Numerical",
      "diagram": "range",
      "question": {
        "number": "4.5",
        "section": "MCQ I",
        "type": "mcq",
        "text": "The horizontal range of a projectile fired at an angle of $15°$ is 50 m.\nIf it is fired with the same speed at an angle of $45°$, its range will\nbe",
        "options": [
          "60 m",
          "71 m",
          "100 m",
          "141 m"
        ],
        "options_in_figure": false,
        "has_figure": false,
        "figure_label": null,
        "figure_note": null,
        "unsure": false,
        "unsure_reason": null,
        "page": 1,
        "tokens": 9629
      },
      "quantities": [
        {
          "id": "R1",
          "label": "R₁",
          "color": "#2F5BB7",
          "home": 2
        },
        {
          "id": "R2",
          "label": "R₂",
          "color": "#9B5D12",
          "home": 2
        },
        {
          "id": "u",
          "label": "u",
          "color": "#7546B8",
          "home": 0
        }
      ],
      "answer": "100 m · option (c)",
      "note": "Level launch and landing; uniform g; no air resistance. Geometry is normalized, not an extra given speed.",
      "scenes": [
        {
          "title": "Given",
          "lines": [
            "{R1|θ₁ = 15°}",
            "{R1|R₁ = 50 m}",
            "{u|Launch speed u stays the same}"
          ],
          "focus": [
            "R1",
            "u"
          ],
          "math": null,
          "phase": "Given",
          "id": "MIPL_Q005R:s0"
        },
        {
          "title": "Find",
          "lines": [
            "{R2|θ₂ = 45°; R₂ = ?}"
          ],
          "focus": [
            "R2"
          ],
          "math": null,
          "phase": "Find",
          "id": "MIPL_Q005R:s1"
        },
        {
          "title": "Cancel what stays fixed",
          "lines": [
            "R = u² sin(2θ) / g"
          ],
          "focus": [
            "R1",
            "R2"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "\\frac{R_2}{R_1}=\\frac{\\sin(2\\theta_2)}{\\sin(2\\theta_1)}"
                },
                {
                  "eq": "\\frac{R_2}{R_1}=\\frac{\\sin90}{\\sin30}",
                  "op": "same u, g"
                }
              ]
            }
          },
          "phase": "Formula",
          "id": "MIPL_Q005R:s2"
        },
        {
          "title": "Plan: which values the ratio needs",
          "lines": [],
          "focus": [
            "R1",
            "R2"
          ],
          "math": {
            "tool": "formula_chain",
            "params": {
              "lhs": "R₂/R₁",
              "rhs": [
                {
                  "frac": [
                    [
                      {
                        "slot": "S2"
                      }
                    ],
                    [
                      {
                        "slot": "S1"
                      }
                    ]
                  ]
                }
              ],
              "slots": [
                {
                  "key": "S1",
                  "label": "sin 2θ₁",
                  "formula": "S_1 = sin(2 × θ_1) = sin(2 × 15°)",
                  "color": "#2F5BB7"
                },
                {
                  "key": "S2",
                  "label": "sin 2θ₂",
                  "formula": "S_2 = sin(2 × θ_2) = sin(2 × 45°)",
                  "color": "#9B5D12"
                }
              ]
            }
          },
          "phase": "Formula",
          "id": "MIPL_Q005R:s3"
        },
        {
          "title": "① First launch",
          "lines": [
            "2 × 15° = 30°"
          ],
          "focus": [
            "R1"
          ],
          "math": {
            "tool": "trig_value",
            "params": {
              "fn": "sin",
              "angle": 30
            }
          },
          "phase": "Read trig",
          "id": "MIPL_Q005R:s4"
        },
        {
          "title": "② Second launch",
          "lines": [
            "2 × 45° = 90°"
          ],
          "focus": [
            "R2"
          ],
          "math": {
            "tool": "trig_value",
            "params": {
              "fn": "sin",
              "angle": 90
            }
          },
          "phase": "Read trig",
          "id": "MIPL_Q005R:s5"
        },
        {
          "title": "Write the ratio",
          "lines": [
            "R₂ / R₁ = sin 2θ₂ / sin 2θ₁"
          ],
          "focus": [
            "R1",
            "R2"
          ],
          "math": {
            "tool": "formula_sub",
            "params": {
              "lhs": "R₂/R₁",
              "tokens": [
                {
                  "frac": [
                    [
                      "S_2"
                    ],
                    [
                      "S_1"
                    ]
                  ]
                }
              ],
              "vars": [
                {
                  "sym": "S_2",
                  "val": "1",
                  "c": 0
                },
                {
                  "sym": "S_1",
                  "val": "1/2",
                  "c": 1
                }
              ]
            },
            "bindings": {
              "0": "R2",
              "1": "R1"
            }
          },
          "phase": "Formula → values",
          "id": "MIPL_Q005R:s6"
        },
        {
          "title": "Divide by a fraction",
          "lines": [],
          "focus": [
            "R1",
            "R2"
          ],
          "math": {
            "tool": "frac_div",
            "params": {
              "n": "1",
              "d": "1/2",
              "lhs": "R₂/R₁"
            }
          },
          "phase": "Calculate",
          "id": "MIPL_Q005R:s7"
        },
        {
          "title": "Put in the known range",
          "lines": [
            "R₂ = R₁ × (R₂ / R₁)"
          ],
          "focus": [
            "R1",
            "R2"
          ],
          "math": {
            "tool": "formula_sub",
            "params": {
              "lhs": "R₂",
              "tokens": [
                "R_1",
                "×",
                "k"
              ],
              "vars": [
                {
                  "sym": "R_1",
                  "val": "50",
                  "c": 0
                },
                {
                  "sym": "k",
                  "val": "2",
                  "c": 1
                }
              ]
            },
            "bindings": {
              "0": "R1",
              "1": "R2"
            }
          },
          "phase": "Formula → values",
          "id": "MIPL_Q005R:s8"
        },
        {
          "title": "Double 50 metres",
          "lines": [],
          "focus": [
            "R2"
          ],
          "math": {
            "tool": "calc_lines",
            "params": {
              "lhs": "R₂",
              "lines": [
                "50×2",
                "100"
              ],
              "unit": "m"
            }
          },
          "phase": "Calculate",
          "id": "MIPL_Q005R:s9"
        },
        {
          "title": "Answer",
          "lines": [
            "{R2|R₂ = 100 m}",
            "The range doubles, not the launch speed."
          ],
          "focus": [
            "R2"
          ],
          "math": null,
          "phase": "Answer",
          "id": "MIPL_Q005R:s10"
        }
      ]
    },
    {
      "id": "MIPL_Q011R",
      "title": "Higher does not always mean farther",
      "family": "Conceptual",
      "diagram": "compare",
      "question": {
        "number": "4.11",
        "section": "MCQ II",
        "type": "mcq_multi",
        "text": "Two particles are projected in air with speed $v_o$ at angles $\\theta_1$ and $\\theta_2$ (both acute) to the horizontal, respectively. If the height reached by the first particle is greater than that of the second, then tick the right choices",
        "options": [
          "angle of projection : $\\theta_1>\\theta_2$",
          "time of flight : $T_1>T_2$",
          "horizontal range : $R_1>R_2$",
          "total energy : $U_1>U_2$."
        ],
        "options_in_figure": false,
        "has_figure": false,
        "figure_label": null,
        "figure_note": null,
        "unsure": false,
        "unsure_reason": null,
        "page": 2,
        "tokens": 10826
      },
      "quantities": [
        {
          "id": "first",
          "label": "Launch 1",
          "color": "#2F5BB7",
          "home": 2
        },
        {
          "id": "second",
          "label": "Launch 2",
          "color": "#9B5D12",
          "home": 2
        },
        {
          "id": "g",
          "label": "g",
          "color": "#7546B8",
          "home": 0
        }
      ],
      "answer": "(a) and (b)",
      "note": "Same launch/landing level and g; no drag. The 60°/30° picture is a counterexample, not given angles.",
      "scenes": [
        {
          "title": "Given",
          "lines": [
            "Same launch speed v₀",
            "{first|H₁ > H₂}",
            "Both launch angles are acute"
          ],
          "focus": [
            "first"
          ],
          "math": null,
          "phase": "Given",
          "id": "MIPL_Q011R:s0"
        },
        {
          "title": "Find",
          "lines": [
            "Which comparisons necessarily follow?"
          ],
          "focus": [
            "g"
          ],
          "math": null,
          "phase": "Find",
          "id": "MIPL_Q011R:s1"
        },
        {
          "title": "Height orders the acute angles",
          "lines": [
            "H = v₀² sin²θ / (2g)",
            "sin θ increases on 0° < θ < 90°."
          ],
          "focus": [
            "first",
            "second"
          ],
          "math": null,
          "phase": "Claim (a)",
          "claim": {
            "label": "θ₁ > θ₂",
            "verdict": true
          },
          "id": "MIPL_Q011R:s2"
        },
        {
          "title": "The higher launch stays up longer",
          "lines": [
            "T = 2v₀ sin θ / g",
            "The same sine factor orders T."
          ],
          "focus": [
            "first",
            "second"
          ],
          "math": null,
          "phase": "Claim (b)",
          "claim": {
            "label": "T₁ > T₂",
            "verdict": true
          },
          "id": "MIPL_Q011R:s3"
        },
        {
          "title": "Try complementary angles",
          "lines": [
            "60° and 30° have the same sin(2θ).",
            "Higher peak; equal horizontal range."
          ],
          "focus": [
            "first",
            "second"
          ],
          "math": null,
          "phase": "Claim (c)",
          "claim": {
            "label": "R₁ > R₂ is necessary",
            "verdict": false
          },
          "pose": 1,
          "id": "MIPL_Q011R:s4"
        },
        {
          "title": "Height alone does not order energy",
          "lines": [
            "U = ½mv₀² + mgy₀",
            "Equal m and y₀ → equal energy.",
            "Without masses, greater energy is not implied."
          ],
          "focus": [
            "first",
            "second"
          ],
          "math": null,
          "phase": "Claim (d)",
          "claim": {
            "label": "U₁ > U₂ is necessary",
            "verdict": false
          },
          "pose": 1,
          "id": "MIPL_Q011R:s5"
        },
        {
          "title": "Answer",
          "lines": [
            "✓ (a) θ₁ > θ₂",
            "✓ (b) T₁ > T₂",
            "Range and energy claims are not necessary."
          ],
          "focus": [
            "first",
            "second"
          ],
          "math": null,
          "phase": "Answer",
          "id": "MIPL_Q011R:s6"
        }
      ]
    },
    {
      "id": "MIPL_Q017R",
      "title": "At the top, gravity is still there",
      "family": "Conceptual",
      "diagram": "projectile",
      "question": {
        "number": "4.17",
        "section": "VSA",
        "type": "short",
        "text": "A particle is projected in air at some angle to the horizontal, moves along parabola as shown in Fig. 4.4, where $x$ and $y$ indicate horizontal and vertical directions, respectively. Show in the diagram, direction of velocity and acceleration at points A, B and C.",
        "options": [],
        "options_in_figure": false,
        "has_figure": true,
        "figure_label": "Fig. 4.4",
        "figure_note": "A projectile parabolic path with points A on the ascending branch, B near the highest point, and C on the descending branch; axes are labelled $x$ and $y$, and maximum height is labelled H.",
        "unsure": false,
        "unsure_reason": null,
        "page": 3,
        "tokens": 9246
      },
      "quantities": [
        {
          "id": "v",
          "label": "velocity",
          "color": "#2F5BB7",
          "home": 2
        },
        {
          "id": "g",
          "label": "acceleration",
          "color": "#9B5D12",
          "home": 2
        }
      ],
      "answer": "A: v ↗; B: v →; C: v ↘. At all three: a ↓.",
      "note": "Schematic reconstructed from the supplied figure description; no drag.",
      "scenes": [
        {
          "title": "Given",
          "lines": [
            "Projectile under uniform gravity",
            "A: rising · B: summit · C: falling"
          ],
          "focus": [
            "v",
            "g"
          ],
          "math": null,
          "phase": "Given",
          "id": "MIPL_Q017R:s0"
        },
        {
          "title": "Find",
          "lines": [
            "Show v and a at A, B and C"
          ],
          "focus": [
            "g"
          ],
          "math": null,
          "phase": "Find",
          "id": "MIPL_Q017R:s1"
        },
        {
          "title": "At A",
          "lines": [
            "{v|v ↗ · tangent to the path}",
            "{g|a ↓ · magnitude g}"
          ],
          "focus": [
            "v",
            "g"
          ],
          "math": null,
          "phase": "Observe A",
          "pose": 0,
          "id": "MIPL_Q017R:s2"
        },
        {
          "title": "At B",
          "lines": [
            "{v|v → · tangent to the path}",
            "{g|a ↓ · magnitude g}",
            "vᵧ = 0; vₓ is not zero."
          ],
          "focus": [
            "v",
            "g"
          ],
          "math": null,
          "phase": "Observe B",
          "pose": 1,
          "id": "MIPL_Q017R:s3"
        },
        {
          "title": "At C",
          "lines": [
            "{v|v ↘ · tangent to the path}",
            "{g|a ↓ · magnitude g}"
          ],
          "focus": [
            "v",
            "g"
          ],
          "math": null,
          "phase": "Observe C",
          "pose": 2,
          "id": "MIPL_Q017R:s4"
        },
        {
          "title": "Answer",
          "lines": [
            "Velocity follows the tangent.",
            "Acceleration points down at A, B and C."
          ],
          "focus": [
            "v",
            "g"
          ],
          "math": null,
          "phase": "Answer",
          "pose": 1,
          "id": "MIPL_Q017R:s5"
        }
      ]
    },
    {
      "id": "MIPL_Q024R",
      "title": "Release before reaching the target",
      "family": "Numerical",
      "diagram": "bomb",
      "question": {
        "number": "4.24",
        "section": "SA",
        "type": "numerical",
        "text": "A fighter plane is flying horizontally at an altitude of $1.5\\ \\mathrm{km}$ with speed $720\\ \\mathrm{km/h}$. At what angle of sight (w.r.t. horizontal) when the target is seen, should the pilot drop the bomb in order to attack the target?",
        "options": [],
        "options_in_figure": false,
        "has_figure": false,
        "figure_label": null,
        "figure_note": null,
        "unsure": false,
        "unsure_reason": null,
        "page": 4,
        "tokens": 10201
      },
      "quantities": [
        {
          "id": "h",
          "label": "h",
          "color": "#2F5BB7",
          "home": 2
        },
        {
          "id": "u",
          "label": "u",
          "color": "#9B5D12",
          "home": 3
        },
        {
          "id": "g",
          "label": "g",
          "color": "#7546B8",
          "home": 4
        },
        {
          "id": "t",
          "label": "t",
          "color": "#BE392D",
          "home": 4
        },
        {
          "id": "x",
          "label": "x",
          "color": "#19704C",
          "home": 6
        },
        {
          "id": "phi",
          "label": "φ",
          "color": "#12717E",
          "home": 7
        }
      ],
      "answer": "φ ≈ 23.20° below horizontal",
      "note": "Ideal projectile; zero initial vertical speed; neglect air resistance. Numerical result assumes g = 9.8 m/s².",
      "scenes": [
        {
          "title": "Given",
          "lines": [
            "{h|Height = 1.5 km}",
            "{u|Horizontal speed = 720 km/h}",
            "{g|Use g = 9.8 m/s² (stated assumption)}"
          ],
          "focus": [
            "h",
            "u",
            "g"
          ],
          "math": null,
          "phase": "Given",
          "id": "MIPL_Q024R:s0"
        },
        {
          "title": "Find",
          "lines": [
            "{phi|Sight angle below horizontal = ?}"
          ],
          "focus": [
            "phi"
          ],
          "math": null,
          "phase": "Find",
          "id": "MIPL_Q024R:s1"
        },
        {
          "title": "Convert the height",
          "lines": [],
          "focus": [
            "h"
          ],
          "math": {
            "tool": "unit_convert",
            "params": {
              "value": "1.5",
              "to": "m",
              "from": "km"
            }
          },
          "phase": "Units",
          "id": "MIPL_Q024R:s2"
        },
        {
          "title": "Convert the speed",
          "lines": [],
          "focus": [
            "u"
          ],
          "math": {
            "tool": "unit_convert",
            "params": {
              "value": "720",
              "to": "m/s",
              "from": "km/h"
            }
          },
          "phase": "Units",
          "id": "MIPL_Q024R:s3"
        },
        {
          "title": "Let gravity set the clock",
          "lines": [],
          "focus": [
            "h",
            "g",
            "t"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "h=\\frac{1}{2}gt^{2}"
                },
                {
                  "eq": "t=\\sqrt{\\frac{2h}{g}}",
                  "op": "positive root"
                }
              ]
            }
          },
          "phase": "Formula",
          "id": "MIPL_Q024R:s4"
        },
        {
          "title": "Substitute without rounding",
          "lines": [],
          "focus": [
            "h",
            "g",
            "t"
          ],
          "math": {
            "tool": "formula_sub",
            "params": {
              "lhs": "t",
              "tokens": [
                {
                  "sqrt": [
                    {
                      "frac": [
                        [
                          "2",
                          "×",
                          "h"
                        ],
                        [
                          "g"
                        ]
                      ]
                    }
                  ]
                }
              ],
              "vars": [
                {
                  "sym": "h",
                  "val": "1500",
                  "c": 0
                },
                {
                  "sym": "g",
                  "val": "9.8",
                  "c": 1
                }
              ]
            },
            "bindings": {
              "0": "h",
              "1": "g"
            }
          },
          "phase": "Substitute",
          "id": "MIPL_Q024R:s5"
        },
        {
          "title": "Carry the exact time forward",
          "lines": [
            "{t|t = 50√6 / 7 s ≈ 17.496 s}"
          ],
          "focus": [
            "t",
            "u",
            "x"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "x=ut"
                },
                {
                  "eq": "x=200\\times\\frac{50\\sqrt{6}}{7}",
                  "op": "substitute"
                },
                {
                  "eq": "x=\\frac{10000\\sqrt{6}}{7}",
                  "op": "simplify"
                }
              ]
            }
          },
          "phase": "Calculate",
          "id": "MIPL_Q024R:s6"
        },
        {
          "title": "Read the line of sight",
          "lines": [
            "{phi|tan φ = h / x}",
            "x ≈ 3499.27 m; use the unrounded value."
          ],
          "focus": [
            "phi",
            "h",
            "x"
          ],
          "math": {
            "tool": "v2_atan",
            "params": {
              "rise": 1500,
              "runSquared": "600000000/49"
            }
          },
          "phase": "Read angle",
          "id": "MIPL_Q024R:s7"
        },
        {
          "title": "Answer",
          "lines": [
            "{phi|φ ≈ 23.20° below horizontal}",
            "The sightline is not the curved flight path."
          ],
          "focus": [
            "phi"
          ],
          "math": null,
          "phase": "Answer",
          "id": "MIPL_Q024R:s8"
        }
      ]
    },
    {
      "id": "MIPL_Q027R",
      "title": "Match a product to an angle",
      "family": "Match",
      "diagram": "match",
      "question": {
        "number": "4.27",
        "section": "LA",
        "type": "match",
        "text": "If $|\\mathbf{A}| = 2$ and $|\\mathbf{B}| = 4$, then match the relations in column I with the angle $\\theta$ between $\\mathbf{A}$ and $\\mathbf{B}$ in column II.\n\nColumn I\n(a) $\\mathbf{A}.\\mathbf{B} = 0$\n(b) $\\mathbf{A}.\\mathbf{B} = +8$\n(c) $\\mathbf{A}.\\mathbf{B} = 4$\n(d) $\\mathbf{A}.\\mathbf{B} = -8$",
        "options": [
          "$\\theta = 0$",
          "$\\theta = 90^\\circ$",
          "$\\theta = 180^\\circ$",
          "$\\theta = 60^\\circ$"
        ],
        "options_in_figure": false,
        "has_figure": false,
        "figure_label": null,
        "figure_note": null,
        "unsure": false,
        "unsure_reason": null,
        "page": 6,
        "tokens": 9858
      },
      "quantities": [
        {
          "id": "A",
          "label": "|A|",
          "color": "#2F5BB7",
          "home": 2
        },
        {
          "id": "B",
          "label": "|B|",
          "color": "#9B5D12",
          "home": 2
        },
        {
          "id": "theta",
          "label": "θ",
          "color": "#7546B8",
          "home": 2
        }
      ],
      "answer": "(a)→(b), (b)→(a), (c)→(d), (d)→(c)",
      "note": "",
      "scenes": [
        {
          "title": "Given",
          "lines": [
            "{A||A| = 2}",
            "{B||B| = 4}"
          ],
          "focus": [
            "A",
            "B"
          ],
          "math": null,
          "phase": "Given",
          "id": "MIPL_Q027R:s0"
        },
        {
          "title": "Find",
          "lines": [
            "Match each A · B to θ"
          ],
          "focus": [
            "theta"
          ],
          "math": null,
          "phase": "Find",
          "id": "MIPL_Q027R:s1"
        },
        {
          "title": "Keep cos θ in the numerator",
          "lines": [
            "A · B = |A||B| cos θ",
            "cos θ = (A · B) / 8"
          ],
          "focus": [
            "A",
            "B",
            "theta"
          ],
          "math": {
            "tool": "formula_sub",
            "params": {
              "lhs": "|A||B|",
              "tokens": [
                "A",
                "×",
                "B"
              ],
              "vars": [
                {
                  "sym": "A",
                  "val": "2",
                  "c": 0
                },
                {
                  "sym": "B",
                  "val": "4",
                  "c": 1
                }
              ]
            },
            "bindings": {
              "0": "A",
              "1": "B"
            }
          },
          "phase": "Formula",
          "id": "MIPL_Q027R:s2"
        },
        {
          "title": "Row (a)",
          "lines": [
            "A · B = 0",
            "cos θ = 0"
          ],
          "focus": [
            "theta"
          ],
          "math": {
            "tool": "trig_value",
            "params": {
              "fn": "acos",
              "value": "0"
            }
          },
          "phase": "Match",
          "match": {
            "left": "a",
            "right": "b",
            "angle": 90
          },
          "pose": 90,
          "id": "MIPL_Q027R:s3"
        },
        {
          "title": "Row (b)",
          "lines": [
            "A · B = +8",
            "cos θ = 1"
          ],
          "focus": [
            "theta"
          ],
          "math": {
            "tool": "trig_value",
            "params": {
              "fn": "acos",
              "value": "1"
            }
          },
          "phase": "Match",
          "match": {
            "left": "b",
            "right": "a",
            "angle": 0
          },
          "pose": 0,
          "id": "MIPL_Q027R:s4"
        },
        {
          "title": "Row (c)",
          "lines": [
            "A · B = 4",
            "cos θ = 1/2"
          ],
          "focus": [
            "theta"
          ],
          "math": {
            "tool": "trig_value",
            "params": {
              "fn": "acos",
              "value": "1/2"
            }
          },
          "phase": "Match",
          "match": {
            "left": "c",
            "right": "d",
            "angle": 60
          },
          "pose": 60,
          "id": "MIPL_Q027R:s5"
        },
        {
          "title": "Row (d)",
          "lines": [
            "A · B = −8",
            "cos θ = -1"
          ],
          "focus": [
            "theta"
          ],
          "math": {
            "tool": "trig_value",
            "params": {
              "fn": "acos",
              "value": "-1"
            }
          },
          "phase": "Match",
          "match": {
            "left": "d",
            "right": "c",
            "angle": 180
          },
          "pose": 180,
          "id": "MIPL_Q027R:s6"
        },
        {
          "title": "Answer",
          "lines": [
            "(a) 0 → (b) 90°",
            "(b) +8 → (a) 0°",
            "(c) 4 → (d) 60°",
            "(d) −8 → (c) 180°"
          ],
          "focus": [
            "theta"
          ],
          "math": null,
          "phase": "Answer",
          "id": "MIPL_Q027R:s7"
        }
      ]
    },
    {
      "id": "MIPL_Q031R",
      "title": "A projectile above a sloping plane",
      "family": "Derivation",
      "diagram": "incline",
      "question": {
        "number": "4.31",
        "section": "LA",
        "type": "long",
        "text": "A particle is projected in air at an angle $\\beta$ to a surface which itself is inclined at an angle $\\alpha$ to the horizontal (Fig. 4.6).\n(a) Find an expression of range on the plane surface (distance on the plane from the point of projection at which particle will hit the surface).\n(b) Time of flight.\n(c) $\\beta$ at which range will be maximum.\n\n(Hint : This problem can be solved in two different ways:\n(i) Point $P$ at which particle hits the plane can be seen as intersection of its trajectory (parobola) and straight line. Remember particle is projected at an angle $(\\alpha + \\beta)$ w.r.t. horizontal.\n(ii) We can take $x$-direction along the plane and $y$-direction perpendicular to the plane. In that case resolve $g$ (acceleration due to gravity) in two differrent components, $g_x$ along the plane and $g_y$ perpendicular to the plane. Now the problem can be solved as two independent motions in $x$ and $y$ directions respectively with time as a common parameter.)",
        "options": [],
        "options_in_figure": false,
        "has_figure": true,
        "figure_label": "Fig. 4.6",
        "figure_note": "particle projected at angle beta to a surface inclined at angle alpha to the horizontal",
        "unsure": false,
        "unsure_reason": null,
        "page": 7,
        "tokens": 8848,
        "checked_against_page": "claude"
      },
      "quantities": [
        {
          "id": "u",
          "label": "u",
          "color": "#2F5BB7",
          "home": 2
        },
        {
          "id": "alpha",
          "label": "α",
          "color": "#9B5D12",
          "home": 7
        },
        {
          "id": "beta",
          "label": "β",
          "color": "#7546B8",
          "home": 3
        },
        {
          "id": "g",
          "label": "g",
          "color": "#BE392D",
          "home": 2
        },
        {
          "id": "T",
          "label": "T",
          "color": "#19704C",
          "home": 2
        },
        {
          "id": "L",
          "label": "L",
          "color": "#12717E",
          "home": 2
        }
      ],
      "answer": "T = 2u sinβ/(g cosα); L = 2u² sinβ cos(α+β)/(g cos²α); β* = 45° − α/2",
      "note": "Uphill plane: 0 ≤ α < 90°, 0 < β < 90° − α; uniform g; no drag.",
      "scenes": [
        {
          "title": "Given",
          "lines": [
            "{alpha|Inclination to horizontal = α}",
            "{beta|Launch angle above plane = β}",
            "{u|Launch speed = u}"
          ],
          "focus": [
            "alpha",
            "beta",
            "u"
          ],
          "math": null,
          "phase": "Given",
          "id": "MIPL_Q031R:s0"
        },
        {
          "title": "Find",
          "lines": [
            "{L|(a) Range along plane}",
            "{T|(b) Time of flight}",
            "{beta|(c) β for maximum range}"
          ],
          "focus": [
            "L",
            "T",
            "beta"
          ],
          "math": null,
          "phase": "Find",
          "id": "MIPL_Q031R:s1"
        },
        {
          "title": "Plan: the range needs the time first",
          "lines": [],
          "focus": [
            "L",
            "T",
            "u",
            "g"
          ],
          "math": {
            "tool": "formula_chain",
            "params": {
              "lhs": "L",
              "rhs": [
                "u cos β",
                "·",
                {
                  "slot": "T"
                },
                "−",
                "½ g sin α",
                "·",
                {
                  "slot": "T",
                  "pow": 2
                }
              ],
              "slots": [
                {
                  "key": "T",
                  "label": "T",
                  "formula": "T = \\frac{2u sin β}{g cos α}",
                  "color": "#12717E"
                }
              ]
            }
          },
          "phase": "Formula",
          "id": "MIPL_Q031R:s2"
        },
        {
          "title": "Choose axes on the plane",
          "lines": [
            "Perpendicular: initial speed u sinβ",
            "Perpendicular acceleration: −g cosα"
          ],
          "focus": [
            "u",
            "beta",
            "g"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "y=u\\sin\\beta\\,t-\\frac{1}{2}g\\cos\\alpha\\,t^{2}"
                },
                {
                  "eq": "0=u\\sin\\beta\\,T-\\frac{1}{2}g\\cos\\alpha\\,T^{2}",
                  "op": "land on plane"
                }
              ]
            }
          },
          "phase": "(b) Time",
          "id": "MIPL_Q031R:s3"
        },
        {
          "title": "Take the nonzero root",
          "lines": [
            "T = 0 is the launch, not the landing."
          ],
          "focus": [
            "T"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "T(u\\sin\\beta-\\frac{1}{2}g\\cos\\alpha\\,T)=0"
                },
                {
                  "eq": "T=\\frac{2u\\sin\\beta}{g\\cos\\alpha}",
                  "op": "T > 0"
                }
              ]
            }
          },
          "phase": "(b) Time",
          "id": "MIPL_Q031R:s4"
        },
        {
          "title": "Now travel along the plane",
          "lines": [
            "Along-plane acceleration: −g sinα"
          ],
          "focus": [
            "L",
            "T",
            "g"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "L=u\\cos\\beta\\,T-\\frac{1}{2}g\\sin\\alpha\\,T^{2}"
                },
                {
                  "eq": "L=\\frac{2u^{2}\\sin\\beta\\cos(\\alpha+\\beta)}{g\\cos^{2}\\alpha}",
                  "op": "substitute T"
                }
              ]
            }
          },
          "phase": "(a) Range",
          "id": "MIPL_Q031R:s5"
        },
        {
          "title": "Expose the changing factor",
          "lines": [
            "u, g and α are fixed."
          ],
          "focus": [
            "beta",
            "L"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "2\\sin\\beta\\cos(\\alpha+\\beta)=\\sin(\\alpha+2\\beta)-\\sin\\alpha"
                },
                {
                  "eq": "L=\\frac{u^{2}(\\sin(\\alpha+2\\beta)-\\sin\\alpha)}{g\\cos^{2}\\alpha}",
                  "op": "replace"
                }
              ]
            }
          },
          "phase": "(c) Maximise",
          "id": "MIPL_Q031R:s6"
        },
        {
          "title": "Make that sine equal to one",
          "lines": [],
          "focus": [
            "beta",
            "alpha"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "\\alpha+2\\beta=\\frac{\\pi}{2}"
                },
                {
                  "eq": "\\beta=\\frac{\\pi}{4}-\\frac{\\alpha}{2}",
                  "op": "solve"
                }
              ]
            }
          },
          "phase": "(c) Maximise",
          "id": "MIPL_Q031R:s7"
        },
        {
          "title": "Answer",
          "lines": [
            "{T|T = 2u sinβ / (g cosα)}",
            "{L|L = 2u² sinβ cos(α+β) / (g cos²α)}",
            "{beta|β* = 45° − α/2}",
            "Check α = 0: β* = 45°."
          ],
          "focus": [
            "T",
            "L",
            "beta"
          ],
          "math": null,
          "phase": "Answer",
          "id": "MIPL_Q031R:s8"
        }
      ]
    },
    {
      "id": "MIPL_Q033R",
      "title": "Rain in two reference frames",
      "family": "Numerical",
      "diagram": "rain",
      "question": {
        "number": "4.33",
        "section": "",
        "type": "short",
        "text": "A girl riding a bicycle with a speed of 5 m/s towards north direction, observes rain falling vertically down. If she increases her speed to 10 m/s, rain appears to meet her at 45° to the vertical. What is the speed of the rain? In what direction does rain fall as observed by a ground based observer?",
        "options": [],
        "options_in_figure": false,
        "has_figure": false,
        "figure_label": null,
        "figure_note": null,
        "unsure": false,
        "unsure_reason": null,
        "page": 8,
        "tokens": 8907
      },
      "quantities": [
        {
          "id": "N",
          "label": "v_N",
          "color": "#2F5BB7",
          "home": 2
        },
        {
          "id": "D",
          "label": "v_D",
          "color": "#9B5D12",
          "home": 4
        },
        {
          "id": "bike",
          "label": "u",
          "color": "#7546B8",
          "home": 2
        },
        {
          "id": "rain",
          "label": "v",
          "color": "#BE392D",
          "home": 5
        },
        {
          "id": "angle",
          "label": "θ",
          "color": "#19704C",
          "home": 4
        }
      ],
      "answer": "5√2 m/s; 45° north of downward vertical",
      "note": "North is positive horizontally; down is positive vertically. Diagram arrows are illustrative until their components are found.",
      "scenes": [
        {
          "title": "Given",
          "lines": [
            "{bike|Bike north at 5 m/s → rain looks vertical}",
            "{bike|Bike north at 10 m/s → rain tilts 45°}"
          ],
          "focus": [
            "bike"
          ],
          "math": null,
          "phase": "Given",
          "id": "MIPL_Q033R:s0"
        },
        {
          "title": "Find",
          "lines": [
            "{rain|Ground speed of rain = ?}",
            "{angle|Ground direction = ?}"
          ],
          "focus": [
            "rain",
            "angle"
          ],
          "math": null,
          "phase": "Find",
          "id": "MIPL_Q033R:s1"
        },
        {
          "title": "First frame: cancel northward motion",
          "lines": [
            "{N|v_N − 5 = 0 ⇒ v_N = 5 m/s}"
          ],
          "focus": [
            "N",
            "bike"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "v_N-5=0"
                },
                {
                  "eq": "v_N=5",
                  "op": "add 5"
                }
              ]
            }
          },
          "phase": "Relative velocity",
          "pose": 0,
          "id": "MIPL_Q033R:s2"
        },
        {
          "title": "Second frame: subtract the faster bike",
          "lines": [],
          "focus": [
            "N",
            "bike"
          ],
          "math": {
            "tool": "formula_sub",
            "params": {
              "lhs": "v_rel,N",
              "tokens": [
                "v_N",
                "−",
                "u"
              ],
              "vars": [
                {
                  "sym": "v_N",
                  "val": "5",
                  "c": 0
                },
                {
                  "sym": "u",
                  "val": "10",
                  "c": 1
                }
              ]
            },
            "bindings": {
              "0": "N",
              "1": "bike"
            }
          },
          "phase": "Substitute",
          "pose": 1,
          "id": "MIPL_Q033R:s3"
        },
        {
          "title": "Read the 45° triangle",
          "lines": [
            "Relative north component = −5 m/s",
            "{D|tan 45° = 5/v_D ⇒ v_D = 5 m/s}"
          ],
          "focus": [
            "D",
            "angle"
          ],
          "math": {
            "tool": "trig_value",
            "params": {
              "fn": "tan",
              "angle": 45
            }
          },
          "phase": "Read trig",
          "pose": 1,
          "id": "MIPL_Q033R:s4"
        },
        {
          "title": "Return to the ground frame",
          "lines": [],
          "focus": [
            "N",
            "D",
            "rain"
          ],
          "math": {
            "tool": "formula_sub",
            "params": {
              "lhs": "v",
              "tokens": [
                {
                  "sqrt": [
                    "v_N^2",
                    "+",
                    "v_D^2"
                  ]
                }
              ],
              "vars": [
                {
                  "sym": "v_N",
                  "val": "5",
                  "c": 0
                },
                {
                  "sym": "v_D",
                  "val": "5",
                  "c": 1
                }
              ]
            },
            "bindings": {
              "0": "N",
              "1": "D"
            }
          },
          "phase": "Substitute",
          "pose": 2,
          "id": "MIPL_Q033R:s5"
        },
        {
          "title": "Magnitude and direction",
          "lines": [
            "{angle|tan θ = v_N / v_D = 1}"
          ],
          "focus": [
            "rain",
            "angle"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "v=\\sqrt{5^{2}+5^{2}}"
                },
                {
                  "eq": "v=5\\sqrt{2}",
                  "op": "simplify"
                }
              ]
            }
          },
          "phase": "Calculate",
          "pose": 2,
          "id": "MIPL_Q033R:s6"
        },
        {
          "title": "Answer",
          "lines": [
            "{rain|Ground speed = 5√2 m/s}",
            "{angle|45° toward north from downward vertical}",
            "5 m/s is a component, not the full speed."
          ],
          "focus": [
            "rain",
            "angle"
          ],
          "math": null,
          "phase": "Answer",
          "pose": 2,
          "id": "MIPL_Q033R:s7"
        }
      ]
    },
    {
      "id": "MIPL_Q035R",
      "title": "The throw inherits the runner’s motion",
      "family": "Derivation",
      "diagram": "run",
      "question": {
        "number": "4.35",
        "section": "",
        "type": "long",
        "text": "A cricket fielder can throw the cricket ball with a speed $v_o$. If he throws the ball while running with speed $u$ at an angle $\\theta$ to the horizontal, find\n(a) the effective angle to the horizontal at which the ball is projected in air as seen by a spectator.\n(b) what will be time of flight?\n(c) what is the distance (horizontal range) from the point of projection at which the ball will land?",
        "options": [],
        "options_in_figure": false,
        "has_figure": false,
        "figure_label": null,
        "figure_note": null,
        "unsure": false,
        "unsure_reason": null,
        "page": 8,
        "tokens": 8907
      },
      "quantities": [
        {
          "id": "u",
          "label": "u",
          "color": "#2F5BB7",
          "home": 3
        },
        {
          "id": "v0",
          "label": "v₀",
          "color": "#9B5D12",
          "home": 3
        },
        {
          "id": "vx",
          "label": "vₓ",
          "color": "#7546B8",
          "home": 2
        },
        {
          "id": "vy",
          "label": "vᵧ",
          "color": "#BE392D",
          "home": 3
        },
        {
          "id": "phi",
          "label": "φ",
          "color": "#19704C",
          "home": 4
        },
        {
          "id": "T",
          "label": "T",
          "color": "#12717E",
          "home": 2
        },
        {
          "id": "R",
          "label": "R",
          "color": "#AB3978",
          "home": 2
        }
      ],
      "answer": "φ = atan2(v₀ sinθ, u+v₀ cosθ); T = 2v₀ sinθ/g; R = 2v₀ sinθ(u+v₀ cosθ)/g",
      "note": "Runner moves along the throw’s horizontal direction; launch and landing at the same height; no drag. Geometry is schematic.",
      "scenes": [
        {
          "title": "Given",
          "lines": [
            "{u|Runner moves horizontally at u}",
            "{v0|Throw relative to runner: speed v₀}",
            "Throw angle to horizontal = θ"
          ],
          "focus": [
            "u",
            "v0"
          ],
          "math": null,
          "phase": "Given",
          "id": "MIPL_Q035R:s0"
        },
        {
          "title": "Find",
          "lines": [
            "{phi|(a) Effective angle}",
            "{T|(b) Time of flight}",
            "{R|(c) Horizontal range}"
          ],
          "focus": [
            "phi",
            "T",
            "R"
          ],
          "math": null,
          "phase": "Find",
          "id": "MIPL_Q035R:s1"
        },
        {
          "title": "Plan: what the range needs",
          "lines": [],
          "focus": [
            "vx",
            "T",
            "R"
          ],
          "math": {
            "tool": "formula_chain",
            "params": {
              "lhs": "R",
              "rhs": [
                {
                  "slot": "VX"
                },
                "·",
                {
                  "slot": "T"
                }
              ],
              "slots": [
                {
                  "key": "VX",
                  "label": "v_x",
                  "formula": "v_x = u + v_0 cos θ",
                  "color": "#2F5BB7"
                },
                {
                  "key": "T",
                  "label": "T",
                  "formula": "T = \\frac{2 v_0 sin θ}{g}",
                  "color": "#12717E"
                }
              ]
            }
          },
          "phase": "Formula",
          "id": "MIPL_Q035R:s2"
        },
        {
          "title": "Add the horizontal velocities",
          "lines": [
            "{vx|vₓ = u + v₀ cosθ}",
            "{vy|vᵧ = v₀ sinθ}"
          ],
          "focus": [
            "u",
            "v0",
            "vx",
            "vy"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "v_x=u+v_0\\cos\\theta"
                },
                {
                  "eq": "v_y=v_0\\sin\\theta",
                  "op": "vertical"
                }
              ]
            }
          },
          "phase": "Components",
          "id": "MIPL_Q035R:s3"
        },
        {
          "title": "Read the ground-frame angle",
          "lines": [
            "Use atan2(vᵧ, vₓ) to preserve the quadrant."
          ],
          "focus": [
            "phi",
            "vx",
            "vy"
          ],
          "math": {
            "tool": "frac_pq",
            "params": {
              "lhs": "tan φ",
              "p": "v_y",
              "q": "v_x",
              "steps": [
                {
                  "p": "v_0 sin θ",
                  "q": "u + v_0 cos θ"
                }
              ]
            }
          },
          "phase": "(a) Angle",
          "id": "MIPL_Q035R:s4"
        },
        {
          "title": "The vertical motion sets flight time",
          "lines": [
            "The runner adds no vertical velocity."
          ],
          "focus": [
            "vy",
            "T"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "0=v_0\\sin\\theta\\,T-\\frac{1}{2}gT^{2}"
                },
                {
                  "eq": "T=\\frac{2v_0\\sin\\theta}{g}",
                  "op": "T > 0"
                }
              ]
            }
          },
          "phase": "(b) Time",
          "id": "MIPL_Q035R:s5"
        },
        {
          "title": "Use the same time horizontally",
          "lines": [],
          "focus": [
            "vx",
            "T",
            "R"
          ],
          "math": {
            "tool": "derive_steps",
            "params": {
              "lines": [
                {
                  "eq": "R=v_xT"
                },
                {
                  "eq": "R=\\frac{2v_0\\sin\\theta(u+v_0\\cos\\theta)}{g}",
                  "op": "substitute"
                }
              ]
            }
          },
          "phase": "(c) Range",
          "id": "MIPL_Q035R:s6"
        },
        {
          "title": "Answer",
          "lines": [
            "{phi|φ = atan2(v₀ sinθ, u+v₀ cosθ)}",
            "{T|T = 2v₀ sinθ / g}",
            "{R|R = (u+v₀ cosθ)T}",
            "Check u = 0: ordinary projectile formulas."
          ],
          "focus": [
            "phi",
            "T",
            "R"
          ],
          "math": null,
          "phase": "Answer",
          "id": "MIPL_Q035R:s7"
        }
      ]
    }
  ],
  "coverage": [
    {
      "number": "4.1",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": false,
      "sample": "MIPL_Q001R"
    },
    {
      "number": "4.2",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": false,
      "sample": "MIPL_Q002R"
    },
    {
      "number": "4.3",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "4.4",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.5",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": false,
      "sample": "MIPL_Q005R"
    },
    {
      "number": "4.6",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.7",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.8",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.9",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.10",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.11",
      "type": "mcq_multi",
      "flow": "independent claim cards",
      "needsFigure": false,
      "sample": "MIPL_Q011R"
    },
    {
      "number": "4.12",
      "type": "mcq_multi",
      "flow": "independent claim cards",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "4.13",
      "type": "mcq_multi",
      "flow": "independent claim cards",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.14",
      "type": "mcq_multi",
      "flow": "independent claim cards",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.15",
      "type": "mcq_multi",
      "flow": "independent claim cards",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.16",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "4.17",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": true,
      "sample": "MIPL_Q017R"
    },
    {
      "number": "4.18",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.19",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.20",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.21",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.22",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.23",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.24",
      "type": "numerical",
      "flow": "given → find → formula → substitute → result",
      "needsFigure": false,
      "sample": "MIPL_Q024R"
    },
    {
      "number": "4.25",
      "type": "numerical",
      "flow": "given → find → formula → substitute → result",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.26",
      "type": "match",
      "flow": "row-by-row matching",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "4.27",
      "type": "match",
      "flow": "row-by-row matching",
      "needsFigure": false,
      "sample": "MIPL_Q027R"
    },
    {
      "number": "4.28",
      "type": "match",
      "flow": "row-by-row matching",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.29",
      "type": "numerical",
      "flow": "given → find → formula → substitute → result",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "4.30",
      "type": "long",
      "flow": "part tabs + derivation ledger",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "4.31",
      "type": "long",
      "flow": "part tabs + derivation ledger",
      "needsFigure": true,
      "sample": "MIPL_Q031R"
    },
    {
      "number": "4.32",
      "type": "long",
      "flow": "part tabs + derivation ledger",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "4.33",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": false,
      "sample": "MIPL_Q033R"
    },
    {
      "number": "4.34",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "4.35",
      "type": "long",
      "flow": "part tabs + derivation ledger",
      "needsFigure": false,
      "sample": "MIPL_Q035R"
    },
    {
      "number": "4.36",
      "type": "long",
      "flow": "part tabs + derivation ledger",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "4.37",
      "type": "long",
      "flow": "part tabs + derivation ledger",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "3.1",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "3.2",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.3",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.4",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.5",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.6",
      "type": "mcq",
      "flow": "claim + evidence",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.7",
      "type": "mcq_multi",
      "flow": "independent claim cards",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "3.8",
      "type": "mcq_multi",
      "flow": "independent claim cards",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "3.9",
      "type": "mcq_multi",
      "flow": "independent claim cards",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.10",
      "type": "mcq_multi",
      "flow": "independent claim cards",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.11",
      "type": "mcq_multi",
      "flow": "independent claim cards",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.12",
      "type": "match",
      "flow": "row-by-row matching",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "3.13",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.14",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.15",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.16",
      "type": "numerical",
      "flow": "given → find → formula → substitute → result",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.17",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "3.18",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.19",
      "type": "numerical",
      "flow": "given → find → formula → substitute → result",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.20",
      "type": "numerical",
      "flow": "given → find → formula → substitute → result",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.21",
      "type": "numerical",
      "flow": "given → find → formula → substitute → result",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.22",
      "type": "short",
      "flow": "diagram + short inference",
      "needsFigure": true,
      "sample": null
    },
    {
      "number": "3.23",
      "type": "long",
      "flow": "part tabs + derivation ledger",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.24",
      "type": "long",
      "flow": "part tabs + derivation ledger",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.25",
      "type": "long",
      "flow": "part tabs + derivation ledger",
      "needsFigure": false,
      "sample": null
    },
    {
      "number": "3.26",
      "type": "long",
      "flow": "part tabs + derivation ledger",
      "needsFigure": false,
      "sample": null
    }
  ]
};
