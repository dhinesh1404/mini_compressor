# Mini Compressor Monitor

## 1. 실행 방법
1. Flask 설치: pip install flask
2. 앱 실행: python app.py (compressor.db 파일이 자동으로 만들어집니다)
3. 두 번째 터미널에서 simulator 실행:
   python gateway_simulator.py --url http://127.0.0.1:5000/collect
4. 브라우저에서 http://127.0.0.1:5000 접속

페이지는 10초마다 자동으로 새로고침됩니다.
초록 = RUN, 회색 = STOP, 빨강 = 온도 100도 이상.

## 2. 테이블 설명 (이렇게 만든 이유)
테이블은 `readings` 하나입니다. simulator가 보낸 메시지 1개가 row 1개로 저장됩니다.
컬럼: id, gateway_id, slave_id, run_state, air_p, disc_t, motor_pow, received_at

- gateway_id + slave_id 를 합치면 컴프레셔 1대를 구분할 수 있습니다.
- 최신값만 덮어쓰지 않고 모든 데이터(history)를 저장했습니다.
  나중에 그래프나 알람 기능을 추가할 때 테이블을 바꾸지 않아도 되기 때문입니다.
- 화면에는 컴프레셔별로 gateway_id + slave_id 그룹의 가장 큰 id(= 가장 최신 row)를 가져와서 보여줍니다.
- 전력(motor_pow)은 받은 그대로 W 단위로 저장하고, 화면에 보여줄 때만 kW로 변환합니다.
- received_at 에는 서버가 데이터를 받은 시간을 저장합니다.
- (gateway_id, slave_id, id) 에 index 를 만들어서 데이터가 많아져도 최신 row 조회가 빠르게 했습니다.

## 3. 하지 못한 것
필수 과제 3단계(수신 및 저장, 상태 화면, 고온 빨간색 표시)는 완료했습니다.
선택 과제는 하지 못했습니다: 온도 그래프, 통신 끊김 표시, 알람 로그, MQTT, 서버 배포.

## 4. AI 도구를 사용한 부분
app.py 와 schema.sql 의 첫 번째 버전을 Claude 로 만들었습니다.
그 후 코드를 한 부분씩 설명해 달라고 해서 이해했고,
simulator 로 직접 테스트했으며, 직접 코드를 조금씩 수정해 보면서 연습했습니다.

## 5. 소요 시간
약 3 일