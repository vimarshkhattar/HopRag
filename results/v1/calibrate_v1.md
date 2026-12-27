# Judge calibration — Claude-verified (NOT human-verified)

Extraction: qwen3:4b · Judge: qwen3:8b · Verified by: Claude, reading each source paragraph
Date: 2026-12-27 · Sample: 17 stratified verdicts (8 CORRECT, 8 WRONG, 1 UNCLEAR)

**This is a second automated opinion, not a human label.** It is weaker evidence than a
human check and is labelled as such everywhere it is cited.

| # | judge | relation | my call | note |
|---|---|---|---|---|
| 1 | CORRECT | `Westgate Hotel` --DIRECTED_BY--> `Georg Hochfilzer` | agree | text literally says "(directed by Georg Hochfilzer)" |
| 2 | CORRECT | `Kurt Julian Weill` --BORN_IN--> `German` | **DISAGREE** | "German" is a nationality, not a LOCATION. Text says "a German composer", never a birthplace. Should be NATIONALITY, and the target is not a place. |
| 3 | CORRECT | `Oliver Reed` --ACTED_IN--> `Royal Flash` | agree | "Oliver Reed appeared in the role of" |
| 4 | CORRECT | `James Hugh Calum Laurie` --NATIONALITY--> `English` | agree | "is an English actor" |
| 5 | CORRECT | `Blackadder's Christmas Carol` --BASED_ON--> `A Christmas Carol` | agree | "a parody of Charles Dickens' A Christmas Carol" |
| 6 | CORRECT | `The City of Salisbury` --LOCATED_IN--> `South Australia` | agree | stated |
| 7 | CORRECT | `Sony Music` --CREATED--> `Believe` | **DISAGREE** | text says "released ... via Sony Music". A label distributing is not creating; the creator is Jai McDowall. |
| 8 | CORRECT | `Kurt Julian Weill` --CREATED--> `The Threepenny Opera` | agree | "he developed productions such as his best-known work" |
| 9 | WRONG | `Robert Earl Holding` --ACTED_IN--> `Westgate Hotel` | agree | he owned it |
| 10 | WRONG | `Axl Rose` --ACTED_IN--> `November Rain` | agree | "Written by ... Axl Rose" — CREATED, not ACTED_IN |
| 11 | WRONG | `Warner Bros.` --FOUNDED_BY--> `Victor Varnado` | agree | Warner Bros. never appears in the text |
| 12 | WRONG | `Kent Nagano` --MEMBER_OF--> `Pacific Edge Voices` | agree | not stated in the paragraph |
| 13 | WRONG | `Dudman` --MEMBER_OF--> `Bishop of Lincoln` | agree | "Industrial Chaplain **to** the Bishop" — not membership |
| 14 | WRONG | `BBC1` --MEMBER_OF--> `BBC` | agree | true of the world, not stated by the text |
| 15 | WRONG | `Pacific Edge Voices` --MEMBER_OF--> `The Pacific Mozart Ensemble` | agree | PEV *is* the renamed PME — same entity, not a member of it |
| 16 | WRONG | `First World War` --PART_OF--> `German Empire` | agree | not stated |
| 17 | UNCLEAR | `Bismarck` --ACTED_IN--> `German Empire` | agree-ish | nonsense; WRONG would have been better than UNCLEAR |

## Result

**Agreement: 15/17 = 88%.**

Both disagreements are cases where the judge was **too lenient** — it credited a relation that
the text does not support. Neither is a case of the judge being too harsh.

**Implication: true precision is likely BELOW the judged 64.5%, not above it.** The judge
over-credits, so 64.5% is an optimistic ceiling rather than a pessimistic floor.
