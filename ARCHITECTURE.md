# boardgame-harmonies -- Architecture

**Status: Working document. Architecture review in progress. Not yet an implementation specification.**

This document describes the existing architecture, the agreed target architecture, and the remaining work of an architecture and design review.

It is intended to be self-contained. A new LLM session should be able to continue the review using this document and the current project filesdump, without access to the conversation in which this document originated.

## 1. How to use this document

There are three kinds of information in this document:

- **Agreed target:** The intended architecture or behavior, agreed with the project owner during the review.
- **Review finding:** An observation about the current implementation. A finding is not necessarily a request for a change.
- **Open question:** A subject that needs further discussion before an implementation decision can be made.

This is not a decision log. Its purpose is to describe the architecture and the work still needed to complete its specification.

The review has covered:

- Overall architecture and dependencies.
- The domain model and its representation in Python.
- The Snapshot contract.
- The Game Language and its parser.
- The representation and execution of Steps.
- The basic phases of a game.

The review is not complete. Section 17 describes the remaining work.

**The immediate next session is a continuation of the architecture review, not an implementation session.** The intended deliverable of that session is a completed architecture document that can subsequently be used by another session to implement the refactoring.

The collaboration rules in `CRITICAL_RULES.md` and `LLM_INSTRUCTIONS.md` apply throughout.

This review is deliberately separate from the Current Session Pointer in `GOALS.md`. It does not replace or abandon the existing roadmap.

## 2. Purpose

boardgame-harmonies is a companion for learning to play the physical board game Harmonies.

The project owner and his wife are relatively new to board games. They own several interesting games but find it difficult to get far enough into them to enjoy the strategic possibilities. The project is intended to lower that barrier.

The objective is not to recreate Harmonies as a digital board game.

The objective is to build a **tutor**.

The players sit at the actual game table. An LLM participates in the conversation, helping both players understand their options, discuss alternatives and gradually develop their own understanding of the game.

The Python application provides the LLM with a reliable representation of the game and, eventually, tools for analyzing it.

### 2.1 Division of responsibilities

| Participant | Responsibility |
|---|---|
| Players | Play the physical game, express their intentions, make decisions |
| LLM | Interpret natural language, translate intentions into the Game Language, discuss alternatives, explain consequences |
| Python | Represent the game, enforce rules, execute Steps, produce drawings and calculate results |
| Future analysis tools | Answer specific questions about positions and possible continuations |

The LLM should not have to maintain an exact mental representation of the entire game, calculate every possible placement or perform complex geometric reasoning unaided.

Conversely, Python should not attempt to interpret natural language or replace the conversation with the players.

### 2.2 The intended tutoring situation

The LLM has access to a sandbox containing the Python application and the current Game.

The players communicate changes to the physical game table through natural language or the Game Language. The LLM keeps the digital representation synchronized with the physical game.

A typical interaction might be:

> I would like to take the duck and use the brown and red tokens to build a building, with the blue token next to it.

The tutor translates the intention into the Game Language and shows the translation to both players:

```text
waehle Ente
nimm 2: braun A1, rot A1, blau B2
```

The same Lines are submitted to Python. The tutor uses the resulting Snapshot to continue the discussion.

If the player already supplies a Line in the Game Language, the tutor can submit it directly.

The Game Language is deliberately readable by a person who has no knowledge of the Python application. The tutor's visible translations allow both players to learn the notation naturally.

The players should not have to upload a new photograph after every move. Photographs are useful for initial capture, occasional comparison and the capture of independent positions.

### 2.3 Learning during a Turn

Tutoring is not restricted to the beginning of a Turn.

A particularly important use case is:

1. Take a Token Set.
2. Place one Token whose placement is immediately attractive.
3. Place an Animal Cube.
4. Pause and discuss the possibilities for the remaining Tokens.
5. Examine several alternatives.
6. Decide together and complete the Turn.

The architecture must support this incremental style of learning. Requiring the players to formulate an entire Turn before the tutor can analyze it would defeat an important purpose of the project.

### 2.4 Future analysis tools

The longer-term vision is that an LLM, potentially a local one, can request targeted analyses from Python and interpret the results in accessible language.

Examples include:

- Which Active Cards can be advanced with a particular Token Set?
- Which Animal Cubes could be placed immediately?
- What are the consequences of alternative placements?
- How would a particular placement affect landscape scoring?
- Which opportunities would remain for the other player?

These are examples of possible future capabilities, not a specification for an analysis engine.

Develop analysis tools in response to actual questions encountered while playing. Do not design a general-purpose analysis framework in anticipation of requirements that have not yet arisen.

## 3. Design principles

### 3.1 Physical correspondence

**Agreed target.**

The application represents the physical game table from the players' perspective, not merely the minimum information required to calculate legal moves.

The players must be able to recognize their physical game in the digital representation without unnecessary mental translation.

This applies to the data model, the Game Language and the drawings.

- Physically distinguishable positions remain distinguishable in the model.
- Empty positions remain present where the physical arrangement has permanent positions.
- Objects do not change position in the representation without a corresponding physical action.
- Meaningful ordering is preserved.
- The arrangement of the drawing follows the physical arrangement of the game.
- The Game Language reflects the way the players handle the physical game material.

Physical correspondence does not require photorealism. A simple drawing with stable and unambiguous references to physical positions is sufficient.

A difference between the physical and digital arrangement should have a concrete benefit that justifies the additional effort required from the players.

### 3.2 One name, one thing

A term has one meaning throughout the code, tests, documentation and discussion. A concept has one name.

Avoid introducing synonyms merely because they sound natural in a particular context.

Names should describe the thing itself, not its incidental relationship to another component.

Where the proposed terminology differs from existing names, the migration must be deliberate and coordinated.

### 3.3 Explicit domain model

The central concepts of the game should be visible in Python's type system.

The primary consumers of this information are:

- The project owner, who wants to understand and navigate the implementation.
- LLMs working on the implementation, which should be able to understand the domain model without reconstructing it from scattered dictionary accesses.

The objective is comprehensibility, not performance.

### 3.4 Pragmatic immutability

A Snapshot supplied to an operation must remain unchanged.

Technical enforcement of deep immutability is not a requirement. A private working copy that is modified imperatively is an acceptable implementation.

Do not introduce persistent data structure libraries, elaborate copying infrastructure or other machinery without a concrete need.

### 3.5 Keep behavior separate from representation

The Snapshot describes a situation. It does not implement the rules of the game, execute Steps, search for habitats, draw itself or provide strategic recommendations.

Simple descriptive and derived properties are appropriate.

Game behavior belongs in functions or components that operate on the domain model.

### 3.6 Scope and complexity

This is a single-user learning project.

- Prefer understandable code over architectural sophistication.
- Do not optimize for hypothetical performance problems.
- Do not introduce frameworks or structural layers without a demonstrated need.
- Preserve working behavior unless a change is explicitly agreed.
- Prefer incremental, testable changes with clear rollback points.

## 4. Terminology

**Agreed target, except where explicitly marked otherwise.**

The following terms describe the software's domain model. The existing `GLOSSARY.md` remains the source of the broader German and English terminology of the physical game. Both documents must remain consistent.

### 4.1 Central concepts

| German | English | Meaning |
|---|---|---|
| Spieldefinition | Game Definition | The fixed knowledge about the game, including the material, board geometry, card definitions and rules |
| Spielstand | Snapshot | A complete, valid representation of a particular game situation |
| Ausgangsspielstand | Initial Snapshot | The Snapshot from which a Game begins |
| Partie | Game | An Initial Snapshot and the recorded sequence of interpreted Steps |
| Spielzug | Turn | The period in which one player performs the actions of a Turn |
| Spielschritt | Step | A single domain operation, such as placing a Token |
| Spielsprache | Game Language (DSL) | The human-readable language used to express Steps |
| Eingabezeile | Line | A single input unit in the Game Language, potentially containing several Steps |
| Wort | Word | An individual word of the Game Language |
| Phase | Phase | The current stage of game execution, such as setup, turn or refill |
| Spieler | Player | A person participating in the physical game |
| Spielerbereich | Player Area | The material and personal board belonging to one player |
| Serialisierung | Serialization | Conversion of a data object into a representation suitable for storage or transfer |

A Player and a Player Area are not the same concept.

A Turn and a Step are not the same concept.

A Turn extends across multiple Snapshots. A Snapshot represents a particular moment, whether inside or outside a Turn.

A Line and a Step are not the same concept. One Line may express several Steps.

A Game and its textual description in the Game Language are not the same concept.

### 4.2 Game material

| German | English | Meaning |
|---|---|---|
| Spielstein | Token | A physical colored game piece |
| Dreierset | Token Set | Three Tokens available together on the Central Board |
| Gemeinsamer Spielplan | Central Board | The five positions from which Token Sets are taken |
| Persönlicher Spielplan | Personal Board | A player's hexagonal playing surface |
| Feld | Cell | A single hexagon of the Personal Board |
| Stapel | Stack | The Tokens on a Cell, ordered from bottom to top |
| Tierkarte | Animal Card | An Animal Card definition or the corresponding physical card, according to context |
| Tierkarte in Arbeit | Active Card | An Animal Card in the player's active area, with its remaining Animal Cubes |
| Abgeschlossene Tierkarte | Completed Card | An Animal Card transferred to the pile of completed cards |
| Tierwürfel | Animal Cube | A cube placed on an Animal Card or on the Personal Board |
| Lebensraum | Habitat | The pattern required for placing an Animal Cube |
| Ausrichtung | Orientation | A rotated representation of a Habitat |
| Auslage | Card Display | The five positions for Animal Cards available to the players |
| Beutel | Pouch | The source of Tokens not currently on the table |
| Nachziehstapel | Draw Pile | The source of Animal Cards not currently on the table |
| Auf der Hand | Hand | Tokens taken by the active player but not yet placed |
| Naturgeist | Nature's Spirit Card | A card used in the Nature's Spirit variant |

Use `Token` for a physical Token. Use `Word`, rather than `Token`, for the lexical components of the Game Language.

Use `Stack` for Tokens on a Cell. Refer to the physical collection of Completed Cards as the pile of Completed Cards.

The existing glossary contains additional terminology, including terms still awaiting confirmation against the physical rulebook.

### 4.3 Operations

| Type | German | English | Meaning |
|---|---|---|---|
| `Pull` | `nimm` | `pull` | Take a Token Set |
| `Place` | `lege` | `place` | Place a Token from the Hand |
| `Select` | `wähle` | `select` | Take an Animal Card |
| `PlaceCube` | `würfel` | `cube` | Place an Animal Cube |
| `End` | `ende` | `end` | End the current Turn |
| `NewTokens` | `neu` | `new` | Supply three new Tokens |
| `NewCard` | `neu` | `new` | Supply an Animal Card |

`Undo` is an operation on the recorded input, not a Step in the physical game.

## 5. The Snapshot

**Agreed target. This is the central contract of the architecture.**

A Snapshot is a complete and valid description of the game table at a particular moment, independent of how that situation came into existence.

The intuitive definition is:

> The physical game table as we leave it, with all the information needed to continue playing.

The Snapshot is a first-class domain object. It can exist independently of a Game.

### 5.1 Origin independence

A Snapshot may originate from:

- A manually written TOML description.
- A photograph interpreted by a person or an LLM, supplemented by information from the players.
- Replay of a recorded Game.
- Application of a Step to another Snapshot.
- An intentionally constructed learning exercise.
- A hypothetical continuation being investigated by the tutor.

The origin does not affect the operations available on the resulting Snapshot.

The same drawing, rule checking, habitat recognition, scoring and analysis capabilities must be available regardless of origin.

This is analogous to the distinction in chess between a position description and a recorded game. A position can be studied without reconstructing the game that produced it.

### 5.2 One internal Snapshot contract

There must be exactly one internal concept of a Snapshot.

Do not maintain separate, incompatible types for:

- A position that can be drawn.
- A position that can be played.
- A position that can be analyzed.
- An intermediate position within a Turn.

An external representation may omit information that can be supplied unambiguously by an explicitly agreed convention. This convenience must not weaken the internal contract.

For example, an externally supplied position explicitly understood to be at the beginning of a Turn can omit an empty Hand and the corresponding Phase.

A photograph may require supplementary information from a player about the current Phase or actions already performed.

### 5.3 Validity, completeness and completion

These are different concepts.

| Property | Meaning |
|---|---|
| Valid | No invariant applicable to the current Phase is violated |
| Complete | All information required to continue and analyze the game is available |
| At a Turn boundary | The previous Turn and its refill are complete, and the next player is about to begin |

A Snapshot can be valid and complete without being at a Turn boundary.

Consider the following sequence:

| Situation | Valid | Complete | At a Turn boundary |
|---|---|---|---|
| Beginning of a Turn | Yes | Yes | Yes |
| Token Set taken | Yes | Yes | No |
| One Token placed | Yes | Yes | No |
| Animal Cube placed | Yes | Yes | No |
| Remaining Tokens placed | Yes | Yes | No |
| Turn ended, refill pending | Yes | Yes | No |
| Refill complete, next player ready | Yes | Yes | Yes |

An unfinished Turn is not an invalid game situation.

A player with two Tokens remaining in the Hand cannot end the Turn, but the current Snapshot is valid. It is the proposed `End` Step that is invalid.

The distinction is already reflected in examples in `tests/examples.txt`.

### 5.4 Natural interruption points

The beginning of a Turn is a natural place for the human players to interrupt a physical game for an extended period.

The players would probably prefer to undo a partially played Turn before such an interruption.

This preference does not restrict the existence of intermediate Snapshots. Intermediate positions are essential to the tutoring experience.

The ability to represent, analyze and reconstruct a Snapshot is separate from the decision to save it as an independent long-term document.

### 5.5 Contents

The agreed conceptual structure is:

```text
Snapshot
    side
    phase
    active_player
    hand
    central_board
    card_display
    players
```

The exact Python annotations and the representation of individual collections remain implementation details.

`phase` and `hand` belong directly to the Snapshot. There is no current requirement for a separate `Turn` dataclass.

The existing `pulled` and `selected` flags are candidates for derived properties. See section 8.

The Snapshot must not contain an inaccessible second source of truth for the progress of the game.

### 5.6 Immutability and value semantics

A Snapshot is treated as a value.

Applying a Step or Line must leave the supplied Snapshot unchanged and produce a new Snapshot on success.

Two Snapshots with the same relevant contents represent the same game situation, independent of their origin or creation time.

Relevant contents include physically meaningful positions and ordering, not just information required for scoring.

Strict technical enforcement of deep immutability is not required. The existing working-copy approach in `apply_line()` is a suitable starting point.

The Snapshot is not responsible for executing Steps.

### 5.7 Validity without history

An independent Snapshot cannot necessarily establish whether every earlier action was legal.

For example, a Habitat that existed when an Animal Cube was placed may subsequently have changed. The physical position may no longer contain enough information to reproduce the earlier situation.

Distinguish between:

- Invariants that can be checked using the current Snapshot.
- Preconditions that must be checked at the time a Step is executed.
- Historical facts that can only be established by replaying a recorded Game.

The Snapshot contract guarantees validity with respect to the applicable conditions that can be established without requiring unavailable history.

It does not claim to prove historical reachability in every possible case.

### 5.8 A Snapshot is not omniscient

The Snapshot represents the game from the players' perspective.

It does not contain future random outcomes or hidden information that the players cannot know.

| Information | Representation |
|---|---|
| Tokens currently on the table | Stored |
| Tokens in the Hand | Stored |
| Remaining Tokens in the Pouch | Derived from the fixed inventory and the Tokens outside the Pouch |
| Animal Cards currently on the table | Stored |
| Animal Cards remaining in the Draw Pile | Derived where the complete inventory and the game rules permit it |
| Order of the Draw Pile | Unknown, not stored |
| Next Tokens to be drawn | Unknown, not stored |

A Snapshot does not need to reproduce the physical ordering of hidden material.

Actual draws become known through Steps such as `NewTokens` and `NewCard`.

### 5.9 A Snapshot is not a history

The Snapshot does not record how it came into existence.

For example, it need not record which particular Animal Card supplied an Animal Cube now standing on a Cell.

The current design stores:

- The locations of Animal Cubes on the Personal Board.
- The remaining Animal Cubes on Active Cards.
- The Completed Cards.

This is sufficient for the currently implemented game operations.

When information about an earlier placement is needed during a recorded Game, it can be reconstructed from the Steps available since its Initial Snapshot.

An independently captured position may not contain that information. This is not a defect.

There is an important exception to the apparent distinction between current information and historical information: the order of physical objects may itself convey information about past actions.

For example, the order of the pile of Completed Cards is a currently observable property of the physical table. It must be preserved even though it also gives the players information about the order of completion.

## 6. The Game

### 6.1 Definition

**Agreed target.**

A Game consists conceptually of:

- Exactly one valid Initial Snapshot.
- An ordered sequence of zero or more interpreted Steps.

```mermaid
flowchart LR
    subgraph GAME["Game"]
        INITIAL["Initial Snapshot"]
        STEPS["Recorded Steps"]
    end

    INITIAL --> REPLAY["Replay"]
    STEPS --> REPLAY
    REPLAY --> SNAPSHOT["Snapshot at a particular point"]
```

The recorded Steps may require additional grouping information to preserve Line-level Undo semantics. This is an open question.

The current Snapshot is derivable from the Initial Snapshot and the recorded Steps. It need not be stored redundantly.

Any valid Snapshot can be used as the Initial Snapshot.

| Use case | Initial Snapshot | Subsequent Steps |
|---|---|---|
| Complete Game | Empty table before setup | Setup and all subsequent Steps |
| Start recording in the middle of a physical Game | Captured position | Steps after capture |
| Learning exercise | Selected or constructed position | Initially none |
| Analysis of a continuation | Existing Snapshot | Investigated alternatives |

The empty table has no privileged architectural role. It is simply one possible Initial Snapshot.

### 6.2 Game, Steps and Game Language

Do not conflate the Game with the textual representation of its Steps.

The Game Language is a way to express and supply Steps. A sequence of Lines in the Game Language helps instantiate a Game.

The Game is the resulting domain object, independent of the particular spelling or language in which the Steps were originally expressed.

For example, the following Lines describe the same Steps:

```text
nimm 3: grün A1, grün B2, blau C3
pull 3: green A1, green B2, blue C3
```

### 6.3 Replay

Replay reconstructs a Snapshot by starting from the Initial Snapshot and applying the recorded Steps in order.

Replay is intentionally deterministic. It must not repeat random draws.

A recorded `NewTokens` Step contains the actual colors drawn. A recorded `NewCard` Step contains the actual card drawn.

The physical player, a future random generator or a deliberately constructed exercise can supply those results. The domain operation validates and applies them in the same way.

### 6.4 Persistence and transfer

**Agreed direction, detailed format still open.**

JSON is the intended machine-readable storage and transfer representation of a Game.

The same serialized Game should be suitable for:

- Saving and resuming a physical Game.
- Transfer between LLM sessions.
- Transfer to another LLM or sandbox.
- Retrospective analysis.
- Reconstructing positions encountered during the Game.
- Future generation of a commented Replay.

The Game Language remains available as a human-readable notation and as a representation of Steps.

The existence of JSON does not imply that the Game Language should disappear.

Do not design a second complete internal data model merely to mirror the serialized format.

## 7. Physical organization of the game material

### 7.1 Central Board

**Agreed target.**

The Central Board has five permanent positions for Token Sets.

Number them clockwise, beginning with the first position clockwise after the tip of the Central Board.

The reference image supplied by the project owner shows position 1 as the empty position immediately clockwise from the tip, marked with a white arrow.

Removing a Token Set empties the corresponding position. It does not renumber or move any of the other positions.

The current `central_board` representation already supports this behavior.

A linear representation in the drawing is acceptable if the association with the numbered physical positions remains unambiguous.

### 7.2 Card Display

**Agreed target.**

The Card Display has five fixed physical positions.

When an Animal Card is selected:

- Its position becomes empty.
- The remaining cards retain their positions.
- The replacement Animal Card is placed in the empty position.

Example:

```text
Before selection:

1              2          3          4          5
Wildschwein    Ente       Lama       Adler      Kaninchen

After selecting Ente:

1              2          3          4          5
Wildschwein    empty      Lama       Adler      Kaninchen

After drawing Koala:

1              2          3          4          5
Wildschwein    Koala      Lama       Adler      Kaninchen
```

The positions of the displayed cards do not encode the order in which the cards were drawn.

This arrangement is a convention of the physical tutoring experience, not necessarily a requirement imposed by the official game rules.

**Review finding:** The existing implementation removes the selected card from a list and appends the replacement. This causes other cards to move and does not preserve the empty position.

The data model, the associated game operations and the drawing must be considered together when addressing this discrepancy.

### 7.3 Active Cards

**Agreed target.**

Active Cards form an ordered sequence above the Personal Board.

- A newly selected Animal Card is added at the right.
- When an Active Card is completed, it leaves the sequence.
- The remaining cards close the gap while preserving their relative order.
- At most four cards may be active simultaneously under the current rules.

This arrangement preserves the relative order in which the remaining Active Cards were selected.

It is a working convention based on the physical arrangement shown in the rulebook and the project owner's preferred way of playing. It can be revisited after practical experience.

The existing list representation is appropriate.

### 7.4 Completed Cards

**Agreed target.**

Completed Cards form a physically separate pile to the right of the Personal Board.

The pile preserves completion order. A newly completed card is placed on top.

The player must be able to inspect the pile.

Do not replace Active Cards and Completed Cards with a single unordered collection and a computed status.

The following are distinct domain facts:

- A card has no Animal Cubes remaining.
- The card has been moved to the pile of Completed Cards.

The first fact establishes the condition for the second action.

The current implementation performs the transfer automatically when the last Animal Cube is placed. No separate Game Language command is currently required.

The physical separation and the ordering of these collections help the players remember the course of the Game.

### 7.5 Personal Board

Preserve the existing Cell naming and coordinate system.

A Cell is a column and a height, for example `C5`.

Stacks contain Tokens ordered from bottom to top.

A concrete Stack and a Stack requirement in a Habitat definition are not quite the same concept. The latter can express alternative acceptable colors.

The final type names for these related but different concepts should respect the project's naming conventions.

## 8. Target Python domain model

### 8.1 Central definition

**Agreed target.**

Introduce a central `model.py` containing the principal domain types and appropriate type aliases.

The purpose of this module is to give a human developer or an LLM a single, useful entry point into the structure of the game.

A reader should be able to understand the main entities and their relationships before reading the implementation of individual operations.

### 8.2 Dataclasses

Use Python `dataclass` definitions for the principal structured domain objects.

The following inventory has been agreed at the conceptual level.

| Type | Responsibility |
|---|---|
| `Game` | Initial Snapshot and recorded Steps |
| `Snapshot` | Complete current game situation |
| `PlayerArea` | Personal Board, Animal Cubes, Active Cards and Completed Cards |
| `ActiveCard` | Animal Card reference and remaining Animal Cubes |
| `AnimalCard` | Fixed definition of an Animal Card |
| `SpiritCard` | Fixed definition of a Nature's Spirit Card |
| `HabitatEntry` | A single Cell requirement in a Habitat definition |

The existing seven Step dataclasses and their union type `Step` also belong in `model.py`.

No separate `Turn` dataclass is currently required. `Turn` remains an important domain term, but the current Phase and Hand belong directly to the Snapshot.

The precise class fields, annotations and supporting aliases should be reviewed before implementation.

### 8.3 Simple types and aliases

Not every domain concept needs a class.

Reasonable candidates for simple values and type aliases include:

- Colors.
- Cell coordinates.
- Player identifiers.
- Card keys.
- Stack contents.
- Habitat definitions.
- Token Sets.
- Ordered card collections.

Consider `Literal` types for small, closed sets of values, such as the existing player identifiers and game phases, where this improves clarity.

Avoid maintaining large duplicate lists of domain values in the type system. In particular, the card catalog remains the source of Animal Card definitions and keys.

Individual Tokens and Animal Cubes do not require artificial identities.

### 8.4 External data

The internal domain model should use explicit types rather than pervasive `dict[str, Any]` annotations.

It is acceptable to use general dictionaries when reading external TOML or JSON data before conversion into the internal model.

Do not maintain a parallel complete `TypedDict` representation of the same domain model.

For data produced by our own serializer, a pragmatic assumption of structural correctness is acceptable. Manually entered or externally generated data still needs appropriate checks.

Python type annotations alone do not enforce domain validity.

### 8.5 Properties and derived information

Properties are suitable for simple descriptive information that can be derived from the stored facts.

Possible examples:

- Occupied and free Cells.
- Number of Active Cards.
- Available Token Sets.
- Tokens currently outside the Pouch.
- Cards currently outside the Draw Pile.

Do not implement every conceivable property in advance.

Information that requires substantial geometric analysis, scoring, strategic judgment or application of game rules belongs outside the passive data model.

### 8.6 The `pulled` and `selected` flags

**Review finding.**

The current `turn` dictionary stores `pulled` and `selected` in addition to `phase` and `hand`.

Under the currently implemented rules:

- During the `turn` Phase, an empty Token Set position indicates that the active player has taken a Token Set.
- During the `turn` Phase, an empty Card Display position indicates that the active player has selected an Animal Card.

The two flags therefore appear to be derivable from the Phase and the physical arrangement.

**Agreed direction:** Prefer derived properties when the equivalence is established.

Confirm the assumptions against the actual rules and the intended handling of setup, refill, endgame and independently captured positions before removing the stored flags.

A property must not encode an assumption that only holds during one Phase without making the applicable Phase explicit.

### 8.7 What does not belong in `model.py`

- Parsing the Game Language.
- Executing Steps.
- Enforcing the legal sequence of Steps.
- Searching for Habitats.
- Calculating points.
- Drawing SVG.
- Reading or writing files.
- Strategic analysis.
- LLM communication.

Avoid turning the central domain model into a general-purpose collection of unrelated responsibilities.

## 9. Game Language

### 9.1 Purpose

The Game Language is a small, human-readable domain-specific language shared by the players, the tutor and the Python application.

It serves three audiences:

| Audience | Requirement |
|---|---|
| Human entering a Line | Quick and convenient to write |
| Human observing the conversation | Understandable without programming knowledge |
| LLM interacting with Python | Unambiguous and straightforward to execute |

Human readability takes precedence over maximum compactness.

Do not replace the language with a cryptic abbreviation scheme merely to reduce input length.

### 9.2 Existing language

The existing commands and their German and English spellings should be preserved.

The current parser accepts:

- German and English words, including mixed Lines.
- Uppercase and lowercase spellings.
- German umlauts and their written-out alternatives.
- Optional commas and colons.
- Multiple whitespace-separated words.

The parser uses the fixed command and color vocabulary, together with Animal Card names derived from the card catalog.

It suggests likely corrections for unknown words but does not silently execute a guessed correction.

### 9.3 Grammar

The existing situational shorthand is intentional.

| Operation | Intended grouping |
|---|---|
| Take a Token Set | May stand alone |
| Place Tokens | One or more placements in a Line |
| Take a Token Set and place Tokens | May be combined in one Line |
| Select an Animal Card | Separate Line |
| Place an Animal Cube | Separate Line |
| End the Turn | Separate Line |
| Refill | Related refill information may be combined |

The grouping reflects physical actions.

Taking several Tokens and placing them is a natural combined operation. Selecting an Animal Card and placing an Animal Cube are distinct physical actions with their own significance during play.

Do not introduce general command chaining without a concrete need.

The current parser is small and understandable. No parser generator or grammar framework is justified.

### 9.4 Parser contract

The parser translates a Line into an ordered sequence of Steps.

It may validate:

- Vocabulary.
- Required arguments.
- Known colors.
- Known card names.
- Existing Cell coordinates.
- The structural requirements of a command.

It must not need the current Snapshot to understand a Line.

Whether a recognized Step is legal in the current situation is a separate question for the game logic.

The parser and the game logic use different error categories:

- `LanguageError`: The input cannot be interpreted.
- `RuleError`: The interpreted action is not permitted.

Preserve this distinction.

### 9.5 Ownership of Step definitions

**Agreed target.**

Move the seven existing Step dataclass definitions and `Step` from `language.py` to `model.py`.

The parser creates Steps, but it does not own the definition of the physical actions of the game.

Steps are also used by the game logic, the Game, Replay, serialization and future analysis tools.

These users should not need to depend on the parser merely to obtain the Step types.

### 9.6 Existing parser details worth preserving or reviewing

**Review findings.**

- `parse_new()` supplies `NewTokens` before `NewCard` regardless of the textual order in which colors and cards were supplied. This is currently compatible with the implementation of refill.
- The combined vocabulary in `parse_new()` assumes that card names and color names do not introduce ambiguous meanings.
- The existing parser returns a list of Steps, not a single Step per Line.

None of these findings currently justifies a redesign of the grammar.

## 10. Execution of Steps

### 10.1 Functional interface, imperative implementation

**Agreed target.**

The central operation is conceptually:

```text
Snapshot + Step + Game Definition -> New Snapshot
```

The Game Definition includes the card catalog and other fixed knowledge required to apply the Step.

The caller's Snapshot remains unchanged.

The implementation may make a deep working copy and modify the working copy using ordinary imperative Python functions.

The current `apply_line()` already uses this approach:

- Create an independent working copy.
- Interpret the Line.
- Apply its Steps to the working copy.
- Return the resulting state only if all Steps succeed.

No special immutable collection infrastructure is required.

### 10.2 Four levels of operation

| Level | Responsibility |
|---|---|
| Step | One domain operation |
| Line | One atomic input unit, potentially containing several Steps |
| Turn | The natural sequence of actions performed by a player |
| Game | The recorded course of play from an Initial Snapshot |

These levels must not be conflated.

### 10.3 Atomicity

Every individual placement must be valid.

In addition, each input Line is atomic.

If a Line contains several Steps and one of them is rejected, none of the Steps in that Line is adopted by the Game.

This is an explicit project requirement already covered by the examples in `tests/examples.txt`.

For example:

```text
nimm 3: grün A1, grün A1
```

If the second placement is illegal, the Token Set must not have been taken and the first Token must not have been placed.

Do not implement rollback by writing inverse operations for every possible Step. The existing working-copy approach is sufficient.

### 10.4 Dispatch and guards

The current `apply_step()` uses structural pattern matching to dispatch each Step to a dedicated function.

The implementation is readable and appropriate for the size of the application.

The existing pattern of placing preconditions close to the actions that depend on them should be retained unless the remaining review identifies a concrete improvement.

An example is `select()`:

| Preconditions | Actions |
|---|---|
| Current Phase permits player actions | Remove the Animal Card from the Card Display |
| No Animal Card already selected this Turn | Add the card to the Player Area |
| Requested card is available | Initialize its remaining Animal Cubes |
| Active Card limit not reached | Record or make derivable that a card has been selected |

The current guards are a practical implementation of state-dependent behavior.

### 10.5 Phases and State Machines

The presently implemented Phases are:

| Phase | Permitted categories of Steps |
|---|---|
| `setup` | `NewTokens`, `NewCard` |
| `turn` | `Pull`, `Place`, `Select`, `PlaceCube`, `End`, subject to their preconditions |
| `refill` | `NewTokens`, `NewCard` |

```mermaid
stateDiagram-v2
    [*] --> Setup
    Setup --> Turn: Table complete
    Turn --> Refill: End
    Refill --> Turn: Table complete / Next player
```

The end of the Game is not yet implemented.

The current code already implements an informal state machine through its Phase, Steps, guards and transition functions.

The possibility of explicit or hierarchical state machines was discussed. The project owner has experience with `pysm`.

**Agreed direction:** Do not introduce a state-machine library at this stage. Retain the current pragmatic approach.

The terminology of states, events, guards and transitions may be useful for explaining the behavior.

No specific future implementation of the state machine is required. In particular, the Snapshot itself remains passive.

Any state needed to resume execution must be available from the Snapshot and the fixed Game Definition, rather than being known only to a hidden long-lived object.

### 10.6 Terminology of the current `turn` dictionary

The existing `new_turn()` is called for all three Phases, including setup and refill.

The existing expression `state["turn"]["phase"] == "turn"` illustrates the mismatch between the name of the container and its contents.

The agreed target avoids this mismatch by placing `phase` and `hand` directly in the Snapshot.

Do not introduce a generic `Progress` class merely to replace the current dictionary.

The exact conceptual boundary of a Turn can be refined after practical experience with the physical game.

## 11. Rules and validation

### 11.1 Different kinds of correctness

There are three distinct situations in which correctness is checked.

| Situation | Question |
|---|---|
| Capturing card definitions | Is this a valid definition of a card? |
| Capturing an independent Snapshot | Is the described situation internally valid? |
| Executing a Step | Is this action legal now? |

These checks serve different purposes.

The application must continue to support capturing independent positions without requiring their complete history.

### 11.2 Invariants and preconditions

An invariant must hold in every applicable valid state.

A precondition must hold at the moment an operation is performed.

Examples:

- No Cell may contain more than one Animal Cube.
- A completed Animal Card has no Animal Cubes remaining.
- A Habitat must exist at the moment the corresponding Animal Cube is placed.
- A Turn cannot end while Tokens remain in the Hand.

Do not automatically turn every precondition into a permanent invariant.

### 11.3 Habitat definitions and realized Habitats

Distinguish between:

1. The permanent Habitat definition on an Animal Card.
2. The existence of a matching pattern on a Personal Board at a particular moment.
3. The legality of an Animal Cube that was placed earlier.

The current code validates the Habitat definition separately from checking whether it fits the current board.

The current code does not require a previously realized Habitat to remain intact forever.

For example, the required height of a neighboring mountain might subsequently change while the Animal Cube remains on its original Cell.

This interpretation is consistent with the current implementation and the project owner's understanding. It must still be confirmed against the actual rulebook.

Do not introduce a persistent Habitat object that requires every earlier Habitat to continue matching the current board.

### 11.4 Invalid data and invalid Steps

A Snapshot is a valid domain object.

External data may be incomplete or invalid before it has been checked and converted.

The application may retain the raw input and report useful errors without accepting it as a valid Snapshot.

Similarly, the Game Language may express an illegal action. The parser can understand the action while the game logic rejects it.

The tutor may discuss the intended action and explain the reason for rejection.

There is no current requirement to adopt invalid positions permanently into a Game or to draw a fully realized illegal position.

### 11.5 Existing responsibilities of `check.py`

**Review finding.**

The module currently contains:

- Board Cell definitions.
- Token inventory.
- Maximum number of Active Cards.
- Legal Stacks.
- Categories of landscapes used by Nature's Spirit scoring.
- Expansion of alternative Habitat Stack requirements.
- Animal Card validation.
- Nature's Spirit Card validation.
- Habitat definition validation.
- Snapshot validation.
- Player Area validation.

Every other existing application module imports something from `check.py`, but only `__main__.py` directly imports its `check_*` functions.

The remaining modules depend on fixed domain definitions or supporting functions currently located there.

The module therefore has several responsibilities beyond validation.

The project owner favors a clearer separation of these responsibilities. The precise division is still open and must be discussed during the remaining review.

### 11.6 Existing inconsistency in Snapshot validation

**Review finding.**

The current `check_state()` validates a representation that does not require the `turn` dictionary.

The current game operations require it.

The drawing accepts a missing `turn` dictionary by supplying an empty Hand as a fallback.

The current `check_state()` does not include Tokens in the Hand when checking the Token inventory. In contrast, `tokens_on_table()` in `game.py` includes them.

The agreed single Snapshot contract must resolve these differences.

## 12. Drawings and physical correspondence

**Agreed direction. Detailed review of `draw.py` is pending.**

The current architecture separates drawing from game execution.

`draw.py` produces SVG as text. It does not write files or execute Steps.

Preserve this separation.

The intended arrangement of a Player Area follows the physical arrangement:

```text
    Active Cards
    [ Card ][ Card ][ Card ][ Card ]

    +-------------------+
    |                   |    +-----------+
    |   Personal Board  |    | Completed |
    |                   |    | Cards     |
    |                   |    +-----------+
    +-------------------+
```

Active Cards should be above the Personal Board.

Completed Cards should be to the right of the Personal Board, with their order preserved.

The precise treatment of the pile in SVG remains open. An arrangement that makes the cards inspectable may offer a useful tutoring benefit without abandoning their physical location.

The five positions of the Card Display must remain stable when a card is selected and subsequently replaced.

The reference images supplied during the review showed the placement of Active Cards above the Personal Board, a separate pile of Completed Cards to its right, and the arrangement of the Central Board.

These images are not necessarily included in a future filesdump. Request them from the project owner if further visual inspection is required.

## 13. Storage, formats and interfaces

### 13.1 Separate external and internal representation

The format used for storage does not have to determine the internal Python data model.

The architecture should permit readable external descriptions and explicit internal domain types.

| Information | Representation |
|---|---|
| Fixed card definitions | TOML |
| Manually described independent position | TOML |
| Human-readable Steps | Game Language |
| Internal domain objects | Python dataclasses and appropriate aliases |
| Machine-readable Game storage and transfer | JSON, intended |
| Drawing | SVG |

### 13.2 TOML

The project owner finds the existing TOML card definitions particularly expressive.

Retain TOML for the card catalog.

The combination of named tables and inline tables is a good match for the current card and Habitat definitions.

There is no requirement to migrate these definitions to JSON, YAML or another format.

### 13.3 JSON

JSON is intended for machine-generated Game instances that do not need to be edited manually.

The detailed JSON schema has not yet been designed.

Questions about Step grouping, Undo, comments and associated information must be resolved before settling the schema.

### 13.4 Token efficiency for LLMs

There are two distinct use cases:

- An LLM acting as a developer benefits from centrally defined, explicit domain types.
- An LLM acting as a tutor benefits from compact descriptions of relevant positions and targeted analysis results.

A complete JSON representation suitable for storage is not necessarily the most efficient material to place into the LLM context for every question.

The tutor should eventually be able to use Python to inspect a stored Game or Snapshot and request only the information needed for the current discussion.

Do not introduce additional transport formats or protocols until there is a concrete need.

## 14. Hypothetical play and Undo

**Agreed direction. Detailed Replay and Undo design is pending.**

For the first learning games, the existing ability to execute a Line and undo it is sufficient to explore alternatives.

Example:

```text
lege blau B2
```

The players and tutor discuss the resulting situation.

```text
zurück
lege blau C3
```

They compare the alternative.

The chosen placement can simply remain in the recorded Game.

A hypothetical placement does not need a special Step type or an additional `hypothetical` flag.

The tutor is responsible for keeping track of whether the digital representation is temporarily ahead of the physical table. Once a hypothetical placement is adopted physically, it must not be recorded a second time.

Future automated analysis of multiple alternative continuations may benefit from independently derived Snapshots. That is a later requirement, not a prerequisite for the first learning games.

### 14.1 Line-level Undo

The existing behavior is that Undo removes the last Line containing Steps, not merely the last individual Step.

These inputs create the same sequence of domain Steps:

```text
nimm 2: braun A1, rot A1, blau B2
```

```text
nimm 2
lege braun A1
lege rot A1
lege blau B2
```

But they have different Undo behavior.

The existing tests explicitly cover the difference between undoing a single Step and undoing a whole Line.

The current `play_line()` also preserves comments and empty lines when identifying the last Line containing Steps.

Do not silently lose these contracts when introducing Game serialization.

The representation that best preserves them remains an open question.

## 15. Review of the existing architecture

### 15.1 Current module inventory

| Module | Current responsibility |
|---|---|
| `__main__.py` | Command-line parsing, file operations and coordination |
| `check.py` | Fixed definitions, supporting functions and validation |
| `language.py` | Game Language parsing and Step definitions |
| `game.py` | Step execution, state transitions, Replay, Undo and player-facing descriptions |
| `habitat.py` | Hexagonal coordinates, orientations and Habitat recognition |
| `draw.py` | SVG generation for Snapshots and the card catalog |

### 15.2 Current project-internal imports

```mermaid
flowchart TD
    MAIN["__main__.py"]
    GAME["game.py"]
    LANGUAGE["language.py"]
    HABITAT["habitat.py"]
    DRAW["draw.py"]
    CHECK["check.py"]

    MAIN --> GAME
    MAIN --> LANGUAGE
    MAIN --> DRAW
    MAIN --> CHECK

    GAME --> LANGUAGE
    GAME --> HABITAT
    GAME --> CHECK

    LANGUAGE --> CHECK
    HABITAT --> CHECK
    DRAW --> CHECK
```

The existing explicit import graph is acyclic.

The game logic does not depend on drawing or file operations.

Drawing and game execution nevertheless share implicit contracts through the nested dictionaries representing the game situation.

### 15.3 Existing strengths to preserve

- Clear separation of game execution and SVG generation.
- File operations concentrated in the command-line module.
- No external runtime dependencies.
- Fixed card definitions represented as data.
- Small, readable Game Language.
- Separate language errors and game rule errors.
- Typed Step objects.
- Structural pattern matching for Step dispatch.
- Atomic Line execution using a private working copy.
- Declarative representation of legal Stacks.
- Habitat recognition separated from game execution.
- Deterministic Replay from recorded input.
- Readable executable examples in `tests/examples.txt`.

### 15.4 Existing weaknesses or opportunities

- The internal domain model is predominantly implicit in nested dictionaries.
- `dict[str, Any]` is used for several fundamentally different domain concepts.
- The current and manually supplied representations of game situations have different requirements.
- `check.py` combines validation with several other responsibilities.
- The current Card Display does not preserve empty positions.
- The arrangement of the current SVG differs from the physical table.
- Step definitions currently belong to the parser module.
- A Game is currently represented by a list of source Lines rather than a domain object.

These observations do not justify a wholesale rewrite.

The objective is to make the existing good design more explicit and improve the parts that conflict with the intended tutoring experience.

### 15.5 Repeated Replay

**Review finding.**

For a single successful ordinary input Line passed to `play_game()`:

1. `play_game()` calls `replay()` to validate the existing recording.
2. `play_line()` calls `replay()` to obtain the current state and then applies the proposed Line.
3. `play_game()` calls `replay()` again to obtain the resulting state for drawing and reporting.

The existing recorded prefix is therefore replayed three times, and the newly supplied Line is executed twice.

The intermediate state returned by `apply_line()` in `play_line()` is discarded.

This is a consequence of treating the source Lines as the central representation of the Game.

Performance is not a concern at the current scale. Investigate a clearer data flow when discussing the explicit Game model, but do not treat the repeated calculation alone as a reason to redesign the application.

## 16. Intended architectural direction

The following is a conceptual diagram of the target responsibilities, not a final module or import graph.

```mermaid
flowchart TD
    INPUT["Game Language"] --> PARSER["Parser"]
    PARSER --> STEPS["Steps"]

    TOML["TOML definitions and positions"] --> READ["Read and validate"]
    READ --> DATA["Domain model"]

    JSON["Serialized Game"] <--> STORAGE["Game serialization"]
    STORAGE <--> GAME["Game"]

    DATA --> INITIAL["Initial Snapshot"]
    INITIAL --> GAME
    STEPS --> GAME

    GAME --> REPLAY["Replay"]
    REPLAY --> SNAPSHOT["Snapshot"]

    SNAPSHOT --> EXEC["Step execution"]
    STEPS --> EXEC
    EXEC --> NEXT["New Snapshot"]

    SNAPSHOT --> DRAW["Drawing"]
    SNAPSHOT --> ANALYSIS["Analysis"]
```

The final design must maintain:

- A central, explicit domain model.
- A passive Snapshot with a single contract.
- A Game that can start at any valid Snapshot.
- An interpretation of Steps independent of the Game Language.
- Game execution independent of the user interface and file formats.
- Drawing and analysis based on Snapshots.
- No hidden dependency on the history preceding an Initial Snapshot.
- No cyclic module dependencies.

The introduction of `model.py` is agreed.

The precise division of the remaining modules has not yet been established.

## 17. Remaining architecture review

This section is the handover for the next review session.

The initial review was interrupted after the discussion of game phases, before the remaining topics could be examined in sufficient depth.

Do not assume that the following questions have already been answered. Discuss them with the project owner before finalizing the target architecture.

### 17.1 Replay, Undo and Game serialization

This is the recommended starting point.

Inspect the current implementations in `game.py` and `__main__.py`, together with the relevant examples and tests.

Questions:

- How should a Game preserve the grouping of Steps into atomic input Lines?
- Should Undo after loading a serialized Game behave exactly as it did before saving?
- Do comments belong to the serialized Game, the Game Language source, or both?
- Does a Game need to preserve the original spelling and language of its input?
- Is there a requirement for undoing an entire Turn in addition to the existing Line-level Undo?
- How should a Game starting from an independently captured Snapshot be instantiated?
- How should the application distinguish persistent recording from temporary investigations when using the existing Undo mechanism?
- What is the simplest data flow that preserves deterministic Replay and the Snapshot contract?
- Is the repeated Replay in the existing implementation worth changing for conceptual clarity?

Do not start by designing a JSON schema. First establish what information the Game must preserve.

### 17.2 Rules and validation

Review the responsibilities currently concentrated in `check.py`.

Inventory:

- `CELLS`
- `TOKEN_COUNT`
- `MAX_ACTIVE_CARDS`
- `LEGAL_STACKS`
- `GROUP_LANDSCAPES`
- `expand()`
- `check_cards()`
- `check_spirit_cards()`
- `check_habitat()`
- `check_state()`
- `check_player()`

Questions:

- Where should fixed knowledge about the game material and board geometry live?
- Which definitions belong in the central domain model, if any?
- Which validation functions operate on raw external descriptions?
- Which validations establish the invariants of a Snapshot?
- Which conditions belong exclusively to the execution of Steps?
- How can shared rule knowledge be maintained in one place?
- Is a separate module for fixed game definitions justified?
- How should validation errors be collected and explained to the players?
- How should the Hand be included in inventory checks?
- Under what exact conditions can `pulled` and `selected` be derived?
- Which assumptions require confirmation against the physical rulebook?

The current rules were not all originally derived from the official rulebook. Preserve the existing investigation items in `TODO.md`.

Do not infer missing rules from general knowledge of Harmonies. Request the relevant rulebook material from the project owner when necessary.

### 17.3 Geometry and Habitat recognition

Review `habitat.py` and `tests/test_habitat.py`.

The existing implementation uses relative hexagonal coordinates represented by `Offset`, constructs six orientations and compares required Stacks with actual Stacks.

Questions:

- Is the current separation between geometry and Habitat recognition appropriate?
- Which coordinate operations are general properties of the Personal Board?
- Will landscape scoring need the same geometry operations?
- Should any shared geometry be extracted now, or only when another use actually exists?
- Are the existing `Offset` and `Orientation` aliases sufficient?
- Is the distinction between a concrete Stack and a Habitat Stack requirement expressed clearly enough?
- Are the tests sufficiently independent of the implementation?
- Does the current treatment of mirrored Habitats remain valid for all cards?

The project owner is interested in understanding the code. Explain the essential geometric representation as part of the review, but do not turn the architecture review into an extended mathematical tutorial unless requested.

### 17.4 Drawing

Review `draw.py` using Physical correspondence as the principal criterion.

Questions:

- How should the overall arrangement of the SVG reflect the physical table?
- How should Active Cards be placed above each Personal Board?
- How should the pile of Completed Cards be shown to the right while allowing inspection?
- How should empty Card Display positions be drawn?
- How should the stable numbering of the Central Board positions be communicated?
- Are the existing drawing functions sufficiently cohesive?
- What information should drawing obtain from the domain model instead of calculating independently?
- Are there justified exceptions to Physical correspondence that improve the tutoring experience?

The intended behavior is more important than a particular SVG implementation.

### 17.5 Test architecture

Review:

- `tests/conftest.py`
- `tests/examples.txt`
- `tests/test_examples.py`
- `tests/test_check.py`
- `tests/test_game.py`
- `tests/test_habitat.py`

Questions:

- Which tests express independent domain requirements?
- Which tests reproduce assumptions from the implementation they are testing?
- Where do tests directly depend on the nested dictionary representation?
- How should the tests migrate to the explicit domain model without losing behavioral coverage?
- Which new contracts require additional tests?
- How should the existing executable examples remain readable and useful?
- What is the safest sequence of small refactoring steps that keeps the tests green?
- Which aspects of Physical correspondence require automated checks and which are better verified visually?

Potential additional test subjects:

- Snapshot input remains unchanged after successful and rejected operations.
- Atomic rejection of multi-Step Lines.
- An independent Snapshot can be used to continue a Game.
- An intermediate Snapshot with Tokens on the Hand can be analyzed and resumed.
- An independently instantiated and a replayed equivalent Snapshot behave identically.
- Game serialization preserves the agreed Undo semantics.
- Card Display positions remain stable.
- Active Card order and completion order are preserved.
- An earlier Habitat may change after an Animal Cube has been placed, subject to rulebook confirmation.
- Inventory checks include Tokens on the Hand.

Existing tests remain the specification unless an explicit change is agreed with the project owner.

### 17.6 Overall architecture and implementation plan

After completing the preceding reviews:

1. Establish the complete target module inventory.
2. Describe each module's responsibility.
3. Produce the intended import dependency graph and check for cycles.
4. Finalize terminology and the inventory of domain types.
5. Resolve the remaining questions about Game representation and serialization.
6. Identify the specific existing contracts that must remain unchanged.
7. Establish a sequence of small, independently testable implementation steps.
8. Identify work that should remain outside the refactoring.
9. Reconcile the final document with `README.md`, `GLOSSARY.md`, `GOALS.md` and `TODO.md`.

Do not prescribe a large restructuring merely to achieve a visually pleasing architecture diagram.

The final document should enable a subsequent implementation session to work incrementally without needing the original review conversation.

## 18. Review inventory and handover checklist

The following compact inventory consolidates the subjects collected during the review.

It is not an instruction to implement every item.

| ID | Subject | Current status |
|---|---|---|
| M01 | Independent Snapshots as starting positions | Agreed target |
| M02 | Collection of learning positions and exercises | Future possibility |
| M03 | Python analysis tools for an LLM tutor | Strategic direction, driven by actual play |
| M04 | Temporal validity of realized Habitats | Confirm against rulebook |
| M05 | Limits of validation without history | Agreed distinction, detailed review pending |
| M06 | Separation of responsibilities in `check.py` | Direction agreed, structure open |
| M07 | Explicit internal domain model | Agreed target |
| M08 | Snapshot completeness and intermediate positions | Agreed target |
| M09 | Game as Initial Snapshot and recorded Steps | Agreed target |
| M10 | JSON storage and transfer of Games | Direction agreed, schema open |
| M11 | Separate Active Cards and Completed Cards with meaningful ordering | Agreed target |
| M12 | Derived `pulled` and `selected` properties | Verify assumptions |
| M13 | Stable positions on the Central Board and in the Card Display | Agreed target |
| M14 | Physical correspondence | Agreed design principle |
| M15 | Physical arrangement of the SVG | Direction agreed, drawing review pending |
| M16 | Dataclasses, type aliases and appropriate `Literal` types | Agreed target |
| M17 | Central `model.py` | Agreed target |
| M18 | Restrict `Any` primarily to external data, no parallel complete `TypedDict` model | Agreed target |
| M19 | Distinguish developer and tutor token efficiency | Agreed distinction |
| M20 | `PlayerArea`, `Turn`, `phase` and `hand` terminology | Agreed target |
| M21 | Step definitions belong in `model.py` | Agreed target |
| M22 | State-machine implementation | No additional library at present |
| M23 | Repeated Replay | Investigate for clarity, not performance |
| M24 | Validity, completeness and completion | Agreed distinction |
| M25 | Separate data model, execution and persistence concerns | Agreed principle |
| M26 | Natural interruption points versus intermediate Snapshots | Agreed distinction |
| M27 | Uniform analysis of actual and hypothetical Snapshots | Agreed target |
| M28 | Step, Line, Turn and Game granularity | Grouping and serialization open |
| M29 | Game Language as visible shared communication | Agreed target |
| M30 | Hypothetical Steps through execution and Undo | Agreed for initial tutoring use |
| M31 | `Word` versus `Token` terminology | Agreed |
| M32 | Situational shorthand rather than general command chaining | Agreed |
| M33 | Private working copy and pragmatic immutability | Agreed target |

At the end of the architecture review, decide with the project owner which remaining actionable items belong in `TODO.md`, which strategic items belong in `GOALS.md`, and which architectural contracts belong in the final architecture documentation.

## 19. Deliberately outside the current scope

- Introducing a state-machine library.
- Building a general-purpose game engine.
- Replacing the physical game with a digital game.
- Performance optimization for large-scale move simulation.
- Enforcing deep technical immutability.
- Creating a separate identity for every physical Token.
- Introducing a complete parallel external type hierarchy.
- Developing a general strategic analysis engine before practical learning games.
- Supporting other board games through a shared framework.
- Implementing the scoring roadmap as part of this architecture review.
- Implementing Nature's Spirit gameplay or side B as part of this refactoring without an explicit scope decision.

These subjects are not abandoned merely because they are outside the current scope.

The existing project roadmap remains in effect.

## 20. What a successful refactoring should achieve

A successful refactoring should make it possible to tell the project owner:

> Read `model.py` first. It tells you what things exist in our game and how they relate to one another. Then read the modules that operate on those things.

The objective is not the maximum possible degree of abstraction, type safety or architectural sophistication.

The objective is a comprehensible, trustworthy representation of the physical game, suitable for a shared learning experience with an LLM tutor.
