# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What every repository of the 3D programs checks about itself.

Each module looks at one thing and has a function ``problems(root)`` that takes
the folder of a repository and returns one line for each problem, so that this
repository and every program run the same check and nobody copies it. Standard
library only.
"""

__all__: list[str] = []  # each module says its own
