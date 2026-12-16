#!/usr/bin/env bash
# Fetch and build the external baselines used by bench/baselines_ext.py into tools/ (not in git).
#   cmix     https://github.com/byronknoll/cmix         (source, built here)
#   paq8px   https://github.com/hxim/paq8px             (source, built here)
#   nncp     https://bellard.org/nncp/  2024-06-05      (source + prebuilt libnc.so)
#   ts_zip   https://bellard.org/ts_zip/ 2024-03-02     (prebuilt binary + RWKV-169M weights)
set -eu
cd "$(dirname "$0")/.."
mkdir -p tools && cd tools
[ -d cmix ] || git clone -q --depth 1 https://github.com/byronknoll/cmix.git
[ -d paq8px ] || git clone -q --depth 1 https://github.com/hxim/paq8px.git
[ -d nncp ] || { mkdir nncp && curl -sL https://bellard.org/nncp/nncp-2024-06-05.tar.gz | tar xz -C nncp; }
[ -d tszip ] || { mkdir tszip && curl -sL https://bellard.org/ts_zip/ts_zip-2024-03-02.tar.gz | tar xz -C tszip; }
(cd cmix && make CXX=clang++ cmix LFLAGS="-std=c++17 -Wall -DP1_MODE=2 -DP3_BATCH -DP2_FASTMATH -DLSTM_QUANT=8 -Ofast -march=native -DNDEBUG")  # the makefile pins clang++-17
(cd paq8px/build && cmake .. -DCMAKE_BUILD_TYPE=Release -DNATIVECPU=ON && make -j8)
(cd nncp/nncp-2024-06-05 && make)
echo "built: tools/cmix/cmix tools/paq8px/build/paq8px tools/nncp/nncp-2024-06-05/nncp tools/tszip/ts_zip-2024-03-02/ts_zip"
