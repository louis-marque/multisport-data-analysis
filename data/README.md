# Data

The original datasets were supplied for the ENSAI course. Their redistribution terms have not been verified, so none of the original CSV records is included in this portfolio copy.

The original program expects these directories and their corresponding CSVs:

- `badminton/`
- `basketball/`
- `chess/`
- `counter_strike_2/`
- `football_champions_league/`
- `football_european_leagues/`
- `league_of_legends/`
- `starcraft_2/`
- `tennis/`
- `volleyball/`

Place authorised original files in the matching directories, unchanged. The exact filenames and column definitions are in [the mapping configurations](../src/loader/Mappings/). The original loaders use relative paths from `src/`; the application's entry point handles this automatically.

For a minimal example without course data, run `python examples/install_chess_demo.py` from the repository root. This copies entirely fictional records into `data/chess/` and refuses to overwrite an existing chess dataset. Then run `python main.py` and select Chess. The remaining choices require their original files.
