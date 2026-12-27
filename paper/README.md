# Rebuilding the figures and tables of the HarnessTax paper

[Paper](https://arxiv.org/abs/2612.05657) · [Dataset](https://huggingface.co/datasets/melissapan/harnesstax) · [Website](https://harnesstax.github.io/) · [The HarnessTax tool](../README.md)

[![arXiv](https://img.shields.io/badge/arXiv-2612.05657-b31b1b)](https://arxiv.org/abs/2612.05657)
[![Dataset](https://img.shields.io/badge/Dataset-melissapan%2Fharnesstax-ffc107?logo=huggingface&logoColor=white)](https://huggingface.co/datasets/melissapan/harnesstax)

This folder rebuilds the figures and tables of the paper
[*HarnessTax: How Much Does the Harness Matter for Coding Agents?*](https://arxiv.org/abs/2612.05657) from the public
release of its runs. 58 of the paper's 63 figures and tables rebuild from the release (the other five are diagrams and
descriptive tables). Each one has a function that rebuilds it, and tests that check the result against the values the
paper prints. Six of them are rebuilt only in part; [What is not reproduced](#what-is-not-reproduced) says which parts.

<p align="center">
<img alt="Figure 1 of the paper: success rate, main-agent turns and cost per run of Fable 5 in Claude Code, Codex and Pi on TB4" src="../docs/images/paper-figure1.png" width="720"><br>
<sub>Figure 1 of the paper: Fable 5 in Claude Code, Codex and Pi on TB4. <code>python run_all.py figure 1</code> rebuilds it.</sub>
</p>

The numbers below are those of the paper's first version on arXiv,
[arXiv:2612.05657v1](https://arxiv.org/abs/2612.05657v1) (December 3, 2026). Another version of the paper may number
its figures and tables differently. `harnesstax_paper/items.py` holds the numbering.

## Quick start

```bash
git clone https://github.com/HarnessTax/harnesstax
cd harnesstax/paper
pip install -r requirements.txt
python fetch.py --traces        # the release, with every run's archive (16.6 GB)
python run_all.py figure 1      # one figure: out/figure01_fable5_tb4.pdf
python run_all.py table 4       # one table, as LaTeX: out/table04_dataset.tex
python run_all.py --list        # every figure and table, with its section, code and output
python run_all.py               # all of them (about four minutes on a large machine)
python -m pytest tests          # check the rebuilt values against the paper's
```

No API key is needed.

### In Colab, with Google Drive

[`notebooks/reproduce_paper.ipynb`](../notebooks/reproduce_paper.ipynb) runs the same steps in Colab through
[`reproduce.py`](reproduce.py), the runner in this folder. The data takes the path Hugging Face → Google Drive → Colab: the runner
copies the release from its Drive copy to the Colab machine, checks every file against the release's `SHA256SUMS`,
and downloads from Hugging Face only the files that Drive lacks or that fail the check, writing them back to Drive. It
then runs `run_all.py` and `pytest` here and saves `out/`, the logs and a `summary.json` to a dated folder in Drive. Use
a High-RAM runtime: the refusal scan (Tables 3, 8 and 9) runs out of memory on a standard one. The runner also works
from a shell (`python paper/reproduce.py --help`); [`notebooks/README.md`](../notebooks/README.md) has the details.

## Figures and tables

| | Section | What it shows | Command | Output | Code |
|---|---|---|---|---|---|
| Figure 1 | 1 | Fable 5 in three harnesses on TB4: success rate, main-agent turns and cost per run | `python run_all.py figure 1` | `out/figure01_fable5_tb4.pdf` | `harness_comparison.figure_teaser` |
| Figure 2 | 1, 4 | Success rate and cost of every model and harness, with the cost-success frontier | `python run_all.py figure 2` | `out/figure02_cost_success_frontier.pdf` | `harness_comparison.figure_pareto` |
| Figure 3 | 2 | The parts of a coding-agent harness | not reproduced: a diagram; it holds no data | | |
| Figure 4 | 4 | Spread of success rate and cost across harnesses and across models | `python run_all.py figure 4` | `out/figure04_harness_vs_model_spread.pdf` | `harness_comparison.figure_effects` |
| Figure 5 | 6.1 | Main-agent turns, model calls by role and cost per run (three examples) | `python run_all.py figure 5` | `out/figure05_turns_calls_cost.pdf` | `cost_breakdown.figure_steps_main` |
| Figure 6 | 6.2 | Where the cost of a TB4 run comes from (Fable 5 and GPT-5.6 Sol) | `python run_all.py figure 6` | `out/figure06_cost_by_part.pdf` | `cost_breakdown.figure_context_main` |
| Figure 7 | 8 | Cost and success rate of each change to a Codex component | `python run_all.py figure 7` | `out/figure07_component_changes.pdf` | `component_studies.figure_pareto` |
| Figure 8 | App. A | Wall-clock time per run (partly: see below) | `python run_all.py figure 8` | `out/figure08_run_durations.pdf` | `dataset.figure_durations` |
| Figure 9 | App. B.1.1 | Cost per run and success rate of each model in each harness | `python run_all.py figure 9` | `out/figure09_cost_success_per_model.pdf` | `harness_comparison.figure_per_model` |
| Figure 10 | App. B.1.12 | Task-level success differences between harnesses | `python run_all.py figure 10` | `out/figure10_task_differences.pdf` | `comparison_statistics.figure_task_differences` |
| Figure 11 | App. B.1.13 | Figure 2 with Cursor CLI added | `python run_all.py figure 11` | `out/figure11_frontier_with_cursor_cli.pdf` | `cursor_cli.figure_cursor_pareto` |
| Figure 12 | App. B.2.1 | Turns, calls by role and cost per run of all eight models on TB4 | `python run_all.py figure 12` | `out/figure12_turns_calls_cost_tb4.pdf` | `cost_breakdown.figure_steps_full_tb4` |
| Figure 13 | App. B.2.1 | The same on SWE-bench Lite (left) and TB2 (right) | `python run_all.py figure 13` | `out/figure13_turns_calls_cost_swe.pdf`<br>`out/figure13_turns_calls_cost_tb2.pdf` | `cost_breakdown.figure_steps_swe_tb2` |
| Figure 14 | App. B.2.1 | Where the cost of a TB4 run comes from, all eight models | `python run_all.py figure 14` | `out/figure14_cost_by_part_all_models.pdf` | `cost_breakdown.figure_context_full` |
| Figure 15 | App. B.2.1 | Calls, cost per call and cost breakdown of every pair on SWE-bench Lite | `python run_all.py figure 15` | `out/figure15_swe_calls_and_cost.pdf` | `cost_breakdown.figure_swe_full` |
| Figure 16 | App. B.3.1 | Companion panels to Figure 7 (SWE-bench Lite, TB2 at max effort, GPT-5.6 Luna) | `python run_all.py figure 16` | `out/figure16_component_changes_more.pdf` | `component_studies.figure_pareto_more` |
| Figure 17 | App. B.3.5 | All twelve tool-set comparisons | `python run_all.py figure 17` | `out/figure17_tool_sets.pdf` | `component_studies.figure_tool_interface` |
| Figure 18 | App. B.3.7 | Success, cost and wall time when Claude Code compacts earlier or never | `python run_all.py figure 18` | `out/figure18_compaction_threshold.pdf` | `component_studies.figure_compaction_ablation` |
| Figure 19 | App. B.3.7 | How often the main agent compacts its context (TB4, TB-Science) | `python run_all.py figure 19` | `out/figure19_compaction_frequency.pdf` | `component_studies.figure_compaction_frequency` |
| Figure 20 | App. B.3.7 | Main-agent context at each model call, one run per compaction setting | `python run_all.py figure 20` | `out/figure20_context_per_call.pdf` | `component_studies.figure_compaction_context` |
| Figure 21 | App. D.2 | Tool execution paths in Codex and the two four-tool variants | not reproduced: a diagram; it holds no data | | |
| Figure 22 | App. D.4 | Tool-output handling in Codex and the three variants | not reproduced: a diagram; it holds no data | | |
| Table 1 | 3 | Run settings of each benchmark | `python run_all.py table 1` | `out/table01_run_settings.tex` | `harness_comparison.table_study` |
| Table 2 | 4 | Selected comparisons of two harnesses running the same model | `python run_all.py table 2` | `out/table02_selected_comparisons.tex` | `harness_comparison.table_examples` |
| Table 3 | 7 | Safety refusals and reward-hacking passes by harness | `python run_all.py table 3` | `out/table03_refusals_by_harness.tex` | `refusals.table_by_harness` |
| Table 4 | App. A | The scored runs, their recorded cost and per-call records | `python run_all.py table 4` | `out/table04_dataset.tex` | `dataset.table_dataset` |
| Table 5 | App. A | Benchmarks and how their tasks were chosen | `python run_all.py table 5` | `out/table05_benchmarks.tex` | `dataset.table_workloads` |
| Table 6 | App. B.1.1 | Success rate of every pair | `python run_all.py table 6` | `out/table06_success_rates.tex` | `harness_comparison.table_success` |
| Table 7 | App. B.1.1 | Mean cost per run of every pair | `python run_all.py table 7` | `out/table07_costs.tex` | `harness_comparison.table_costs` |
| Table 8 | App. B.1.2 | Passes that fetched benchmark material (reward hacking), by pair | `python run_all.py table 8` | `out/table08_reward_hacking.tex` | `comparison_statistics.table_reward_hacking` |
| Table 9 | App. B.1.3 | Refused model responses by benchmark, harness and model | `python run_all.py table 9` | `out/table09_refusals_by_benchmark.tex` | `refusals.table_by_benchmark` |
| Table 10 | App. B.1.5 | Tests of the two-harness comparisons per benchmark | `python run_all.py table 10` | `out/table10_tests_per_benchmark.tex` | `comparison_statistics.table_tests` |
| Table 11 | App. B.1.5 | Two-harness comparisons counted by outcome | `python run_all.py table 11` | `out/table11_comparison_outcomes.tex` | `harness_comparison.table_contrasts` |
| Table 12 | App. B.1.5 | Every statistically detectable success-rate gap | `python run_all.py table 12` | `out/table12_detectable_gaps.tex` | `harness_comparison.table_detectable` |
| Table 13 | App. B.1.5 | Every comparison of two harnesses running the same model | `python run_all.py table 13` | `out/table13_all_comparisons.tex` | `harness_comparison.table_all_comparisons` |
| Table 14 | App. B.1.6 | Pooled tests per benchmark, each pair of harnesses averaged over models | `python run_all.py table 14` | `out/table14_pooled_over_models.tex` | `comparison_statistics.table_pooled` |
| Table 15 | App. B.1.7 | Spread of success rate and cost across harnesses and across models | `python run_all.py table 15` | `out/table15_harness_vs_model_spread.tex` | `comparison_statistics.table_effects` |
| Table 16 | App. B.1.8 | The harness tax under stricter and looser rules for similar success rates | `python run_all.py table 16` | `out/table16_similarity_rules.tex` | `harness_comparison.table_margins` |
| Table 17 | App. B.1.9 | The harness tax when both harnesses use the provider's own API format | `python run_all.py table 17` | `out/table17_native_api_formats.tex` | `comparison_statistics.table_native_tax` |
| Table 18 | App. B.1.10 | How often each pair stays on the cost-success frontier when tasks are redrawn | `python run_all.py table 18` | `out/table18_frontier_stability.tex` | `comparison_statistics.table_frontier` |
| Table 19 | App. B.1.11 | Published success rates compared with ours | `python run_all.py table 19` | `out/table19_published_scores.tex` | `harness_comparison.table_published` |
| Table 20 | App. B.1.12 | Task-by-task differences between harnesses, against run-to-run noise | `python run_all.py table 20` | `out/table20_task_differences.tex` | `comparison_statistics.table_task_differences` |
| Table 21 | App. B.1.13 | Success rate and cost of Cursor CLI beside the three harnesses | `python run_all.py table 21` | `out/table21_cursor_cli.tex` | `cursor_cli.table_cursor` |
| Table 22 | App. B.1.13 | Cursor CLI compared with each harness running the same model | `python run_all.py table 22` | `out/table22_cursor_cli_tests.tex` | `cursor_cli.table_cursor_tests` |
| Table 23 | App. B.1.13 | Cursor CLI's subagents by model (partly: see below) | `python run_all.py table 23` | `out/table23_cursor_cli_subagents.tex` | `cursor_cli.table_cursor_subagents` |
| Table 24 | App. B.2.2 | Claude Code's subagents on TB4, by model | `python run_all.py table 24` | `out/table24_claude_code_subagents.tex` | `cost_breakdown.table_subagents` |
| Table 25 | App. B.2.2 | What Claude Code's subagents do on TB4 (GPT-5.6 Sol and Luna) | `python run_all.py table 25` | `out/table25_subagent_behavior.tex` | `cost_breakdown.table_subagent_behavior` |
| Table 26 | App. B.2.4 | Tools that are defined but never called, and their share of cost | `python run_all.py table 26` | `out/table26_unused_tools.tex` | `cost_breakdown.table_unused_tools` |
| Table 27 | App. B.2.5 | Where the extra cost over Pi comes from, by model | `python run_all.py table 27` | `out/table27_extra_cost_over_pi.tex` | `cost_breakdown.table_gap` |
| Table 28 | App. B.2.5 | Output tokens per main-agent turn | `python run_all.py table 28` | `out/table28_output_per_turn.tex` | `cost_breakdown.table_output` |
| Table 29 | App. B.2.6 | When the accumulated context overtakes the prefix in cumulative cost | `python run_all.py table 29` | `out/table29_prefix_context_crossover.tex` | `cost_breakdown.table_crossover` |
| Table 30 | App. B.2.7 | Tool-output exposure by model and harness | `python run_all.py table 30` | `out/table30_tool_output_exposure.tex` | `cost_breakdown.table_exposure` |
| Table 31 | App. B.3.1 | Every Codex component comparison against its own control (partly: see below) | `python run_all.py table 31` | `out/table31_component_comparisons.tex` | `component_studies.table_summary` |
| Table 32 | App. B.3.2 | Change in success rate pooled within each Codex variant and across all seven | `python run_all.py table 32` | `out/table32_pooled_success.tex` | `component_studies.table_pooled_success` |
| Table 33 | App. B.3.4 | TB-Science tasks where Codex with subagents and unmodified Codex differ (partly: see below) | `python run_all.py table 33` | `out/table33_science_subagent_tasks.tex` | `component_studies.table_science_subagent_tasks` |
| Table 34 | App. B.3.7 | Claude Code with Opus 5.5 on 15 TB4 tasks, by compaction threshold | `python run_all.py table 34` | `out/table34_compaction_threshold.tex` | `component_studies.table_compaction_ablation` |
| Table 35 | App. E.1 | How each harness's TB-Science run ends with Opus 5.5 | `python run_all.py table 35` | `out/table35_science_opus55_endings.tex` | `trajectory_analysis.table_outcomes` |
| Table 36 | App. E.3 | Pi's four request-size crashes with Opus 5.5 (partly: see below) | `python run_all.py table 36` | `out/table36_request_size_crashes.tex` | `trajectory_analysis.table_crashes` |
| Table 37 | App. E.6 | How the TB4 runs with Opus 4.8 end (partly: see below) | `python run_all.py table 37` | `out/table37_tb4_opus48_endings.tex` | `trajectory_analysis.table_tb4` |
| Table 38 | App. F | How Codex, Pi and Claude Code implement each harness component | not reproduced: a description of the harnesses; it holds no measured values | | |
| Table 39 | App. G.1 | Settings of each harness in our runs | not reproduced: a description of the harnesses; it holds no measured values | | |
| Table 40 | App. G.1 | Run conditions of each harness on each benchmark | `python run_all.py table 40` | `out/table40_run_conditions.tex` | `dataset.table_run_conditions` |
| Table 41 | App. G.2 | Models and their fixed token prices | `python run_all.py table 41` | `out/table41_model_prices.tex` | `dataset.table_prices` |

Code names a module of `harnesstax_paper/` and the function in it. Each function writes its output and returns its
numbers. Tables are written as LaTeX: the `tabular` without the float and caption. "Partly" means that part of the
figure or table is not reproduced, or differs from the paper; the list at the end says which part.

## Modules

| Module | Part of the paper |
|---|---|
| `harness_comparison.py` | Sections 1, 3, 4 and 5 (RQ1, RQ2) and Appendix B.1: each model in Claude Code, Codex and Pi |
| `comparison_statistics.py` | Appendix B.1: the statistical tests behind that comparison |
| `refusals.py` | Section 7 and Appendix B.1.3: safety refusals |
| `cost_breakdown.py` | Section 6 (RQ3) and Appendix B.2: where the extra cost comes from |
| `trajectory_analysis.py` | Section 7 (RQ4) and Appendix E: how runs end |
| `component_studies.py` | Section 8 (RQ5) and Appendix B.3: one component changed at a time |
| `cursor_cli.py` | Appendix B.1.13: Cursor CLI as a fourth harness |
| `dataset.py` | Appendices A and G: the runs, run conditions and prices |
| `items.py` | The list of figures and tables above |
| `data.py` | Reads the release: runs, run conditions, per-call records, prices and the files in each run's archive |
| `stats.py` | The statistics of Appendix G.3: paired task bootstrap, exact sign-flip tests, Holm correction |
| `style.py` | The figures' look, and numbers rounded as the paper prints them |

Numbers that the text states but no figure or table holds come from functions named after them, such as
`harness_comparison.text_numbers`, `cost_breakdown.text_numbers` or `component_studies.compaction_facts`. Each test
names the sentence or table cell that it checks, by section.

## Data

`python fetch.py` downloads the tables and per-call records of the release (about 100 MB) into `data/`, and
`python fetch.py --traces` also downloads every run's archive. Set `HARNESSTAX_DATA` to use a copy of the release in
another folder.

Several analyses read files inside the run archives (`traces/`): run durations, refusals, subagents, request sizes and
most of Sections 7 and 8. They read the `.tar.zst` archives directly. If you have unpacked every archive into one folder
(`<folder>/<run_key>/...`), set `HARNESSTAX_TRACES=<folder>` and they read from there instead, which is faster. Without
the archives, the figures and tables that need them cannot be built, and their tests are skipped.

Random draws (bootstrap intervals, Monte Carlo tests) come from the seeded streams of the paper's own analysis, so they
reproduce the paper's digits: streams named by `stats.rng_for` for most, and the control studies' own seeds in Section 8
(`component_studies.SEED`). Some stream names read like labels from that analysis. They are names only, kept because a
stream's draws depend on its name.

## What is not reproduced

- **Diagrams and descriptions.** Figures 3, 21 and 22 are diagrams. Tables 38 and 39 describe the harnesses and how we
  set them up. None of them holds measured values.
- **Data that the release does not hold.**
  - Table 23, column "Subagent share of cost": it needs the cost of each subagent's requests from Cursor's usage
    export. The release keeps only each run's total tokens, so the column prints n.a. The same goes for the text's
    "32–57% of total cost" (App. B.1.13).
  - App. B.3.6, the five-part split of the tool-output cap's saving: it needs the control studies' input tokens split
    into tool outputs and other input.
  - Figure 8: the release does not record when a harness wrote its last output, so on SWE-bench Lite the runs of
    Codex and Pi come out 2–12% shorter at the lower percentiles. Three TB4 runs have no duration.
- **Readings of trajectories.** Some results come from reading runs, partly with an LLM's help. The code rebuilds the
  counts that these readings start from, not the readings: the last column of Table 33, the case studies of Section 7,
  the inspected trajectories of App. E (E.1, the informed stops of E.2, the subagent prompts of E.5, the task lists
  and edits of E.6), and the task domains of App. B.1.3 (such as "42 of the 78 runs with a refusal occur on eight
  security tasks").
- **Values that differ from the paper.** Except for the last one, their tests are marked `xfail`.
  - Table 36, row duan-thesis, compaction at 167K: the paper estimated it from 40 evenly spaced calls of the run, where
    compaction fires late. Using every call gives 13.81 MB, where the paper prints 14.98.
  - Table 37's Codex row, and App. E.6's model calls of Pi against Codex with Opus 4.8 (0.43×, fewer on 50 of 53
    tasks): both count the Codex run on live-database-cutover, which the release withholds (only its row is
    published). Without it, the row reads 55, 30.9% and 1.30 h, and the calls 0.44×, fewer on 49 of 52 tasks.
  - Section 7 and App. E.5 count 21 TB-Science runs (12 with Sol, 9 with Luna) in which Claude Code's subagents fetch
    benchmark material. The release flags 13 of them. All 7 passes are among the 13, so every success rate matches.
  - App. D.5, the upper end of the cost interval between Codex's two access routes with GPT-5.6 Luna: the paper prints
    +29%, and the release gives +29.8%.
  - Table 31 prints two interval ends as 0 where the code prints 0.0 (the same table prints 0.0 elsewhere).
- **Numbers that only the text states, and that no function here computes.** The power and false-alarm rates of the
  simulations in App. G.3 and its mixed-model check; the subagent counts of App. B.3.4 (such as 4,842 attempts and
  2,736 subagents); the context sizes after compaction in App. D.7; the 117 answers of the check in App. D.3; Claude
  Code's deferred tools on TB2 and the tokenizer ratios of App. B.2; and the fix-code-vulnerability counts of
  App. B.1.2.

## Citation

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

The code is under the [Apache 2.0 license](../LICENSE). The released runs are under CC BY 4.0.
