"""Single printable shadow slip and a verifiable, ordered two-event trail."""

from hashlib import sha256
from html import escape
import json
from pathlib import Path

from .adapter import ASOF, PUBLIC


def digest(data):
    return sha256(
        json.dumps(
            data,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
        ).encode()
    ).hexdigest()


def ticket(mode, results):
    events = []
    previous = "0" * 64
    for name, result in zip(("dirty", "clean"), results, strict=True):
        event = dict(
            sample=name,
            source=PUBLIC[name],
            asof=ASOF,
            model="V24_LEAN",
            mode=mode,
            previous=previous,
            **result,
        )
        previous = digest(event)
        events.append(dict(event, hash=previous))
    return dict(version=1, events=events, head=previous)


def render(data):
    lines = ["Phiếu đối soát • V24 LEAN", "MÔ PHỎNG  /  SHADOW  /  KHÓA THỰC THI"]
    for e in data["events"]:
        lines.append(f"{e['sample']} · {e['status']} · {e['reason']} · {e['mode']}")
        if e["risk"] is None:
            lines.append("Dừng trước bước tính dự phòng. Chuyển kiểm tra.")
        else:
            r = e["risk"]
            lines.append(
                f"Dự phòng {r['reserve']} triệu đồng · P(thiếu) {r['probability']:.4%}"
            )
    lines.extend(
        [
            f"Mốc quyết định {ASOF} · UTC",
            "Chỉ ước tính cho hồ sơ mẫu. Không phát lệnh thanh toán.",
            data["head"],
        ]
    )
    return "\n".join(lines)


def formats(data):
    lines = render(data).splitlines()
    md = "# " + lines[0] + "\n\n" + "\n\n".join(lines[1:]) + "\n"
    html = """<!doctype html><html lang="vi"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Phiếu đối soát V24 LEAN</title>
<style>
@page{size:A4;margin:18mm}
body{font:16px/1.45 system-ui;color:#13354b;margin:5vw auto;max-width:690px;padding:18px}
h1{border-top:6px solid #08796f;padding-top:15px;font-size:27px}
p:nth-child(2){color:#08796f;font-weight:700;letter-spacing:1px;font-size:13px}
p:nth-child(3),p:nth-child(5){background:#fff0ea;color:#822c05;font-weight:700;padding:12px}
p:nth-child(5){background:#e3f7f1;color:#07554b}
p:last-child{font:12px monospace;overflow-wrap:anywhere}
@media print{body{margin:0;padding:0}main{break-inside:avoid}}
</style><main>"""
    html += (
        "<h1>"
        + escape(lines[0])
        + "</h1>"
        + "".join("<p>" + escape(line) + "</p>" for line in lines[1:])
    )
    return {
        "md": md,
        "html": html + "</main></html>\n",
        "json": json.dumps(data, indent=2) + "\n",
    }


def export(folder, data):
    for ext, text in formats(data).items():
        (folder / ("ticket." + ext)).write_text(text, encoding="utf8")


def verify_ticket(folder: Path, cli, head):
    data = json.loads((folder / "ticket.json").read_text())
    previous = "0" * 64
    for e, name in zip(data["events"], ("dirty", "clean"), strict=True):
        if (
            e["sample"] != name
            or e["source"] != PUBLIC[name]
            or e["previous"] != previous
            or e["execution"] is not False
            or e["hash"] != digest({k: v for k, v in e.items() if k != "hash"})
        ):
            raise ValueError("Invalid event")
        previous = e["hash"]
    if previous != head or previous != data["head"] or render(data) != cli:
        raise ValueError("Receipt mismatch")
    if any(
        (folder / ("ticket." + ext)).read_text() != text
        for ext, text in formats(data).items()
    ):
        raise ValueError("Export mismatch")
