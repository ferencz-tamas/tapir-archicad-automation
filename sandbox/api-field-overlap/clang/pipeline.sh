# Full run: parse every version, merge, union, add the generic field table, report.
# usage: bash pipeline.sh 30 29 28 27 26 25   (needs scratchpad/cfg<NN> from cmake and the DevKits)
SP=${SP:-C:/Users/feren/AppData/Local/Temp/claude/s/924303941570/scratchpad}
rm -f run_versions.done
bash run_versions.sh "$@"
args=""
for v in "$@"; do py merge.py "$SP/tu$v" ../overlap_clang_$v.json | cut -c1-90; args="$args $v=../overlap_clang_$v.json"; done
node union.js ../overlap_clang.json $args && node add_generic.js ../overlap_clang.json
cd .. && node measure.js > /dev/null && MODE=clang OUT=clang_out node report.js > /dev/null && echo pipeline-done > clang/pipeline.done
