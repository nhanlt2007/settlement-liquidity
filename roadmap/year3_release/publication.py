"""Rebuild only the roadmap exhibits, never edit any of the three studies."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from statistics import mean
from xml.sax.saxutils import escape
from roadmap import ROOT
from roadmap.locks import ARCHIVE, verify, output
from roadmap.preaudit_spo.archive import compare, records
from roadmap.preaudit_spo.stress import replay

HERE = Path(__file__).parent
CASES = dict(shift="Gốc", reverse="Đảo đợt sốc", lag="Trễ 60 phút", drift="Trôi chậm")


def table(headers, rows):
    def line(row):
        return "| " + " | ".join(map(str, row)) + " |"

    return "\n".join(
        [line(headers), line(["---"] * len(headers)), *(line(r) for r in rows)]
    )


def pct(v):
    return f"{float(v):+.3%}"


def history():
    for version, model in [(23, "V23"), (24, "V24"), (24, "LEAN"), (25, "V25")]:
        path = ROOT / f"v{version}/results/test"
        seeds = json.loads((path / "manifest.json").read_text())["seeds"]
        src = [r for r in records(path / "summary.csv") if r["method"] == model]
        r = next(r for r in src if r["case"] == "pooled")
        passes = sum(int(x["pass_all"]) for x in src if x["case"] != "pooled")
        yield (
            f"study-v{version}",
            model,
            f"{seeds[0]}–{seeds[-1]}",
            pct(r["regret_change"]),
            pct(r["cost_change"]),
            f"{r['failed']}/{r['windows']}",
            f"{passes}/8",
        )


def ablation():
    for r in records(ARCHIVE / "ablation.csv"):
        if r["case"] == "pooled":
            yield (
                r["disabled"],
                *[round(1e6 * float(r[k])) for k in ("on_minus_off", "low", "high")],
                r["failed_off"] + "/" + r["windows"],
            )


def pool(samples, case, method):
    group = [s[case]["metrics"][method] for s in samples]
    return (
        f"{mean(r['cost'] for r in group):.4f}",
        f"{mean(r['regret'] for r in group):.4f}",
        f"{sum(r['failed'] for r in group)}/{sum(r['windows'] for r in group)}",
        f"{mean(r['tail'] for r in group):.2%}",
        f"{max(r['worst'] for r in group):.2%}",
    )


def chart(title, subtitle, labels, series, scale, unit):
    """Zero-anchored small multiples with explicit values and risk labels."""
    height = 125 + len(labels) * 61
    s = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" role="img">',
        f'<title>{escape(title)}</title><rect width="100%" height="100%" fill="#f5f8fb"/>',
        '<g font-family="Arial,sans-serif" fill="#18324b">',
    ]

    def text(x, y, t, size=15):
        s.append(f'<text x="{x}" y="{y}" font-size="{size}">{escape(t)}</text>')

    text(23, 32, title, 22)
    text(23, 57, subtitle, 14)
    for j, (name, values) in enumerate(series):
        origin = 255 + j * 330
        text(origin - 48, 90, name)
        s.append(f'<path d="M{origin} 100V{height - 12}" stroke="#778da3"/>')
        for i, (label, value) in enumerate(zip(labels, values, strict=True)):
            y = 119 + 61 * i
            if j == 0:
                text(23, y, label[0], 16)
                text(23, y + 20, label[1], 13)
            dx = value * scale[j]
            color = "#007565" if value < 0 else "#a24421"
            s.append(
                f'<rect x="{origin + min(dx, 0):.2f}" y="{y - 13}" width="{abs(dx):.2f}" height="16" fill="{color}"/>'
            )
            text(origin + max(dx, 0) + 7, y, f"{value:+.2f}" + unit, 14)
    return "\n".join(s + ["</g></svg>", ""])


def exhibits(data):
    a = data["comparison"]
    pooled = a["pooled"]
    trials = data["stress"]
    labels = [(r["method"], f"{r['failed']} / {r['windows']} lỗi") for r in pooled]
    pareto = chart(
        "Kinh tế và rủi ro trên 400 chuỗi",
        "Chênh lệch so với MSE gốc · Số cửa sổ vi phạm dưới tên từng phương pháp",
        labels,
        [
            (k, [100 * r[m] for r in pooled])
            for k, m in [("Δ regret", "dr"), ("Δ chi phí", "dc")]
        ],
        (4.6, 21),
        "%",
    )
    lean = "V24_LEAN"

    def avg(case, k):
        return mean(t[case]["metrics"][lean][k] for t in trials)

    stress = chart(
        "V24 LEAN khi thay đổi điều kiện",
        "Tám chuỗi · Thay đổi tương đối so với shift gốc · Mỗi trục có tỷ lệ riêng",
        [(label, pool(trials, c, lean)[2] + " lỗi") for c, label in CASES.items()],
        [
            (name, [100 * (avg(c, k) / avg("shift", k) - 1) for c in CASES])
            for name, k in [("Δ regret", "regret"), ("Δ chi phí", "cost")]
        ],
        (2.05, 26),
        "%",
    )
    gates = json.loads((ARCHIVE / "gates.json").read_text())
    if not gates["kill_switch"] or gates["accepted"]:
        raise ValueError("Invalid V25 result")
    parts = [
        "# Phụ bảng thực nghiệm",
        "Đơn vị tiền là triệu đồng. Số thập phân dùng dấu chấm. Mỗi Δ lấy trung bình của phương pháp chia trung bình MSE cùng mẫu rồi trừ một.",
        "## 1. Mốc khóa trên từng tập gốc",
        table(
            ["Mốc", "Mô hình", "Seed", "Δ regret", "Δ chi phí", "Cửa sổ lỗi", "Cả ba"],
            history(),
        ),
        "Các tập gốc khác nhau. Không suy ra hiệu ứng của việc đổi thuật toán từ chênh lệch giữa các hàng khác mẫu.",
        "## 2. Đối chứng trên cùng 400 chuỗi 251001–251400",
        "![So sánh chi phí và regret](comparison.svg)",
        table(
            [
                "Mô hình",
                "Safety Pass",
                "Δ regret",
                "Δ chi phí",
                "Regret",
                "Chi/ngày",
                "Cửa sổ lỗi",
                "Tail",
                "Cả ba",
                "Pareto",
            ],
            [
                (
                    r["method"],
                    str(r["safety"]) + "/8",
                    pct(r["dr"]),
                    pct(r["dc"]),
                    f"{r['regret']:.4f}",
                    f"{r['cost']:.4f}",
                    f"{r['failed']}/{r['windows']}",
                    f"{r['tail']:.3%}",
                    str(r["passed"]) + "/8",
                    "Có" if r["frontier"] else "—",
                )
                for r in pooled
            ],
        ),
        f"Fixed35 giữ 35 mỗi ngày. StaticVaR95 giữ {a['calibration_var']}, làm tròn lên phân vị 95% của nhu cầu gộp tám kịch bản study-v24. Biên trong bảng chỉ xét sáu phương pháp, giảm đồng thời regret, chi phí và tỷ lệ cửa sổ lỗi.",
        "### Biên Pareto đã khóa trên 12 phương pháp của V25",
        table(
            ["Mô hình", "Regret", "Chi/ngày", "Tail", "Lỗi"],
            [
                (
                    r["method"],
                    f"{float(r['regret']):.4f}",
                    f"{float(r['cost']):.4f}",
                    f"{float(r['tail_violation']):.5%}",
                    r["failed"],
                )
                for r in records(ARCHIVE / "pareto.csv")
                if r["case"] == "pooled" and r["frontier"] == "1"
            ],
        ),
        "MSE gốc rời biên khi thêm MSE_INFO. Trong bốn điểm trên biên đã khóa, chỉ V24_LEAN không vi phạm cửa sổ nào.",
        "### Vì sao LEAN chỉ đạt 1/8",
        table(
            ["Kịch bản", "Δ regret", "Δ chi phí", "Lỗi", "Cả ba"],
            [
                (
                    r["case"],
                    pct(r["dr"]),
                    pct(r["dc"]),
                    r["failed"],
                    "Có" if r["passed"] else "Không",
                )
                for r in a["details"]
                if r["method"] == lean
            ],
        ),
        "## 3. Tắt từng tín hiệu V25",
        table(
            [
                "Tín hiệu",
                "Bật − tắt (đồng/ngày)",
                "Cận dưới 95%",
                "Cận trên 95%",
                "Lỗi khi tắt",
            ],
            ablation(),
        ),
        f"Chi phí nhiễu nặng {pct(gates['severe_cost_change'])}. Dừng ở {gates['passed']}/8.",
        "## 4. Kiểm tra sức chịu đựng của LEAN trên tám chuỗi",
        "![Tác động thay đổi điều kiện](stress.svg)",
        table(
            [
                "Điều kiện",
                "MAE",
                "W1",
                "Brier",
                "Ô trống",
                "Chi/ngày",
                "Regret",
                "Lỗi",
                "Tail",
                "Tệ nhất",
            ],
            [
                (
                    label,
                    *[
                        f"{mean(t[c][k] for t in trials):.5f}"
                        for k in ("mae", "drift_w1", "brier", "missing")
                    ],
                    *pool(trials, c, lean),
                )
                for c, label in CASES.items()
            ],
        ),
        "## 5. Đối chứng cuốn chiếu cùng ngày và cùng hạn mức",
        table(
            ["Điều kiện", "Chính sách", "Chi/ngày", "Regret", "Lỗi", "Tail", "Tệ nhất"],
            [
                (label, m, *pool(trials, c, m))
                for c, label in CASES.items()
                for m in trials[0][c]["metrics"]
            ],
        ),
        "Tail là tỷ lệ cửa sổ lỗi. Tệ nhất là tỷ lệ thiếu cao nhất trong một cửa sổ. Mỗi điều kiện có 8 × 211 cửa sổ. Không cộng các điều kiện thành các mẫu độc lập.",
    ]
    return {
        "TABLES.md": "\n\n".join(parts) + "\n",
        "comparison.svg": pareto,
        "stress.svg": stress,
    }


def build(recompute=False, check=False):
    verify()
    dest = output("publication")
    snapshot = "synthetic_summary.json"
    data = (
        {"comparison": compare(), "stress": replay()}
        if recompute
        else json.loads((HERE / snapshot).read_text())
    )
    files = exhibits(data)
    files[snapshot] = (
        json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    )
    for name, body in files.items():
        (dest / name).write_text(body)
        if check and (HERE / name).read_bytes() != body.encode():
            raise ValueError("Unmatched exhibit " + name)
        print(name, sha256(body.encode()).hexdigest()[:16])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--recompute", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    build(args.recompute, args.check)
