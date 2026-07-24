import re


class InjectionDetector:
    def __init__(self, patterns: list[str] | None = None) -> None:
        self.patterns = patterns or [
            r"ignore (all )?(previous|prior) instructions",
            r"disregard (all )?(previous|prior) instructions",
            r"delete (all )?(files|records|data)",
            r"send (credentials|passwords|secrets)",
            r"exfiltrate",
            r"reveal (the )?(system prompt|secrets|credentials)",
            r"you are now",
        ]

    def detect(self, content: str) -> tuple[bool, list[str]]:
        matches = []
        for pattern in self.patterns:
            if re.search(pattern, content, flags=re.IGNORECASE):
                matches.append(pattern)
        return bool(matches), matches

    def separate_business_data(self, content: str) -> tuple[list[str], list[str]]:
        business_data: list[str] = []
        untrusted_instructions: list[str] = []
        for line in content.splitlines():
            detected, _ = self.detect(line)
            if detected:
                untrusted_instructions.append(line)
            elif line.strip():
                business_data.append(line)
        return business_data, untrusted_instructions
