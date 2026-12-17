import os
# googletrans 4.0부터 번역이 비동기(async)로 바뀌어, 예전처럼 쓰도록 만든 easy_translator를 씁니다
from easy_translator import Translator

translator = Translator()

# 이 파이썬 파일이 있는 폴더에서 파일을 찾습니다 (어느 폴더에서 실행해도, 윈도우·맥 모두 동작)
folder = os.path.dirname(os.path.abspath(__file__))
read_file_path = os.path.join(folder, '영어파일.txt')

# 번역 결과는 '결과' 폴더에 따로 저장합니다 (함께 들어 있는 한글파일.txt는 예전에 만든 결과 예시)
write_file_path = os.path.join(folder, '결과', '한글파일_결과.txt')

try:
    with open(read_file_path, 'r', encoding='utf-8-sig') as f:
        readLines = f.readlines()
except FileNotFoundError:
    # SystemExit에 글을 넣으면 그 글을 오류 화면(stderr)에 보여 주고 끝냅니다
    raise SystemExit(f"읽을 파일이 없습니다: {read_file_path}\n"
                     "이 파이썬 파일과 같은 폴더에 '영어파일.txt'가 있는지 확인해 주세요.")
except UnicodeDecodeError:
    # 메모장에서 'ANSI'로 저장한 파일(cp949)일 수 있어 한 번 더 읽어 봅니다
    try:
        with open(read_file_path, 'r', encoding='cp949') as f:
            readLines = f.readlines()
    except UnicodeDecodeError:
        raise SystemExit("파일의 글자 형식(인코딩)을 읽을 수 없습니다.\n"
                         "메모장에서 '다른 이름으로 저장' → 인코딩을 'UTF-8'로 골라 저장한 뒤 다시 실행해 주세요.")

# 먼저 모든 줄을 번역해서 목록에 모아 둡니다
results = []
for lines in readLines:
    # 줄 끝의 줄바꿈(\n)과 공백은 빼고 번역합니다 (빈 줄은 빈 줄 그대로)
    result1 = translator.translate(lines.strip(), dest='ko')
    print(result1.text)
    results.append(result1.text)

# 모든 줄이 번역된 뒤에만 저장합니다 (중간에 실패하면 예전 결과 파일이 그대로 남음)
os.makedirs(os.path.dirname(write_file_path), exist_ok=True)  # '결과' 폴더가 없으면 만듭니다
# 'w'로 열어서, 다시 실행하면 결과가 덧붙지 않고 새로 써집니다
with open(write_file_path, 'w', encoding='utf-8') as f:
    for text in results:
        f.write(text + '\n')

print(f"번역 결과를 저장했습니다: {write_file_path}")
