# Collective principles for sports and game analytics

**Group:** A4

**Status:** Draft for group review

**Repository:** [A4 shared project](https://github.com/CultureAsData-UIUC/is310-fall-2026-group-a4)

## Purpose and scope

These principles concern comparative work with organized sports and competitive games. They address source metrics such as engine evaluations, video-game ratings, drafted-player records, scouting descriptions, and estimated values. They are intended for researchers making or reusing small datasets alongside larger archives.

## How these principles were developed

The draft draws on the group proposal and the evidence already in the repository. The examples highlight different problems with measurement. The group should confirm the wording and add perspectives or disagreements before approving it.

## Define the question a metric answers

A metric has a producer, a purpose, a unit, and a time window. A 200-centipawn loss in Yavuz’s workflow describes a change in the engine’s evaluation, and the player’s response can identify a different turning point. In Kingsley’s work, a Transfermarkt estimate describes an estimated value at a recorded date. Keep salary, actual fee, and estimated market value separately defined. Record the metric’s source, date, scope, and settings next to its field definition.

## Record why a comparison is possible

A shared person or game identifier is the start of a comparison. Gavin’s study compares player ratings with one league season and uses a minimum minutes threshold. Playing time and position still affect how a per-90 rate should be read. Keep the join key, time scope, eligibility rule, and unmatched cases visible. Publish a small crosswalk and explain the rationale for important sample exclusions.

## Distinguish unavailable evidence from a measured zero

Jack’s scouting sample keeps records with no located report. Yavuz’s chess dataset retains games without a player review. In both cases, treating the missing field as “none” would change the apparent pattern. Use a separate flag or status where absence can have multiple meanings. Report the number of eligible records and the number actually observed before comparing groups.

## Keep human judgments and proxies traceable

A compact field can hide its coding rule. Jack found that his tone field mixed the amount of text with whether the report was favorable. The essay documents that conflict and excludes the field from its findings. For human-coded fields, keep the decision rule and an example, record uncertain cases, and review whether the field actually tracks the concept named in the schema. Retain evidence or derived summaries in a form appropriate to the source’s reuse conditions.

## Keep Engine Evaluations and Player Judgments in Separate Fields

An engine’s worst move and a player’s turning point answer different questions, so a dataset should not merge them into one “key moment” column. In [Yavuz’s Re1 game](https://lichess.org/jNNTQbfX), Stockfish identified his tenth move, Re1, as his costliest mistake, a drop of 346 centipawns. Yavuz agreed that the move was costly but picked his opponent’s later g6?? as the turning point. A single field would have kept only one of those answers, or made the agreement look like a contradiction. Record the engine’s worst move, the evaluation drop, the player’s turning point, and the review conditions as separate fields, with the engine settings documented beside them. The review conditions matter because Yavuz reviewed seven games after seeing the engine results. His judgments were anchored by the engine, so the sample cannot establish how often independent player judgments would differ from the engine.

## Distinguish Estimated Market Value from Sporting Performance

Estimated market value and sporting performance represent different aspects of a player's career. In Kingsley’s project, Ballon d’Or rankings represent recognition of sporting achievement, while estimated market values reflect economic assessments influenced by factors such as age, position, and perceived future potential. These measurements should not be treated as interchangeable. Researchers should document when each measurement was recorded, distinguish estimated values from actual transfer fees, and acknowledge the limitations of comparing measurements produced for different purposes. Statistical relationships between these variables should not be interpreted as proof of causation. Keeping these distinctions visible helps prevent economic measurements from being mistaken for objective assessments of sporting ability.

## Shared resources and contributions
Yavuz Abasiyanik contributed the chess analysis and drafted the principle on keeping engine evaluations and player judgments in separate fields. See the [curated sources](shared-resources.md) and the [dated work log](../group-work-log.md). The findings cited here come from the individual project documents. The group should confirm contributors, discussion outcomes, and revisions before publication.

Kingsley Osei-Tutu contributed the Ballon d’Or market value analysis and developed the principle on distinguishing estimated market value from sporting performance, drawing on his custom dataset and FIFA 21 dataset audit.
