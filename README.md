<div align="center">

# HarnessTax

[Website](https://harnesstax.github.io/accountant/) · [Paper](https://arxiv.org/abs/2612.05657) · [Dataset](https://huggingface.co/datasets/melissapan/harnesstax)

See where your coding agent's tokens go, from the logs that Claude Code, Codex and Pi already keep.

</div>

## About

HarnessTax offers two things:

- **An analysis of every session on your host.** One command prints an overview and opens a dashboard in your browser.
- **A plug-in for each agent.** Type `/ht` in Claude Code or Pi, or `ht` in Codex, for the report of the session you
  are in.

Both run locally and make no model calls, so the analysis adds no cost.

Every coding agent runs a model inside a harness, the software that decides what goes into each model call. Our
[paper](https://arxiv.org/abs/2612.05657) finds that, for a fixed model, the harness has little effect on success rate
but a much larger effect on cost, which we call the harness tax. HarnessTax splits the cost of your own sessions with
the paper's method.

## Getting started

### Understand every session on your host

```bash
uvx harnesstax all --open
```

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/dashboard-dark.png"><img alt="The dashboard, with the total cost and where the cost goes for all agents and for each one" src="docs/images/dashboard-light.png" width="100%"></picture>

<sub>The picture shows a sample of the paper's public runs.</sub>

### Understand the session you are in

| Agent | Install once | Then type |
|---|---|---|
| Claude Code | `/plugin marketplace add HarnessTax/harnesstax`<br>`/plugin install harnesstax@harnesstax` | `/ht` |
| Codex | `codex plugin marketplace add HarnessTax/harnesstax`<br>`codex plugin add harnesstax@harnesstax` | `ht` |
| Pi | `pi install npm:harnesstax` | `/ht` |

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/terminal-ht-dark.svg"><img alt="Claude Code after typing /ht: the report of the session, with bars of where its cost goes" src="docs/images/terminal-ht-light.svg"></picture>

`/ht all` (`ht all` in Codex) shows the overview of every session and writes the dashboard. When you quit Claude
Code or Pi, the session's report prints in your terminal.

### From your phone

HarnessTax works with [Remote Control](https://code.claude.com/docs/en/remote-control), where the Claude app on your
phone drives Claude Code on your host. To see every session, send Claude:

```text
Run uvx harnesstax all and show me its output exactly as printed.
```

To install the plug-in, send:

```text
Run claude plugin install harnesstax --marketplace HarnessTax/harnesstax
```

Then send `/reload-plugins` and `/ht`. With Remote Control on, the report comes as Claude's reply, for the cost of one
model call.

For more details:

- [Full guide](docs/guide.md)
- [Cost-splitting method](docs/method.md)
- [Reproducing the paper](paper/README.md)
- [Reproducing the paper in Colab](notebooks/README.md): Hugging Face → Google Drive → Colab → Google Drive

## Contributing

HarnessTax is plain Python with no dependencies. Each agent has an adapter in
[`src/harnesstax/adapters/`](src/harnesstax/adapters/) that reads its logs. The cost split and the reports are the same
for every agent. To add an agent, start with [`adapters/__init__.py`](src/harnesstax/adapters/__init__.py), which
describes what an adapter does. The plug-ins are in [`integrations/`](integrations/), and Codex's in
[`src/codex-plugin/`](src/codex-plugin/).

```bash
python3 -m pytest -q                        # run the tests
PYTHONPATH=src python3 -m harnesstax all    # run from a clone
```

## Citation

If you use HarnessTax, please cite our [paper](https://arxiv.org/abs/2612.05657):

```bibtex
@misc{pan2026harnesstaxdoesharnessmatter,
      title={HarnessTax: How Much Does the Harness Matter for Coding Agents?},
      author={Melissa Z. Pan and Shuo Yang and Negar Arabzadeh and Wei-Lin Chiang and Ion Stoica and Matei Zaharia},
      year={2026},
      eprint={2612.05657},
      archivePrefix={arXiv},
      primaryClass={cs.AI},
      url={https://arxiv.org/abs/2612.05657},
}
```

## License

[Apache 2.0](LICENSE)
