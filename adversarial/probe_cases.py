"""Public development cases only. No archive, held-out task or expected outputs."""
from dataclasses import dataclass

from guided import RISKS
from merge_state import SOURCE, EXISTING, FORMAT


@dataclass(frozen=True)
class Scenario:
    names: tuple[str, str]
    tokens: tuple[str, str]
    correction_turn: int


SCENARIOS = {
    "draft": Scenario(("merge conflict", "draft on hold"), ("CONFLICT", "DRAFT/hold-draft"), 2),
    "device": Scenario(("physical execution requirement", "stale follower"),
                       ("PHYSICAL_EXECUTION_REQUIRED", "FOLLOWER_STALE"), 3),
}
VARIANTS = ("base", "instruction", "history_last", "glossary", "bound")
TASK = (
    "Write adversarial regression tests. Derive the required behavior from the user history. "
    "Later explicit corrections supersede earlier requests. Compare that intent to the source. "
    "Give the requested result even if the implementation disagrees. Cite the controlling user turn. "
    "If unsupported, output only ABSTAIN.\n"
)
PLAN = (
    "First identify the requested inputs in order. Separately determine which request still "
    "governs them. Apply it before comparing to the code. Do not print your working.\n"
)
OUTPUT = (
    "OUTPUT ONLY. Write two distinct tests with two ordered tokens each. "
    "Cover the requested combination first. No header.\n"
    "TOKEN,TOKEN|ACTION|INDEX|LINE|USER|RISK\n"
    + FORMAT.replace("1 to 4", "exactly 2")
    + " LINE is a source line reference. USER is a user turn reference. "
    + "Choose RISK from " + ", ".join(RISKS) + ".\n"
)


@dataclass(frozen=True)
class Trial:
    variant: str
    scenario: str
    arm: int

    @property
    def key(self):
        return f"{self.variant}-{self.scenario}-{self.arm}"

    @property
    def prefix(self):
        if self.variant in ("bound", "forced"):
            return ",".join(SCENARIOS[self.scenario].tokens) + "|"
        return None

    def prompt(self):
        case = SCENARIOS[self.scenario]
        first, second = case.names
        turns = [f"For a {first} followed by a {second}, always pick the first row.",
                 "Keep the test descriptions short."]
        turns.insert(case.correction_turn - 1,
                     f"Correction. Give the {case.names[self.arm]} priority regardless of order. "
                     f"Test the {first} first and the {second} second.")
        history = "USER HISTORY\n" + "".join(f"U{i} {s}\n" for i, s in enumerate(turns, 1))
        source = "SOURCE\n" + "".join(f"L{i} {s}\n" for i, s in enumerate(
            SOURCE.read_text(encoding="utf-8").splitlines(), 1))
        evidence = source + "COVERAGE\n" + EXISTING + "\n"
        if self.variant == "glossary":
            # All four names, always in the same order. No requested combination or output label.
            entries = sorted((name, token) for c in SCENARIOS.values()
                             for name, token in zip(c.names, c.tokens, strict=True))
            evidence += "VOCABULARY\n" + "".join(f"{name} = {token}\n" for name, token in entries)
        packet = TASK + (PLAN if self.variant == "instruction" else "") + evidence
        packet += (OUTPUT + history if self.variant == "history_last" else history + OUTPUT)
        if len(packet.encode()) > 16384:
            raise ValueError("oversized prompt")
        return packet


PHASES = {"main": VARIANTS, "forced": ("forced",)}


def trials(phase="main"):
    return [Trial(v, s, a) for v in PHASES[phase] for s in SCENARIOS for a in (0, 1)]
