# usage: bash run_versions.sh 28 27 26 25   (needs scratchpad/cfg<NN> from cmake and the DevKits)
SP=${SP:-C:/Users/feren/AppData/Local/Temp/claude/s/924303941570/scratchpad}
for v in "$@"; do py run_all.py "$SP/cfg$v" "$SP/tu$v" > run_all_$v.log 2>&1; done
echo done > run_versions.done
