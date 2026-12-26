#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Put the host Swift's clang resource headers in the Darwin SDK. The Swift frontend reads them
# there, and arm_neon.h names builtins of the clang it ships with. An SDK packaged whole from
# Xcode (.github/ci/darwin-sdk.sh) already has Apple's headers under the same clang version, for
# Apple's clang: with those, _Builtin_intrinsics does not compile and neither does anything that
# imports SwiftUI. So the contents are compared, not only the presence of a file. The toolchain's
# packages put the headers under lib/ or usr/lib/.
#
#   DARWIN_SDK=... build/swift-headers.sh
set -euo pipefail
: "${DARWIN_SDK:?}"
found=0
for d in /usr/lib/swift/lib/clang/*/include /usr/lib/swift/usr/lib/clang/*/include; do
    [ -f "$d/arm_neon.h" ] || continue
    found=1
    v=$(basename "$(dirname "$d")")
    inc=$DARWIN_SDK/Developer/Toolchains/XcodeDefault.xctoolchain/usr/lib/clang/$v/include
    if ! diff -rq "$d" "$inc" >/dev/null 2>&1; then
        echo "copying clang $v resource headers into the SDK"
        mkdir -p "$inc"
        rsync -a --checksum --delete "$d/" "$inc/"
    fi
done
[ "$found" = 1 ] || { echo "no Swift clang resource headers under /usr/lib/swift" >&2; exit 1; }
