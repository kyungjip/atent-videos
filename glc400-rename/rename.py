#!/usr/bin/env python3
"""
GLC 400 촬영본 일괄 이름 바꾸기 (맥/윈도우 공용, Python 3 필요)

사용법
  1) mapping.tsv 를 같은 폴더에 둔다. (원본파일명 <TAB> 새이름)
  2) 먼저 미리보기:      python3 rename.py --dir "/Volumes/SSD/ATENT/videos/GLC400"
  3) 실제 적용:          python3 rename.py --dir "/Volumes/SSD/ATENT/videos/GLC400" --apply

안전장치
  - 기본은 미리보기(DRY RUN). --apply 를 붙여야 실제로 바뀐다.
  - 원본이 없거나, 새 이름이 이미 있으면 건너뛴다(덮어쓰지 않음).
  - 바꾼 내역은 같은 폴더의 rename-log.txt 에 남는다(되돌릴 때 참고).
  - 파일명만 바꾸고 내용·화질·순서는 건드리지 않는다.
"""
import argparse
import csv
import os
import sys
from datetime import datetime

LOG_NAME = "rename-log.txt"


def read_mapping(path):
    pairs = []
    with open(path, "r", encoding="utf-8-sig") as f:
        for lineNo, raw in enumerate(f, 1):
            line = raw.rstrip("\n").rstrip("\r")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                parts = [p.strip() for p in line.split("|", 1)]
            if len(parts) < 2:
                print(f"[SKIP] {lineNo}행: 탭(TAB) 구분이 없습니다 -> {line}")
                continue
            src, dst = parts[0].strip(), parts[1].strip()
            if not src or not dst:
                continue
            pairs.append((src, dst))
    return pairs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, help="영상이 들어 있는 폴더 경로")
    ap.add_argument("--map", default=None, help="mapping.tsv 경로 (기본: 이 스크립트 옆)")
    ap.add_argument("--apply", action="store_true", help="실제로 이름을 바꿉니다")
    args = ap.parse_args()

    target = os.path.expanduser(args.dir)
    if not os.path.isdir(target):
        sys.exit(f"[STOP] 폴더를 찾을 수 없습니다: {target}")

    mapPath = args.map or os.path.join(os.path.dirname(os.path.abspath(__file__)), "mapping.tsv")
    if not os.path.isfile(mapPath):
        sys.exit(f"[STOP] 매핑 파일이 없습니다: {mapPath}")

    pairs = read_mapping(mapPath)
    if not pairs:
        sys.exit("[STOP] 매핑 파일이 비어 있습니다.")

    existing = set(os.listdir(target))
    plan, missing, conflict = [], [], []
    for src, dst in pairs:
        if src not in existing:
            missing.append(src)
            continue
        if dst in existing and dst != src:
            conflict.append(dst)
            continue
        plan.append((src, dst))

    print(f"폴더: {target}")
    print(f"바꿀 항목 {len(plan)}개 / 원본 없음 {len(missing)}개 / 이름 충돌 {len(conflict)}개\n")

    for src, dst in plan:
        print(f"  {src}\n    -> {dst}")
    for src in missing:
        print(f"  [원본 없음] {src}")
    for dst in conflict:
        print(f"  [이름 이미 있음] {dst}")

    if not args.apply:
        print("\n미리보기입니다. 실제로 바꾸려면 뒤에 --apply 를 붙여 다시 실행하세요.")
        return
    if not plan:
        print("\n바꿀 항목이 없습니다.")
        return

    logPath = os.path.join(target, LOG_NAME)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    done = 0
    with open(logPath, "a", encoding="utf-8") as log:
        log.write(f"\n# {stamp} {len(plan)}개\n")
        for src, dst in plan:
            os.rename(os.path.join(target, src), os.path.join(target, dst))
            log.write(f"{src}\t{dst}\n")
            done += 1
    print(f"\n{done}개 이름을 바꿨습니다. 내역: {logPath}")
    print("되돌리려면 이 로그의 왼쪽/오른쪽을 바꿔 같은 방식으로 실행하면 됩니다.")


if __name__ == "__main__":
    main()
