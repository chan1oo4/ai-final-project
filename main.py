
# -*- coding: utf-8 -*-
"""배달주문 CSV 분석 프로그램."""

import csv
import sys
import config


def 읽기(경로):
    """CSV 파일을 읽는다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """잘못된 데이터와 중복 데이터를 제거한다."""
    남김 = []
    버림 = {
        "수치가 비어 있음": 0,
        "숫자가 아님": 0,
        "범위 밖": 0,
        "중복": 0
    }
    본것 = set()

    for 행 in 행들:
        키 = (
            행[설정["날짜열"]],
            행[설정["분류열"]],
            행[설정["수치열"]]
        )

        if 키 in 본것:
            버림["중복"] += 1
            continue

        본것.add(키)

        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별 합계, 건수, 최댓값을 계산한다."""
    결과 = {}

    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]

        결과[분류][0] += 값
        결과[분류][1] += 1

        if 값 > 결과[분류][2]:
            결과[분류][2] = 값

    return 결과


def 표_찍기(제목, 표, 단위=""):
    """분류별 결과를 출력한다."""
    print()
    print("[%s]" % 제목)

    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (
            분류, format(표[분류], ","), 단위
        ))


def 분석하고_출력하기(남김, 설정):
    """합계, 건수, 최댓값과 평균을 출력한다."""
    단위 = 설정["단위"]
    묶음 = 묶기(남김)

    표_찍기(
        "분류별 합계",
        {k: v[0] for k, v in 묶음.items()},
        단위
    )

    표_찍기(
        "분류별 건수",
        {k: v[1] for k, v in 묶음.items()},
        "건"
    )

    표_찍기(
        "분류별 최댓값",
        {k: v[2] for k, v in 묶음.items()},
        단위
    )

    print()

    if len(남김) > 0:
        전체합 = 0

        for 날짜, 분류, 값 in 남김:
            전체합 += 값

        print("전체 평균: %.1f %s" % (
            전체합 / len(남김), 단위
        ))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 찾기(남김, 검색어):
    """원하는 음식종류의 주문을 검색한다."""
    검색결과 = []

    for 날짜, 분류, 값 in 남김:
        if 분류 == 검색어:
            검색결과.append((날짜, 분류, 값))

    return 검색결과


def 내보내기(남김, 경로="결과.csv"):
    """분석 결과를 CSV 파일로 저장한다."""
    묶음 = 묶기(남김)

    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)
        쓰기.writerow(["분류", "합계", "건수", "최댓값"])

        for 분류 in sorted(묶음, key=lambda k: -묶음[k][0]):
            합계, 건수, 최대 = 묶음[분류]
            쓰기.writerow([분류, 합계, 건수, 최대])

    print("분석 결과가 %s 파일에 저장되었습니다." % 경로)


def main():
    if len(sys.argv) >= 2:
        이름 = sys.argv[1]
    else:
        이름 = config.사용할_도메인

    if 이름 not in config.DOMAINS:
        print("존재하지 않는 도메인입니다.")
        return

    설정 = config.DOMAINS[이름]

    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)

    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())
    ))

    분석하고_출력하기(남김, 설정)

    if len(sys.argv) >= 3:
        검색어 = sys.argv[2]

        print()
        print("=== %s 검색 결과 ===" % 검색어)

        검색결과 = 찾기(남김, 검색어)

        if 검색결과:
            분석하고_출력하기(검색결과, 설정)
        else:
            print("검색 결과가 없습니다.")

    내보내기(남김)


if __name__ == "__main__":
    main()
