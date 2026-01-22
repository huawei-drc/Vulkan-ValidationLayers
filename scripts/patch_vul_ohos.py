#!/usr/bin/env python3
# Copyright (c) 2025 The Khronos Group Inc.
# Copyright (c) 2025 Valve Corporation
# Copyright (c) 2025 LunarG, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
Patch Vulkan-Utility-Libraries safe_struct_generator.py to add OHOS opaque types.

OHOS types (OH_NativeBuffer, NativeWindow) are opaque like Android's AHardwareBuffer
and cannot be deep-copied. This script adds them to the abstract_types list so the
generator produces shallow pointer copies instead of allocation attempts.

Usage:
    python patch_vul_ohos.py <path_to_vul_scripts_dir>

Example:
    python patch_vul_ohos.py external/Vulkan-Utility-Libraries/scripts
"""

import argparse
import os
import re
import sys

# OHOS opaque types that need to be added to VUL's abstract_types
# Note: OHNativeWindow is typedef'd to struct NativeWindow, but the generator
# sees the typedef name used in struct members, so we add 'OHNativeWindow'.
OHOS_ABSTRACT_TYPES = [
    'OH_NativeBuffer',
    'OHNativeWindow',
]


def patch_safe_struct_generator(vul_scripts_dir: str) -> bool:
    """
    Patch VUL's safe_struct_generator.py to add OHOS abstract types.

    Returns True if patch was applied or already present, False on error.
    """
    generator_path = os.path.join(
        vul_scripts_dir, 'generators', 'safe_struct_generator.py'
    )

    if not os.path.isfile(generator_path):
        print(f"ERROR: Cannot find {generator_path}")
        return False

    with open(generator_path, 'r') as f:
        content = f.read()

    # Check if already patched (look for OHNativeWindow specifically)
    if 'OHNativeWindow' in content:
        print(f"INFO: {generator_path} already contains OHOS types")
        return True

    # Find the abstract_types list and add OHOS types
    # Pattern: self.abstract_types = [...existing types...]
    pattern = r"(self\.abstract_types\s*=\s*\[)([^\]]+)(\])"

    def add_ohos_types(match):
        prefix = match.group(1)
        existing = match.group(2)
        suffix = match.group(3)

        # Add OHOS types with proper formatting
        ohos_entries = ",\n            ".join(f"'{t}'" for t in OHOS_ABSTRACT_TYPES)

        # Append to existing list (before closing bracket)
        if existing.rstrip().endswith(','):
            new_content = f"{prefix}{existing}            {ohos_entries}\n        {suffix}"
        else:
            new_content = f"{prefix}{existing},\n            {ohos_entries}\n        {suffix}"

        return new_content

    new_content, count = re.subn(pattern, add_ohos_types, content, count=1)

    if count == 0:
        print(f"ERROR: Could not find abstract_types in {generator_path}")
        return False

    with open(generator_path, 'w') as f:
        f.write(new_content)

    print(f"SUCCESS: Patched {generator_path} with OHOS abstract types")
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Patch VUL safe_struct_generator.py to add OHOS opaque types'
    )
    parser.add_argument(
        'vul_scripts_dir',
        help='Path to Vulkan-Utility-Libraries/scripts directory'
    )

    args = parser.parse_args(argv)

    if not os.path.isdir(args.vul_scripts_dir):
        print(f"ERROR: {args.vul_scripts_dir} is not a directory")
        return 1

    if not patch_safe_struct_generator(args.vul_scripts_dir):
        return 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
