#!/bin/bash
# Builds llama.cpp from the branch NVIDIA's model card points to, turns the published BF16 file into 8 bits,
# and compiles play.cpp and answer.cpp. Everything ends up in work/. Steps that are already done are skipped.
set -euo pipefail
COMMIT=c7a2009584dce855eb7dece379010e89f1ceb521
FILE=NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16.gguf
SUM=9cbc59e3100d768affe4372fb0cc5cbc2ed28c3e19529171aadd254f344ccd17
mkdir -p work/lib && cd work

if [ ! -f lib/libllama.a ]; then
  git init -q llama.cpp && cd llama.cpp
  git fetch -q --depth 1 https://github.com/shan18/llama.cpp.git $COMMIT && git checkout -q FETCH_HEAD && cd ..
  if [ "$(uname -m)" = x86_64 ]; then CPU="-DGGML_NATIVE=OFF -DGGML_AVX2=ON -DGGML_FMA=ON -DGGML_F16C=ON -DGGML_BMI2=ON"; else CPU="-DGGML_NATIVE=ON"; fi
  cmake -S llama.cpp -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF $CPU \
    -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_BUILD_SERVER=OFF -DLLAMA_BUILD_APP=OFF \
    -DLLAMA_BUILD_UI=OFF -DLLAMA_USE_PREBUILT_UI=OFF -DLLAMA_OPENSSL=OFF > cmake.log
  cmake --build build --target llama-quantize -j "$(nproc)" > make.log || { tail -40 make.log; exit 1; }
  cp llama.cpp/include/*.h llama.cpp/ggml/include/*.h "$(find build -name llama-quantize -type f | head -1)" lib/
  find build \( -name 'libllama.a' -o -name 'libggml*.a' \) -exec cp {} lib/ \;
fi
for p in shell-game/play answer; do
  g++ -O2 -std=c++17 -Wno-deprecated-declarations ../$p.cpp -Ilib -Wl,--start-group lib/*.a -Wl,--end-group -fopenmp -lpthread -ldl -lm -o "$(basename $p)"
done

if [ ! -f q8.gguf ] || [ "${1:-}" = bf16 ]; then
  [ -f bf16.gguf ] || curl -sSfL --retry 5 -o bf16.gguf "https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-GGUF/resolve/main/$FILE"
  echo "$SUM  bf16.gguf" | sha256sum -c
  [ -f q8.gguf ] || lib/llama-quantize bf16.gguf q8.gguf Q8_0 "$(nproc)" 2>&1 | tail -2
  [ "${1:-}" = bf16 ] || rm bf16.gguf
fi
ls -la play answer *.gguf
