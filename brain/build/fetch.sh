#!/bin/bash
# Downloads the public brain atlases the film is built from (nothing of theirs is stored in this repo).
set -e; mkdir -p ../work/dl && cd ../work/dl
pip download --no-deps -q -d p subcortex-visualization==1.3.4 atlasreader==0.3.2 mne
for w in subcortex_visualization atlasreader; do [ -d x/$w ] || unzip -qo "p/$w"*.whl -d x; done
[ -d x/mne ] || unzip -qo p/mne-*.whl 'mne/data/fsaverage/fsaverage-head.fif' -d x
B=https://raw.githubusercontent.com/neurolabusc/surf-ice/HEAD/BrainNet
for h in lh rh; do [ -s icbm.$h.mz3 ] || curl -fsSL -o icbm.$h.mz3 $B/BrainMesh_ICBM152.$h.mz3; done
[ -s cereb.mz3 ] || curl -fsSL -o cereb.mz3 $B/BrainMesh_Cerebellum_by_SLF.mz3
ls -la
