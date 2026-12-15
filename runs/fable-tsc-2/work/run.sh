#!/bin/zsh
# usage: run.sh <tag> '<json cfg without tag>'   (one tscircuit pack/route run, logs in ../logs; killed after 420 s)
cd ${0:A:h} && CFG="{\"tag\":\"$1\",${2#\{}" exec perl -e 'alarm 420; exec @ARGV' /run/current-system/sw/bin/bun run gen.jsx > ../logs/$1.out 2> ../logs/$1.err
