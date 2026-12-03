# Shared resources for sports and game analytics

**Group A4 draft for review**

| Resource | What it offers and how to use it |
|---|---|
| [Lichess Open Database](https://database.lichess.org/) | Monthly rated-game PGNs and related exports. Lichess releases exports under CC0. Check whether clock or evaluation annotations exist before reasoning about their coverage. |
| [Stockfish](https://stockfishchess.org/) | Engine used for the chess analysis. Record version, search limits, score perspective, and score transformations. The [engine source](https://github.com/official-stockfish/Stockfish) documents its software license. |
| [McIlroy-Young et al., Maia](https://arxiv.org/abs/2006.01855) | Research on predicting human moves. It helps distinguish a model of human choices from an engine’s evaluation of a position. |
| [nflreadr draft-picks documentation](https://nflreadr.nflverse.com/reference/load_draft_picks.html) | Draft records sourced from Pro Football Reference. Useful for building a sampling frame. The package license and terms for the underlying data are separate. See Jack’s essay for his reuse choices. |
| [WalterFootball](https://walterfootball.com/) | One editorial source for publicly readable scouting reports. Jack records report links and hand-written codes. Readable reports are still subject to copyright. |
| [EA Sports FC ratings](https://www.ea.com/games/ea-sports-fc/ratings) | Publisher-assigned game ratings. Useful as a record of how a commercial game models players. Record the rating version and consult source terms before redistribution. |
| [Fantasy Premier League historical datasets](https://github.com/vaastav/Fantasy-Premier-League) | Historical game data used in Gavin’s comparison. Pin the snapshot and consult his source documentation for provenance and reuse. Tracking a per-90 rate requires minutes as well as event counts. |
| [Transfermarkt](https://www.transfermarkt.com/) | Estimated player market values. Use the recorded date and treat estimates as estimates. See Kingsley’s documentation for the specific collection used and confirm the upstream terms before redistribution. |
| [Ensmenger, history of computer chess](https://doi.org/10.1177/0306312711424596) | Explains why chess became an experimental setting for AI research. Provides context for reading an engine score as a particular representation of performance. |
