# Roadmap

The project advances through evidence-based milestones rather than estimated completion percentages.

| Milestone | Verification |
| --- | --- |
| Native build baseline | ARM64 libmain.so link verified in CI #8 |
| Runtime staging | ELF ABI, dependencies, SDL_main export |
| Experimental APK | Gradle packaging and native contents |
| Device startup | Installation and real Android launch logs |
| Game data compatibility | Original archives, fsgame.ltx, Lua bindings |
| First gameplay | Menu, first location, rendering, audio, input |
| Stability | Save/load, lifecycle, performance and regression tests |
| Release readiness | Complete dependency license audit and distribution compliance |

The experimental APK and engine binaries are not published until the [distribution gate](docs/LICENSE_RELEASE_GATE.md) is satisfied. No release dates or playability claims until the relevant milestone is tested.
