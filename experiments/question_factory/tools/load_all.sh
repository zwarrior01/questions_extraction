#!/usr/bin/env bash
# Load the factory chapters into Supabase (owner's OK 2026-11-15: "just push them into database").
# Each chapter: dry run, then --commit only if the dry run succeeded.
set -a; . /home/san/projects/questions_extraction/.env >/dev/null 2>&1; set +a
export QF_DB_PY=/home/san/projects/questions_extraction/.venv/bin/python
export LD_LIBRARY_PATH=$HOME/.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu
PY=/home/san/projects/qe_factory/experiments/question_factory/.venv/bin/python
while read slug batch prefix; do
  [ -z "$slug" ] && continue
  echo "===== $slug ($batch, $prefix) $(date +%H:%M)"
  cd /home/san/projects/qf_runs/$slug/experiments/question_factory || { echo "NO DIR"; continue; }
  if ! timeout 1800 $PY qf.py load $slug --batch $batch --prefix $prefix > /tmp/claude-1001/-home-san-projects-questions-extraction/3530a779-44e6-49e7-9696-53edddbee082/scratchpad/dry_$slug.log 2>&1; then
    echo "DRY RUN FAILED"; tail -15 /tmp/claude-1001/-home-san-projects-questions-extraction/3530a779-44e6-49e7-9696-53edddbee082/scratchpad/dry_$slug.log; continue
  fi
  grep -E "rows to load|held:" /tmp/claude-1001/-home-san-projects-questions-extraction/3530a779-44e6-49e7-9696-53edddbee082/scratchpad/dry_$slug.log
  if timeout 3600 $PY qf.py load $slug --batch $batch --prefix $prefix --commit > /tmp/claude-1001/-home-san-projects-questions-extraction/3530a779-44e6-49e7-9696-53edddbee082/scratchpad/commit_$slug.log 2>&1; then
    echo "FINISHED"; grep -E "loaded|inserted|nothing to load" /tmp/claude-1001/-home-san-projects-questions-extraction/3530a779-44e6-49e7-9696-53edddbee082/scratchpad/commit_$slug.log | tail -3; tail -2 /tmp/claude-1001/-home-san-projects-questions-extraction/3530a779-44e6-49e7-9696-53edddbee082/scratchpad/commit_$slug.log
  else
    echo "LOAD FAILED"; tail -20 /tmp/claude-1001/-home-san-projects-questions-extraction/3530a779-44e6-49e7-9696-53edddbee082/scratchpad/commit_$slug.log
  fi
done <<'EOF'
physics_mechanical_properties_of_solids qf_phy11_solids_s2 QSOB
physics_mechanical_properties_of_fluids qf_phy11_fluids_s2 QFLB
physics_thermodynamics qf_phy11_thermo QTDY
chemistry_1_structure_of_atom qf_chem11_atom QATM
chemistry_1_classification_of_elements_and_periodicity_in_pr qf_chem11_periodic QPER
diversity_in_the_living_world_1_the_living_world qf_bio11_living QLIV
diversity_in_the_living_world_2_biological_classification qf_bio11_bioclass QBCL
diversity_in_the_living_world_3_plant_kingdom qf_bio11_plants QPLK
EOF
echo "ALL DONE $(date +%H:%M)"
