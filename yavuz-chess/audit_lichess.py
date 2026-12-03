"""Audit the first 200 games in the October 2026 Lichess rated-standard export."""

import argparse
import csv
import io
from pathlib import Path
import re
from urllib.request import Request, urlopen

import chess.pgn
import zstandard

SOURCE = "https://database.lichess.org/standard/lichess_db_standard_rated_2026-10.pgn.zst"
PREFIX_BYTES = 1_048_576
GAME_COUNT = 200
DIRECTIVE = re.compile(r"\[%[^\]]+\]")


def source_prefix(local_path):
    if local_path is not None:
        with local_path.open("rb") as source:
            return source.read(PREFIX_BYTES)
    request = Request(SOURCE, headers={"Range": f"bytes=0-{PREFIX_BYTES - 1}"})
    with urlopen(request, timeout=45) as response:
        return response.read(PREFIX_BYTES)


def summarize_game(game, sample_index):
    nodes = list(game.mainline())
    comments = [game.comment, *(node.comment for node in nodes)]
    headers = game.headers
    return {
        "sample_index": sample_index,
        "utc_date": headers.get("UTCDate", ""),
        "event": headers.get("Event", ""),
        "time_control": headers.get("TimeControl", ""),
        "result": headers.get("Result", ""),
        "termination": headers.get("Termination", ""),
        "opening_eco": headers.get("ECO", ""),
        "both_ratings_present": all(headers.get(tag, "").isdigit() for tag in ("WhiteElo", "BlackElo")),
        "half_moves": len(nodes),
        "half_moves_with_clock": sum(node.clock() is not None for node in nodes),
        "half_moves_with_evaluation": sum(node.eval() is not None for node in nodes),
        "comments_with_plain_text": sum(bool(DIRECTIVE.sub("", comment).strip()) for comment in comments),
    }


def audit(local_path=None):
    compressed = io.BytesIO(source_prefix(local_path))
    decompressor = zstandard.ZstdDecompressor()
    rows = []
    with decompressor.stream_reader(compressed) as reader:
        with io.TextIOWrapper(reader, encoding="utf-8") as games:
            for sample_index in range(1, GAME_COUNT + 1):
                game = chess.pgn.read_game(games)
                if game is None or game.errors:
                    raise ValueError(f"Expected a complete and valid PGN at game {sample_index}")
                rows.append(summarize_game(game, sample_index))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-prefix", type=Path, help="Optional local copy of the compressed source prefix")
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("lichess_audit.csv"))
    args = parser.parse_args()
    rows = audit(args.source_prefix)
    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
