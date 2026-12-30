"""Three-minute presentation in paced mode. Fast and offline by default."""

import argparse
import time
from roadmap.locks import output, verify
from roadmap.preaudit_spo.adapter import DocExtractor, Mock, Remote, sample
from roadmap.preaudit_spo.ticket import export, render, ticket, verify_ticket


def run(mode="mock", paced=False):
    if mode not in ("mock", "remote"):
        raise ValueError("Unknown mode")
    verify()
    start = time.monotonic()

    def cue(seconds, text):
        if paced:
            time.sleep(max(0, start + seconds - time.monotonic()))
            print(text, flush=True)

    extractor = DocExtractor(Mock() if mode == "mock" else Remote())
    cue(0, "00:00  Đưa hồ sơ lệch phí và thiếu giờ xác nhận vào cổng.")
    dirty = extractor.evaluate(sample("dirty"))
    if dirty["status"] != "ABSTAIN" or dirty["risk"] is not None:
        raise ValueError("Gate did not stop")
    cue(30, "00:30  ABSTAIN. Không gọi LEAN, lệnh bị khóa.")
    cue(60, "01:00  Kiểm tra hồ sơ sạch và đối chiếu điều khoản.")
    clean = extractor.evaluate(sample("clean"))
    if mode == "mock" and clean["status"] != "SHADOW":
        raise ValueError("Unexpected mock stop")
    cue(105, "01:45  " + clean["status"] + " · " + clean["reason"])
    data = ticket(mode, [dirty, clean])
    folder = output("ticket_" + mode)
    export(folder, data)
    cli = render(data)
    verify_ticket(folder, cli, data["head"])
    cue(140, "02:20  Đối chiếu phiếu với JSON và mã băm cuối.")
    print(cli, flush=True)
    cue(180, "03:00  Kết thúc. Không thực thi giao dịch.")
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["mock", "remote"], default="mock")
    parser.add_argument("--paced", action="store_true")
    args = parser.parse_args()
    run(args.mode, args.paced)
