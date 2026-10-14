# Astra's independent review: findings as relayed by the owner (2026-10-14)

Astra's full review is not in this repository and was not available to me. This file records the findings as the owner
summarised them, so that `ASTRA_RESPONSE.md` can answer each point. If Astra's full text becomes available, it should
be added here unchanged and the response re-checked against it.

**Git history:** verified by Astra. Astra recommends **not approving Gate 1 yet**, and the owner agrees.

## Findings

1. **Construct-card physics.** Several Laws of Motion construct cards contain incorrect, incomplete or insufficiently
   qualified physics statements, particularly LOM-02, 09, 18, 23, 31, 33 and 36.
2. **Misconceptions are not operators.** The 131 supposedly computable misconceptions are mostly classified
   descriptions, not implemented and validated error operators. Misconceptions, procedural errors and arithmetic slips
   need clearer distinctions.
3. **Reuse is not measured.** The estimated 41–53% reuse is not actual implemented question-design reuse. Calculation
   support, parameter construction, distractor generation, assessment patterns and verification need separate
   measurements.
4. **Coverage gaps.** Some skills, including LOM-19 and LOM-29, are not explicitly assigned to planned generators.
   Coverage accounting must be clear, including what is intentionally deferred.
5. **Reproduced technical failure modes:**
   - the route finder returns incorrect solutions as successful;
   - malformed assertion–reason records produce incorrect answer keys;
   - figure accessibility labels expose the tested formulas;
   - critic failures or malformed extraction values are accepted;
   - there are insufficient checks that free-body diagrams represent physically valid interactions.
6. **Missing evidence.** Some Stage 1 scratch probes referenced in the reports are absent from Git because scratch
   directories are ignored. The evidence needed for reproducibility must be recovered or reproduced.
7. **Stage 2 acceptance.** Stage 2 needs a stronger acceptance test demonstrating genuine assessment-design reuse,
   conceptual diversity, visual questions and realistic human review effort.

## Owner's principles for the response

- We do not want to replace one collection of chapter-specific templates with another collection of slightly more
  abstract templates.
- Do not overengineer a universal framework.
- Revise Stage 1 only, and stop at Gate 1.
