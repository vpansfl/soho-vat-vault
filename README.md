# 부가세 금고 개선 (개인 프로젝트)

사장님이 가게 정보를 넣으면 부가세로 모을 금액과 비율을 알려 주는 계산기입니다.

- 사이트: https://vpansfl.github.io/soho-vat-vault/
- `code/calc.js`: 계산 규칙 (부가가치세법 제37, 46, 61, 63, 69조와 시행령 제88, 111조)
- `code/test_calc.py`: 따로 짠 계산과 5,010건을 비교하는 검산
- `code/simulate.py`: 가상의 가게 1만 곳에 모으기 규칙을 적용하는 시뮬레이션

실행 (Python, NumPy, Node.js 필요)

    cd code
    python test_calc.py
    python simulate.py 7

지원자가 만든 제안이며 토스뱅크의 공식 서비스가 아닙니다. 계산 결과는 참고용이고, 가게와 시뮬레이션 데이터는 모두 가상입니다. 코드는 AI(Claude)와 함께 만들었습니다.
