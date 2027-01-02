"""Offline policy adapter. Preserve the raw reader's audit and the reference policy."""

if __package__:
    from .p07a_policy import app
else:
    from p07a_policy import app


def prioritize(table):
    """The reference keeps the last row per workload. Change only those slots."""
    lines = table.splitlines()
    groups = {}
    for index, line in enumerate(lines[1:], 1):
        fields = line.split()
        if len(fields) < 3:
            continue
        name, ready, state = fields[:3]
        counts = ready.split("/")
        unready = len(counts) == 2 and counts[0] != counts[1]
        priority = (state != "Running", unready, name)
        groups.setdefault(app(name), []).append((index, priority, line))
    for group in groups.values():
        if len(group) < 2:
            continue
        for original, replacement in zip(
            group, sorted(group, key=lambda item: item[1]), strict=True
        ):
            lines[original[0]] = replacement[2]
    return "\n".join(lines)


class ReplicaView:
    def __init__(self, reader):
        self.reader = reader
        self.steps = []

    def __call__(self, tool, **kwargs):
        value = self.reader(tool, **kwargs)
        if tool == "GetResources" and kwargs.get("resource_type") == "pods":
            value = prioritize(value)
        self.steps.append({**self.reader.steps[-1], "observation": value})
        return value
