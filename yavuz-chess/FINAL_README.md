# Which Move Mattered?

The [data essay](data-essay.qmd) compares Yavuz’s personal chess dataset with a field-coverage audit of Lichess’s public archive. The [Milestone 2 README](README.md) records the original workflow. Its description of the final column values was provisional. Use the actual CSV and definitions below when analyzing the data.

| File | Purpose |
|---|---|
| `chess_dataset.csv` | The selected 50 games. Seven have answers to both the turning-point and agreement questions. |
| `analyze_games.py` | Original Stockfish analysis for the personal export. It creates an intermediate analysis table. |
| `audit_lichess.py` | Parses the first 200 complete games of the October 2026 monthly rated standard export. |
| `lichess_audit.csv` | Derived coverage table with one row per archive game in file order. |
| `chess_data_analysis.ipynb` | Checks both CSVs, summarizes annotation coverage, compares cases, and produces the audit figure. |
| `lichess_coverage.png` | Chart used in the data essay. |

## Reproduce the final analysis

From the group repository root, install the dependencies and open the notebook. The checked-in CSVs are enough to run the notebook offline.

```bash
python3 -m pip install pandas matplotlib jupyterlab python-chess zstandard
python3 -m jupyterlab yavuz-chess/chess_data_analysis.ipynb
```

Choose **Run → Run All Cells**. JupyterLab can detect the data files when opened from the repository root or from the notebook folder.

To rebuild the audit, run the command below. It requests only the first 1 MiB of the compressed Lichess export. Use `--source-prefix path/to/prefix.zst` to supply a local copy of that compressed prefix.

```bash
python3 yavuz-chess/audit_lichess.py
```

The original engine step requires Stockfish 17 and the account PGN export. That PGN is unavailable in this repository. The checked-in custom CSV is the analysis input. The legacy script processes the eligible games with a timed search. The sampling rules are documented in the essay, and the player added the annotations manually. A fresh run of the legacy script neither recreates the exact selected and annotated CSV nor guarantees identical centipawn values across machines.

## Fields

| Custom field or field family | Meaning |
|---|---|
| `game_id`, `url`, `date`, `era` | Lichess identifiers, UTC-derived date, and the project’s three year cohorts. |
| `event`, `time_control`, `speed`, `termination` | Exported context and the project’s derived speed group. `time_control` is base seconds plus increment, with no per-move clock reading in this export. |
| `my_color`, `my_elo`, `opp_elo`, `my_result` | Game metadata from the player’s perspective. |
| `custom_start_position`, `included`, `exclude_reason` | Intermediate audit flags retained in the selected table. Only selected included games appear here. |
| `my_moves`, `acpl`, `blunders`, `mistakes`, `worst_loss_cp` | Move count and engine metrics for the author’s moves using the settings in the original script. |
| `worst_move_no`, `worst_move`, `engine_best_there`, `eval_before_cp`, `eval_after_cp` | The author’s largest evaluated loss, its full-move number, the engine’s suggested move, and before/after evaluations in centipawns from the author’s perspective. |
| `annotation_mode` | Intended review mode by cohort. A populated value alone does not establish that a review is complete. |
| `critical_moment_i_see`, `agree_with_engine` | Original turning-point and agreement responses. Turning points include move notation and free text. Blank means no response. The notebook groups “yes” and “agreed” together and maps “somewhat” to partial agreement. |
| `cause_i_assign`, `how_it_felt`, `understood_position`, `confidence`, `notes` | Player-entered interpretation. Preserve the original strings and use blanks as missing data. |

The audit includes a one-based `sample_index`, selected PGN game headers, whether both ratings are numeric, the number of half-moves, counts with parsed clock and engine-evaluation directives, and a count of comments with text left after stripping bracketed directives. Each half-move is one action by either player. The sample is in file order and includes games from one UTC date, so the results describe coverage in that slice.

## Provenance and reuse

Lichess publishes the monthly exports under CC0. The audit table contains derived counts and excludes raw move comments and user handles. The repository does not state a separate license for Yavuz’s custom annotation text or project code. Ask the author about reuse of those materials. See [AI use notes](ai-chat-log.md) for details on how the final analysis was prepared.
