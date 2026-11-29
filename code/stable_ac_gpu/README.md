# SAIR 일반 AC의 GPU 탐색

대회 일반 AC 10,115개 전체에서 공식 이동 수를 줄이려면 **전체 풀 실행 가이드**의 명령을 사용한다. 체크포인트 하나를 풀 전체에 재사용하며 문제별 성과와 증명된 최단 거리를 저장한다. [전체 풀 실행 가이드](POOL.md)

업로드된 `stable_ac_gpu`의 PyTorch actor–critic과 PPO를 사용한다. SAIR 모드에서는 생성자와 관계식을 각각 두 개로 고정한다. 정책이 빔 탐색의 후보 이동에 점수를 매기고, 목표에서 거꾸로 계산한 경로에 닿으면 두 경로를 연결한다.

## RTX 4090 한 장에서 실행

Python 3.11 이상과 NVIDIA 드라이버에 맞는 CUDA용 PyTorch 2.x를 설치한다. 아래 명령은 저장소나 배포 ZIP의 루트에서 시작한다. [PyTorch 설치 선택기](https://pytorch.org/get-started/locally/)

```sh
cd code/stable_ac_gpu
python -c "import torch; print(torch.__version__, torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CUDA unavailable')"
```

배포 ZIP의 `runs/pilot.pt`에는 CPU에서 28회 업데이트한 작은 정책이 들어 있다. 다음 명령은 이 정책으로 스냅샷의 미해결 대표 `ac-02190`을 바로 탐색한다.

```sh
python -m stable_ac.solve --device cuda --checkpoint runs/pilot.pt --challenge ac-02190 --beam-width 512 --length-slots 128 --max-steps 96 --goal-radius 5 --score-batch 128 --workers 4 --output runs/ac-02190.json
```

저장소에서 새 정책을 학습하려면 아래 명령을 쓴다. 탐색 명령의 체크포인트도 `runs/rank2.pt`로 바꾼다. 두 번째 명령은 저장된 상태에서 100회 더 학습한다.

```sh
python -m stable_ac.train --preset rtx4090 --updates 100 --checkpoint runs/rank2.pt
python -m stable_ac.train --preset rtx4090 --updates 100 --checkpoint runs/rank2.pt --resume
```

| 설정 | 4090 / 7950X3D / RAM 64 GB에서 쓸 시작값 |
|---|---|
| 학습 | GPU 하나, 업데이트당 에피소드 64개, 미니배치 128, 은닉 차원 96 |
| CPU | 워커 4개가 관계식의 자유 축약과 가능한 이동을 계산한다. 같은 입력에서 `--workers 0`, `4`, `8`로 소요 시간을 비교할 수 있다. |
| 길이 | 자유 축약 후 관계식당 48자, 두 관계식 합계 64자 |
| 빔 | 예시의 폭은 512다. 정책 점수로 384개를 고른 뒤, 나머지 중 총길이가 짧은 128개를 더 남긴다. 동점은 정책 점수로 가른다. |
| GPU 평가 | `--score-batch 128`은 정책을 한 번에 평가하는 상태 수를 제한한다. 빔 폭은 독립적으로 조절한다. |
| 역방향 탐색 | `--goal-radius 5`는 같은 길이 제한 안에서 정규화된 목표의 5수 이내 상태 18,561개를 CPU로 열거한다. |

4090 설정은 학습 에피소드의 약 75%를 목표에서 무작위로 몇 수 움직인 상태에서 시작한다. 나머지 약 25%는 검증된 기존 풀이 세 개에서 현재 학습 단계에 맞는 길이의 경로가 남은 상태를 뽑는다. 어느 쪽이든 정책이 이후의 수를 직접 선택한다. 학습에 쓴 세 문제는 `ac-02761`, `ac-05320`, `ac-06530`이다. [학습에 사용한 공식 이동](examples/sair_paths.txt)

## 입력과 검증

`--challenge`는 저장소에 고정된 미해결 대표 1,403개와 기존 풀이 대조군 400개의 원래 관계식을 읽는다. 다른 일반 AC ID에는 공식 `manifest.json`을 `--manifest`로 지정한다. 상태 표시는 2026-11-26 스냅샷을 기준으로 한다. `--words`는 직접 쓴 두 관계식으로 실험할 때 사용한다. `X`와 `Y`는 각각 역원이다.

```sh
python -m stable_ac.solve --device cuda --checkpoint runs/pilot.pt --words XyxxYY XXyyyxYYY --beam-width 512 --length-slots 128 --max-steps 96 --goal-radius 5 --workers 4 --output runs/r413-short.json
```

`ac-02190`의 실제 입력은 `YYXXyx`, `YYYYYXyyyyx`다. 위의 두 단어는 논문에서 얻은 축약형이다. 대회 ID에 대한 경로는 원래 입력에서 검증한다.

탐색은 관계식 순서와 생성자 이름의 순열을 같은 상태로 묶는다. JSON의 `success`가 `true`이면 아래 명령이 각 이동을 원래 순서의 0–13번 공식 이동으로 복원한다. 양의 단일 생성자에 반대 순서로 도달한 경우 5수를 더해 정확히 `(x,y)`에서 끝낸다. `--max-steps`와 JSON의 `steps`는 이 마지막 순서 보정 앞까지 센다.

```sh
python -m stable_ac.verify runs/ac-02190.json --challenge ac-02190 --submission runs/ac-02190.txt
```

공식 참조 검증기는 TXT의 최종 상태, 이동 수와 작업량 제한을 확인한다. 배포 ZIP에는 고정 버전의 검증기와 매니페스트가 `data/official`에 들어 있다. 저장소에서 실행할 때는 `code/fetch_data.sh`로 이 디렉터리를 준비할 수 있다. 다음 명령은 `code/stable_ac_gpu`에서 시작한다.

```sh
cd ../../data/official/competition/tools
python -m verifier --manifest verifier/data/manifest.json --submission ../../../../code/stable_ac_gpu/runs/ac-02190.txt --pretty
```

기존 풀이 대조군으로는 `--challenge ac-01586`과 `--challenge ac-08495`를 사용했다. 두 ID 모두 학습용 세 경로에서 제외했다. 실행별 설정과 공식 검증 결과는 [CPU 실험 기록](../../results/2026-11-29_rank2-policy-beam.md)에 있다.

## 원본의 stable AC 기능

기본 학습기는 순위 변경을 허용한다. 예를 들어 `python -m stable_ac.train --device cuda --rank 2 --goal-rank 1 --max-rank 3 --checkpoint runs/stable.pt`는 순위 1 목표를 학습한다. 일반 AC 프리셋은 학습과 탐색 양쪽에서 순위를 2로 고정한다.

원본 JSON 예시는 PyTorch 없이 재생할 수 있다. 테스트에는 이동 방향과 순서, 체크포인트 재개, 경로 복원, 배치 정책 평가가 포함된다.

```sh
python -m stable_ac.verify examples/two_moves.json --presentation '[[1,2],[2]]'
python -m unittest discover -s tests -v
```
