# Release 16 · Visual evidence register

**Historical scope.** The eight diagrams below describe v16. See the [v20 five-tab guide](../integration/release-v20.md) for the current workflow and Statistics screenshots.

[Dashboard walkthrough](../integration/release-v16.md#visual-walkthrough) · [Release evidence](../integration/release-v16.md#evidence-and-limits) · [Management records](../project-management/README.md)

The four technical views below separate research, user actions, computation and layout. The runtime view identifies where those computations run. The management views record delivery milestones, not elapsed effort.

| View | Check against release 16 | Files |
| --- | --- | --- |
| Scientific architecture | The validated engine feeds the application. Ridge remains experimental and AI supports research. | [SVG](../architecture/scenario-lab.svg) · [Mermaid](../architecture/scenario-lab.mmd) |
| Functional architecture | One of nine cities, seven controls, three horizons and two comparison references. | [SVG](01-functional-architecture.svg) · [Mermaid](01-functional-architecture.mmd) |
| Calculation flow | The UI supplies absolute inputs. Python restores edits, checks constraints and carries shifts forward. | [SVG](02-scenario-flow.svg) · [Mermaid](02-scenario-flow.mmd) |
| Desktop layout | Four tabs, starting month, endpoint cards and price band. No separate change-date selector. | [SVG](03-ui-layout.svg) · [Mermaid](03-ui-layout.mmd) |
| Production path | Verified the existing Sites Worker, authenticated FastAPI and private v3 path. The core calculation does not require Gemini. | [SVG](04-production-v16.svg) · [Mermaid](04-production-v16.mmd) |
| Work breakdown | Pilot parity and release integration have distinct evidence. Historical gaps remain separate. | [SVG](../project-management/diagrams/work-breakdown-structure.svg) · [Mermaid](../project-management/diagrams/work-breakdown-structure.mmd) |
| Timeline | Added the Python commit and Sites publication in UTC. | [SVG](../project-management/diagrams/project-timeline.svg) · [Mermaid](../project-management/diagrams/project-timeline.mmd) |
| Gantt | Added the verified release day without inferring work durations. | [SVG](../project-management/diagrams/gantt-chart.svg) · [Mermaid](../project-management/diagrams/gantt-chart.mmd) |

The [earlier prototype screenshot](dashboard.jpg) remains evidence for the historical dashboard review. Use the [five release captures](../integration/release-v16.md#visual-walkthrough) for the current interface.
