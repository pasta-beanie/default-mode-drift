# Default Mode Drift

Software that daydreams about your open questions when you stop working.

![A made-up working day: orange bursts of work, and six blue daydreams that fall only in the gaps between them](docs/day.png)

Most AI tools only think when you ask them to. Brains don't work that way. This is a small experiment in taking one idea from neuroscience, the default mode network, and using it to decide **when** an AI should think and **what** it should think about.

You keep a folder of open questions. When nothing has happened for 20 minutes, drift picks two of them and asks a language model for one short, concrete idea about how they might connect. You vote. Liked daydreams are kept, the rest fade after a day, and every one is logged, so you can find out whether any of it was worth having.

One Python file, standard library only.

## From brain to software

![Table of four ideas and what each became in the code](docs/brain-to-software.png)

**Evidence.** The default mode network is a set of brain regions that reliably turn down during goal-directed tasks, as if a resting mode were being suspended [1]. At rest, its activity tends to run opposite to the networks used for attention [2]. In 13 patients with implanted electrodes, stimulating parts of the network made their ideas less original without reducing how many they had [3].

**Where the evidence is weaker.**
- Some of that "opposite" pattern can be produced by a common way of processing the scans [4].
- One well-known study found that mind wandering during a break helps creativity [5]. A later one found no benefit for its mind-wandering group and calls the evidence inconsistent [6].

**Speculation.** That any of this carries over to a language model. Drift borrows the schedule and the pairing. It does not model a brain, and the model is not resting or dreaming.

## What it comes up with

![Six example questions joined by the pairs drift chose, with one daydream quoted](docs/daydreams.png)

The six questions in [`example/loops`](example/loops) were written for this repo. The six daydreams in [`example/sample-run.jsonl`](example/sample-run.jsonl) are one full run with nothing picked out or removed. (Earlier runs were used to settle the prompt.) Judge for yourself. A better one:

> Slime mould tubes that thicken under flow could be tested against coupled metronomes: treat each tube as a coupling link whose strength grows with traffic, then sweep the reinforcement rate to see whether a network of pendulums locks into step at a lower threshold than a fixed-coupling board. The open question is whether the reinforcement rule that routes food also decides when the clocks sync.

And a weaker one, where two questions are placed side by side and never really meet:

> Physarum's tube-thickening could be tested as a routing heuristic for bus lines, with ridership counts from a city's transit data as the food sources. Sonified sorting might show whether listeners can tell quicksort's partition pattern from bubble sort's, but the open question is whether they retain anything about the algorithm afterward.

## Try it

Needs Python 3.10 or newer. By default it calls [Claude Code](https://claude.com/claude-code) with a small model. Any command that reads a prompt on stdin and prints a reply will do.

```bash
git clone https://github.com/pasta-beanie/default-mode-drift.git
```

```bash
cd default-mode-drift
```

See a pair and the prompt, with no model call and nothing written:

```bash
python3 drift.py --home example dry-run
```

One real daydream:

```bash
python3 drift.py --home example now
```

## Use it on your own questions

Make a folder with a `loops/` folder inside it, and write one question or idea per file:

```markdown
---
project: sound
---
Can listening to sorting algorithms teach you how they work?

People say they can hear the difference, but nobody has checked whether they learn anything.
```

Then a `config.json`. Without `"enabled": true`, drift never calls a model.

| Setting | Default | What it does |
|---|---|---|
| `enabled` | `false` | The off switch. A missing or broken config also means off |
| `temperature` | `0.4` | How often a pair may cross projects: 0 never, 1 anything goes |
| `daily_cap`, `rest_cap` | `6`, `2` | Daydreams a day, and in one quiet stretch |
| `idle_minutes` | `20` | How long nothing must happen before it wanders |
| `fade_hours` | `24` | When an unvoted daydream expires |
| `watch` | Claude Code session files | Files that change while you work. Add your own folders here |
| `command` | Claude Code, Haiku | What to run. For a local model: `["ollama", "run", "your-model"]` |

Run the check every half hour with cron:

```
*/30 * * * * python3 /path/to/drift.py --home /path/to/folder tick
```

Then vote:

```bash
python3 drift.py --home FOLDER              # what it dreamt up
python3 drift.py --home FOLDER + ID         # keep it
python3 drift.py --home FOLDER - ID         # turn it down
python3 drift.py --home FOLDER used ID "how it helped"
python3 drift.py --home FOLDER stats
```

**Privacy.** The text of two loops goes to whatever model you configure. Put `private: true` at the top of a file and it is never read.

## Is it any good?

I don't know yet. I run a version of this on my own notes as a 30-day trial that began on 19 December 2026. The measure is how many daydreams lead to real work, next to ordinary ideas from the same weeks. If none do, I'll switch it off and say so here.

## Others have been here

The idea is not new. Gwern's essay [LLM Daydreaming](https://gwern.net/ai-daydreaming) (2025) proposes a background loop that pairs random concepts and filters the results with a second model. [lex-default-mode-network](https://github.com/LegionIO/lex-default-mode-network) is a Ruby take on an idle mode for agents. What I wanted to add is small: a person votes instead of a model, work suppresses it, and the log is built to answer whether it earns its keep.

## Tests

```bash
python3 -m unittest discover -s tests
```

Developed on macOS. The pictures are drawn by `docs/make_pictures.py`, which runs the real scheduling code.

## References

1. Raichle ME et al. A default mode of brain function. *PNAS* 2001. [doi:10.1073/pnas.98.2.676](https://doi.org/10.1073/pnas.98.2.676)
2. Fox MD et al. The human brain is intrinsically organized into dynamic, anticorrelated functional networks. *PNAS* 2005. [doi:10.1073/pnas.0504136102](https://doi.org/10.1073/pnas.0504136102)
3. Bartoli E et al. Default mode network electrophysiological dynamics and causal role in creative thinking. *Brain* 2024. [doi:10.1093/brain/awae199](https://doi.org/10.1093/brain/awae199)
4. Murphy K et al. The impact of global signal regression on resting state correlations. *NeuroImage* 2009. [doi:10.1016/j.neuroimage.2008.09.036](https://doi.org/10.1016/j.neuroimage.2008.09.036)
5. Baird B et al. Inspired by distraction: mind wandering facilitates creative incubation. *Psychological Science* 2012. [doi:10.1177/0956797612446024](https://doi.org/10.1177/0956797612446024)
6. Teng SC, Lien YW. Propensity or diversity? Investigating how mind wandering influences the incubation effect of creativity. *PLoS ONE* 2022. [doi:10.1371/journal.pone.0267187](https://doi.org/10.1371/journal.pone.0267187)

Found through PubMed; summarised from the abstracts.

MIT licence.
