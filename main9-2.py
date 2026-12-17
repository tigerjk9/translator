try:
    import googletrans
except ImportError:
    raise SystemExit("googletrans가 설치되어 있지 않습니다.\n"
                     "터미널에서 다음 명령을 실행한 뒤 다시 해 보세요:  pip install googletrans==4.0.2")

lang = googletrans.LANGUAGES
print(lang)
