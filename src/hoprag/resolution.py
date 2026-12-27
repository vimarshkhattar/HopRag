"""Entity resolution -- merging surface forms that denote the same thing.

The guide calls this the most underrated step, and the Phase 2 data agrees:
18 of the 23 bridge questions whose gold chunks had entities but shared none
were alias mismatches. Merging them lifts bridge connectivity from 76% to a
projected 92%.

The hard part is not finding candidates, it is rejecting the ones that look
identical to a string matcher. `rapidfuzz.token_set_ratio` scores 100 for BOTH
of these:

    bing crosby          ~ harry lillis bing crosby jr     <- same person
    ipswich              ~ ipswich town                    <- town vs football club
    tenerife             ~ tenerife airport disaster       <- place vs event
    american             ~ american power boat association

because a subset always scores 100. Merging on that signal alone fuses a town
with its football club and creates false bridges everywhere. So the rules are
type-aware: PERSON tolerates name expansion (middle names, nicknames,
suffixes), while LOCATION/ORGANIZATION/EVENT/WORK demand near-exact agreement,
which is exactly where the subset trap lives.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from rapidfuzz import fuzz

from .schema import EntityType

ARTICLES = {"the", "a", "an", "of", "and"}
HONORIFICS = {
    "mr", "mrs", "ms", "miss", "dr", "sir", "dame", "lord", "lady", "st",
    "col", "colonel", "gen", "general", "capt", "captain", "maj", "major",
    "lt", "lieutenant", "sgt", "prof", "professor", "rev", "reverend",
    "president", "prince", "princess", "duke", "duchess", "king", "queen",
    "air", "chief", "marshal", "admiral", "baron",
}
# jr/sr are NOT here: they identify different people. "George Wilson Jr" and
# "George Wilson Sr" are father and son, and stripping the suffix merged them.
# Only post-nominal honours are safe to drop.
SUFFIXES = {"phd", "md", "mbe", "obe", "cbe", "kbe"}
GENERATIONAL = {"jr", "sr"}

# Tokens that split an otherwise identical name into distinct entities:
# "2009-10 Biathlon World Cup Relay Men" vs "... Women", "2016 Auburn Tigers
# Football Team" vs "... Softball Team". A string metric sees one word of
# difference; they are different events.
DISTINGUISHERS = {
    "men", "women", "mens", "womens", "boys", "girls", "male", "female",
    "football", "softball", "basketball", "baseball", "hockey", "soccer",
    "north", "south", "east", "west", "northern", "southern", "eastern", "western",
    "summer", "winter", "indoor", "outdoor", "junior", "senior",
}
# Roman numerals are stripped from PERSON names only (regnal numbers: "George
# III"). Everywhere else they distinguish: Gasherbrum I, II, III and IV are
# four different mountains, and stripping them merged all four.
ROMAN = {"i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"}

# Abbreviations are invisible to similarity scoring: "sinclair oil corp" and
# "sinclair oil corporation" score only ~85 on ratio, below any threshold that
# is safe for organisations. Expanding them first turns the problem into an
# exact match instead of a fuzzy one.
ABBREVIATIONS = {
    "corp": "corporation", "co": "company", "inc": "incorporated",
    "ltd": "limited", "llc": "company", "plc": "company",
    "univ": "university", "intl": "international", "natl": "national",
    "assn": "association", "assoc": "association", "org": "organization",
    "dept": "department", "inst": "institute", "fc": "football club",
    "us": "united states", "usa": "united states", "uk": "united kingdom",
    "mt": "mount", "ft": "fort",
}
# Single-letter expansions (n/s/e/w) were removed: they turned "U.S." into
# "u south" and corrupted every name containing an initial.

# Occupational and locative words that survive honorific stripping. They are
# shared by unrelated people in the same role -- "Town Marshal Morgan Earp"
# and "Deputy Marshal Virgil Earp" are different men -- so they must never be
# the token that justifies a merge.
ROLE_NOISE = {
    "town", "city", "county", "deputy", "assistant", "acting", "former",
    "senior", "junior", "chief", "head", "vice", "officer", "marshal",
    "sheriff", "mayor", "minister", "secretary", "director", "manager",
}

# Types where a shorter name is usually a DIFFERENT, broader entity rather
# than an abbreviation of the longer one.
SUBSET_UNSAFE = {EntityType.LOCATION, EntityType.ORGANIZATION,
                 EntityType.EVENT, EntityType.WORK}


def normalize_name(name: str) -> str:
    """Casefold, strip diacritics, punctuation, parentheticals and stopwords."""
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = s.lower().strip()
    s = re.sub(r"\(.*?\)", " ", s)          # "Ed Wood (film)" -> "ed wood"
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    toks = [ABBREVIATIONS.get(t, t) for t in s.split() if t and t not in ARTICLES]
    # Expansion can introduce stopwords ("fc" -> "football club"), so filter again.
    toks = [t for t in " ".join(toks).split() if t not in ARTICLES]
    return " ".join(toks)


def name_tokens(name: str, drop_honorifics: bool = True,
                drop_roman: bool = False) -> list[str]:
    toks = normalize_name(name).split()
    if drop_honorifics:
        toks = [t for t in toks if t not in HONORIFICS]
    toks = [t for t in toks if t not in SUFFIXES]
    if drop_roman:
        toks = [t for t in toks if t not in ROMAN]
    return toks


def surname(name: str) -> str:
    """Last meaningful token, after stripping honorifics and suffixes.

    "Air Chief Marshal Keith Rodney Park" -> "park", matching "Keith Park".
    """
    # Generational suffixes are excluded here but still compared separately in
    # `decide`: "Bing Crosby" and "Harry Lillis Bing Crosby Jr" share the
    # surname "crosby", while "Wilson Jr" and "Wilson Sr" are caught by the
    # generation check rather than by surname disagreement.
    toks = [x for x in name_tokens(name, drop_roman=True) if x not in GENERATIONAL]
    return toks[-1] if toks else ""


@dataclass
class MergeDecision:
    merge: bool
    rule: str
    score: float = 0.0


def decide(a: str, b: str, etype: EntityType,
           fuzz_threshold: int = 95,
           min_surname_len: int = 4) -> MergeDecision:
    """Should these two surface forms of the same type be merged?"""
    na, nb = normalize_name(a), normalize_name(b)
    if not na or not nb:
        return MergeDecision(False, "empty")
    if na == nb:
        return MergeDecision(True, "exact", 100.0)

    ta, tb = name_tokens(a), name_tokens(b)
    if not ta or not tb:
        return MergeDecision(False, "no-tokens")

    # Names that differ in their numbers are different things, however similar
    # the letters. ratio("interstate 35", "interstate 75") is ~92 -- above any
    # usable threshold -- yet they are different highways. Same for
    # "Progress M-15" vs "Progress M-17" and for regnal numbers.
    def numerics(norm: str) -> list[str]:
        """Digits, alphanumeric codes and roman numerals all distinguish.

        Whole alphanumeric tokens are compared, not bare digit runs: "Progress
        70" and "Progress 70P" both contain "70", so a digits-only check
        merged two different spacecraft.
        """
        toks = norm.split()
        return (sorted(t for t in toks if any(ch.isdigit() for ch in t))
                + sorted(t for t in toks if t in ROMAN))

    if numerics(na) != numerics(nb):
        return MergeDecision(False, "numeric-mismatch", float(fuzz.ratio(na, nb)))

    # A distinguishing word present on one side only splits the entities.
    da = {x for x in na.split() if x in DISTINGUISHERS}
    db = {x for x in nb.split() if x in DISTINGUISHERS}
    if da != db:
        return MergeDecision(False, "distinguisher-mismatch", float(fuzz.ratio(na, nb)))

    # Generational suffixes identify: "George Wilson Jr" is not "George Wilson Sr".
    ga = {x for x in na.split() if x in GENERATIONAL}
    gb = {x for x in nb.split() if x in GENERATIONAL}
    if ga and gb and ga != gb:
        return MergeDecision(False, "generation-mismatch", float(fuzz.ratio(na, nb)))

    # Dates are never fuzzy-merged. "february 2 2013" and "february 2002"
    # score highly on any string metric and are completely different dates.
    # Only exact equality (handled above) merges a DATE.
    if etype is EntityType.DATE:
        return MergeDecision(False, "date-exact-only", float(fuzz.ratio(na, nb)))

    if etype is EntityType.PERSON:
        sa, sb = surname(a), surname(b)
        # A shared surname is the anchor. Without it, "John Smith" and
        # "John Brown" would merge on their given name alone.
        if sa and sa == sb and len(sa) >= min_surname_len:
            short, long = (ta, tb) if len(ta) <= len(tb) else (tb, ta)
            # The shorter name must carry at least a given name AND a surname.
            # "King James I" strips to the single token "james", which would
            # otherwise match Kevin James, LeBron James and E. L. James alike.
            if len(short) >= 2 and set(short).issubset(set(long)):
                return MergeDecision(True, "person-expansion", 100.0)
            # "Johnny McDaid" vs "John Johnny McDaid": shared surname plus a
            # shared GIVEN NAME. The shared token must be a real name, not an
            # occupational word -- "Town Marshal Morgan Earp" and "Deputy
            # Marshal Virgil Earp" share "town" and "marshal" but are two
            # different men. Long token lists are titles, not names, so they
            # are excluded too.
            shared = {x for x in set(short[:-1]) & set(long[:-1])
                      if len(x) >= 3 and x not in ROLE_NOISE}
            if shared and len(short) <= 4 and len(long) <= 5:
                return MergeDecision(True, "person-shared-given", 95.0)
        # A lone distinctive surname attaching to a full name:
        # "Musschenbroek" ~ "Pieter van Musschenbroek".
        #
        # The other side must be a FULL name (2+ tokens). When both reduce to
        # one token they are both ambiguous: "King George III" and "Prince
        # George" both strip to "george" and are different people. The length
        # floor of 8 keeps common given names (george, charles, james) out;
        # genuine distinctive surnames like "musschenbroek" clear it easily.
        if len(ta) == 1 and len(tb) >= 2 and len(ta[0]) >= 8 and ta[0] == sb:
            return MergeDecision(True, "person-surname-only", 90.0)
        if len(tb) == 1 and len(ta) >= 2 and len(tb[0]) >= 8 and tb[0] == sa:
            return MergeDecision(True, "person-surname-only", 90.0)
        return MergeDecision(False, "person-no-match",
                             float(fuzz.ratio(na, nb)))

    # Non-person: `ratio` is deliberately used instead of `token_set_ratio`.
    # ratio("ipswich", "ipswich town") is ~70 and is correctly rejected,
    # whereas token_set_ratio would score it 100.
    score = float(fuzz.ratio(na, nb))
    if etype in SUBSET_UNSAFE and (set(ta) < set(tb) or set(tb) < set(ta)):
        return MergeDecision(False, "subset-unsafe", score)
    if score >= fuzz_threshold:
        return MergeDecision(True, "fuzzy", score)
    return MergeDecision(False, "below-threshold", score)


def blocking_key(name: str, etype: EntityType) -> str:
    """Cheap key that co-locates plausible matches.

    10,208 names is 52 million pairs if compared exhaustively. Blocking makes
    it tractable: candidates must agree on this key before being scored.

    PERSON blocks on surname, because every merge rule for people requires a
    shared surname anyway -- so the block never hides a merge the rules would
    have made. Other types block on their first token, which is where their
    distinguishing word almost always sits.
    """
    if etype is EntityType.PERSON:
        return f"P:{surname(name)}"
    toks = name_tokens(name)
    return f"{etype.value[0]}:{toks[0] if toks else ''}"


class _Union:
    """Union-find, so aliases merge transitively: if A~B and B~C then A, B and
    C are one entity even when A and C were never compared directly."""

    def __init__(self) -> None:
        self.parent: dict[str, str] = {}

    def find(self, x: str) -> str:
        self.parent.setdefault(x, x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra


@dataclass
class Cluster:
    canonical: str
    members: set[str] = field(default_factory=set)
    etype: EntityType | None = None
    chunk_ids: set[str] = field(default_factory=set)
    generic: bool = False


def resolve(
    mentions: list[tuple[str, EntityType, str]],
    generic_doc_freq: int = 25,
    **decide_kwargs,
) -> dict[str, Cluster]:
    """Cluster (name, type, chunk_id) mentions into entities.

    `generic_doc_freq` flags -- but never deletes -- entities appearing in more
    chunks than this. On the earlier graph the most-shared "entities" were
    `american` (45 chunks), `united states` (42) and bare years. Traversing
    through those connects unrelated things, so Phase 5 needs to know which
    nodes are too generic to be a meaningful bridge. Deleting them would also
    destroy real relations, so the flag is advisory.
    """
    by_block: dict[str, set[str]] = {}
    types: dict[str, EntityType] = {}
    chunks: dict[str, set[str]] = {}

    for name, etype, chunk_id in mentions:
        norm = normalize_name(name)
        if not norm:
            continue
        key = f"{etype.value}|{norm}"
        types[key] = etype
        chunks.setdefault(key, set()).add(chunk_id)
        by_block.setdefault(f"{etype.value}|{blocking_key(name, etype)}", set()).add(key)

    uf = _Union()
    for block in by_block.values():
        items = sorted(block)
        for i, a in enumerate(items):
            for b in items[i + 1:]:
                na, nb = a.split("|", 1)[1], b.split("|", 1)[1]
                if decide(na, nb, types[a], **decide_kwargs).merge:
                    uf.union(a, b)

    clusters: dict[str, Cluster] = {}
    for key in types:
        root = uf.find(key)
        c = clusters.setdefault(root, Cluster(canonical="", etype=types[root]))
        c.members.add(key.split("|", 1)[1])
        c.chunk_ids |= chunks[key]

    for c in clusters.values():
        # Canonical = longest surface form: it carries the most information
        # ("harry lillis bing crosby" over "bing crosby"), and is stable
        # regardless of which member happened to be seen first.
        c.canonical = max(sorted(c.members), key=len)
        c.generic = len(c.chunk_ids) > generic_doc_freq
    return clusters
