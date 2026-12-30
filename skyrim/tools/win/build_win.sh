#!/usr/bin/env bash
# Dung cac cong cu osk-*.exe (da va SE) cho Windows: build_win.sh <cay_port_da_va> <StormLib>
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"; PORT="$1"; Z="$2/src/zlib"
D="$PORT/build/win-deps"; mkdir -p "$D/include" "$D/lib" "$D/obj"
cp "$Z/zlib.h" "$Z/zconf.h" "$S/lz4frame.h" "$D/include/"
( cd "$D/obj"
  rm -f ./*.o
  for f in "$Z"/*.c; do [ "${f##*/}" = compress_zlib.c ] || x86_64-w64-mingw32-gcc -O2 -c "$f" -I"$Z" -o "$(basename "$f" .c).o"; done
  x86_64-w64-mingw32-gcc -O2 -c "$S/uncompr.c" -I"$Z" -o uncompr.o
  x86_64-w64-mingw32-ar rcs ../lib/libz.a ./*.o
  x86_64-w64-mingw32-gcc -O2 -c "$S/lz4frame.c" -I"$S" -o lz4.o
  x86_64-w64-mingw32-ar rcs ../lib/liblz4.a lz4.o )
# hai cong cu rieng cua ban 3DS (light95, skin95) chua co trong CMake goc
grep -q 'va-win' "$PORT/tools/oskc/CMakeLists.txt" || cat >> "$PORT/tools/oskc/CMakeLists.txt" <<'CM'

# va-win
foreach(n light95 skin95)
  add_executable(osk-${n} ${CMAKE_SOURCE_DIR}/tools/ctr-converter/${n}.cpp)
  target_include_directories(osk-${n} PRIVATE ${CMAKE_SOURCE_DIR}/tools ${CMAKE_SOURCE_DIR}/tools/oskc
    ${CMAKE_SOURCE_DIR}/engine ${CMAKE_SOURCE_DIR}/engine/app/ctr ${CMAKE_SOURCE_DIR}/tools/ctr-converter)
  target_link_libraries(osk-${n} PRIVATE oskc_lib)
  target_link_options(osk-${n} PRIVATE -municode)
endforeach()
add_executable(osk-maps ${CMAKE_SOURCE_DIR}/engine/app/ctr/maps.cpp)
target_include_directories(osk-maps PRIVATE ${CMAKE_SOURCE_DIR}/tools ${CMAKE_SOURCE_DIR}/tools/oskc ${CMAKE_SOURCE_DIR}/engine ${CMAKE_SOURCE_DIR}/engine/app/ctr ${CMAKE_SOURCE_DIR}/tools/ctr-converter)
target_link_libraries(osk-maps PRIVATE oskc_lib)
target_compile_options(osk-light95 PRIVATE -fopenmp)
target_link_options(osk-light95 PRIVATE -fopenmp)
CM
# maps.cpp can tep do package_unix.py sinh ra (chay truoc buoc nay)
cp "$PORT/build/unix125/src/engine/app/ctr/.maps_ctr_prefix.inc" "$PORT/engine/app/ctr/"
cmake -S "$PORT" -B "$PORT/build/win" -DCMAKE_TOOLCHAIN_FILE="$PORT/cmake/mingw-w64-x86_64.cmake" \
  -DCMAKE_BUILD_TYPE=Release -DOSK_SHIP_VERSION=1.0.0 -DCMAKE_C_FLAGS="-I$D/include" -DCMAKE_CXX_FLAGS="-I$D/include" \
  -DCMAKE_EXE_LINKER_FLAGS="-static -static-libgcc -static-libstdc++ -L$D/lib"
