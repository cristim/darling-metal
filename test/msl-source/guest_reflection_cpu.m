// SPDX-FileCopyrightText: 2026 Darling Developers
// SPDX-License-Identifier: MPL-2.0
// CFLAGS: -nostdinc++ -isystem src/external/libcxx/include -x objective-c++ -std=c++17 -DDARLING_METAL_ENABLED=1 -I src/external/metal/private-include -I src/external/metal/deps/indium/include -fno-objc-arc -Wno-deprecated-declarations -Wno-nullability-completeness src/external/metal/test/msl-source/reflection.mm -x none -framework Foundation -framework Metal -lc++

// Temporary guest-test wrapper compiling the pure-CPU MTLReadMSLReflection
// reflection.mm unit test for Slice 4 (no Metal device required).
