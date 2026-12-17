# googletrans 4.0부터 번역이 비동기(async)로 바뀌어, 예전처럼 쓰도록 만든 easy_translator를 씁니다
from easy_translator import Translator

translator = Translator()

str1 = "행복하세요"
result1 = translator.translate(str1, dest='en', src='auto')
print(f"행복하세요 => {result1.text}")

str2 = "I am happy"
result2 = translator.translate(str2, dest='ko', src='en')
print(f"I am happy => {result2.text}")
