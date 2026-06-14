"""Single-tape deterministic Turing machine engine."""

from __future__ import annotations

from dataclasses import dataclass
import argparse
import json
from pathlib import Path
from typing import Any, Iterable


Move = str


@dataclass(frozen=True)
class Configuration:
    """A snapshot of one machine configuration."""

    state: str
    tape: str
    head_position: int


@dataclass(frozen=True)
class RunResult:
    """Result returned by a Turing machine run."""

    accepted: bool
    reason: str
    final_tape: str
    steps: int
    history: list[Configuration]


@dataclass(frozen=True)
class Transition:
    """A deterministic transition rule."""

    state: str
    read: str
    next_state: str
    write: str
    move: Move


class Tape:
    """Sparse tape with a visible blank symbol."""

    def __init__(self, input_string: str = "", blank: str = "B") -> None:
        if len(blank) != 1:
            raise ValueError("blank must be a single character")
        self.blank = blank
        self._cells: dict[int, str] = {
            index: symbol for index, symbol in enumerate(input_string)
        }

    def read(self, position: int) -> str:
        """Return the symbol at ``position``."""

        return self._cells.get(position, self.blank)

    def write(self, position: int, symbol: str) -> None:
        """Write ``symbol`` at ``position``."""

        if len(symbol) != 1:
            raise ValueError("write symbol must be a single character")
        if symbol == self.blank:
            self._cells.pop(position, None)
        else:
            self._cells[position] = symbol

    def render(self, head_position: int | None = None) -> str:
        """Return a compact string representation of the non-blank tape."""

        positions = set(self._cells)
        if head_position is not None:
            positions.add(head_position)
        if not positions:
            text = self.blank
            return f"[{text}]" if head_position == 0 else text

        start = min(0, min(positions))
        end = max(max(positions), head_position or 0)
        chars: list[str] = []
        for position in range(start, end + 1):
            symbol = self.read(position)
            chars.append(f"[{symbol}]" if position == head_position else symbol)
        return "".join(chars)

    def contents(self) -> str:
        """Return tape contents between the first and last non-blank cell."""

        non_blank = [position for position, value in self._cells.items() if value != self.blank]
        if not non_blank:
            return self.blank
        start = min(non_blank)
        end = max(non_blank)
        return "".join(self.read(position) for position in range(start, end + 1))


class SingleTapeTM:
    """Deterministic single-tape Turing machine."""

    def __init__(
        self,
        *,
        name: str,
        states: Iterable[str],
        input_alphabet: Iterable[str],
        tape_alphabet: Iterable[str],
        blank: str,
        start_state: str,
        accept_states: Iterable[str],
        reject_states: Iterable[str],
        transitions: Iterable[Transition],
        description: str = "",
    ) -> None:
        self.name = name
        self.description = description
        self.states = set(states)
        self.input_alphabet = set(input_alphabet)
        self.tape_alphabet = set(tape_alphabet)
        self.blank = blank
        self.start_state = start_state
        self.accept_states = set(accept_states)
        self.reject_states = set(reject_states)
        self.transitions = self._index_transitions(transitions)
        self._validate()

    @classmethod
    def from_yaml(cls, path: str | Path) -> "SingleTapeTM":
        """Load a machine definition from YAML or JSON-compatible YAML."""

        data = _load_mapping(Path(path))
        required = [
            "name",
            "states",
            "input_alphabet",
            "tape_alphabet",
            "blank",
            "start_state",
            "accept_states",
            "reject_states",
            "transitions",
        ]
        missing = [key for key in required if key not in data]
        if missing:
            raise ValueError(f"missing required field(s): {', '.join(missing)}")

        transitions = [
            Transition(
                state=item["state"],
                read=item["read"],
                next_state=item["next"],
                write=item["write"],
                move=item["move"],
            )
            for item in data["transitions"]
        ]
        return cls(
            name=data["name"],
            description=data.get("description", ""),
            states=data["states"],
            input_alphabet=data["input_alphabet"],
            tape_alphabet=data["tape_alphabet"],
            blank=data["blank"],
            start_state=data["start_state"],
            accept_states=data["accept_states"],
            reject_states=data["reject_states"],
            transitions=transitions,
        )

    def run(
        self,
        input_string: str,
        max_steps: int = 1000,
        verbose: bool = False,
    ) -> RunResult:
        """Run the machine on ``input_string``."""

        if max_steps < 0:
            raise ValueError("max_steps must be non-negative")
        illegal = sorted(set(input_string) - self.input_alphabet)
        if illegal:
            raise ValueError(f"input contains symbols outside input_alphabet: {illegal}")
        tape = Tape(input_string, self.blank)
        state = self.start_state
        head = 0
        history = [Configuration(state, tape.contents(), head)]

        for step in range(max_steps + 1):
            if state in self.accept_states:
                return RunResult(True, "accept", tape.contents(), step, history)
            if state in self.reject_states:
                return RunResult(False, "reject", tape.contents(), step, history)
            if step == max_steps:
                return RunResult(False, "timeout", tape.contents(), step, history)
            read = tape.read(head)
            transition = self.transitions.get((state, read))
            if transition is None:
                return RunResult(False, "no_transition", tape.contents(), step, history)

            tape.write(head, transition.write)
            head += _move_delta(transition.move)
            state = transition.next_state
            if verbose:
                print(
                    f"Adım {step} | Durum: {transition.state} | "
                    f"Şerit: {tape.render(head)} | Hareket: {transition.move}"
                )
            history.append(Configuration(state, tape.contents(), head))

        return RunResult(False, "timeout", tape.contents(), max_steps, history)

    def _index_transitions(
        self, transitions: Iterable[Transition]
    ) -> dict[tuple[str, str], Transition]:
        table: dict[tuple[str, str], Transition] = {}
        for transition in transitions:
            key = (transition.state, transition.read)
            if key in table:
                raise ValueError(f"duplicate transition for state/read: {key}")
            table[key] = transition
        return table

    def _validate(self) -> None:
        if len(self.blank) != 1:
            raise ValueError("blank must be a single character")
        if self.blank not in self.tape_alphabet:
            raise ValueError("blank must be in tape_alphabet")
        if self.start_state not in self.states:
            raise ValueError("start_state must be listed in states")
        for state in self.accept_states | self.reject_states:
            if state not in self.states:
                raise ValueError(f"halting state is not listed in states: {state}")
        for transition in self.transitions.values():
            if transition.state not in self.states or transition.next_state not in self.states:
                raise ValueError(f"transition uses unknown state: {transition}")
            if transition.read not in self.tape_alphabet or transition.write not in self.tape_alphabet:
                raise ValueError(f"transition uses symbol outside tape_alphabet: {transition}")
            if transition.move not in {"L", "R", "S"}:
                raise ValueError(f"invalid move {transition.move!r}; use L, R, or S")


TuringMachine = SingleTapeTM


def _move_delta(move: Move) -> int:
    return {"L": -1, "R": 1, "S": 0}[move]


def _load_mapping(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore
    except ModuleNotFoundError:
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "PyYAML is not installed and this file is not JSON-compatible YAML"
            ) from exc
    else:
        data = yaml.safe_load(text)
    if not isinstance(data, dict):
        raise ValueError("machine definition must be a mapping")
    return data


def main(argv: list[str] | None = None) -> int:
    """Run a machine from the command line."""

    parser = argparse.ArgumentParser(prog="turinglab")
    parser.add_argument("machine", help="Path to a machine YAML file")
    parser.add_argument("input", help="Input string")
    parser.add_argument("--max-steps", type=int, default=1000)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)

    tm = SingleTapeTM.from_yaml(args.machine)
    result = tm.run(args.input, max_steps=args.max_steps, verbose=args.verbose)
    print(f"machine: {tm.name}")
    print(f"accepted: {result.accepted}")
    print(f"reason: {result.reason}")
    print(f"final_tape: {result.final_tape}")
    print(f"steps: {result.steps}")
    return 0 if result.accepted else 1


if __name__ == "__main__":
    raise SystemExit(main())
